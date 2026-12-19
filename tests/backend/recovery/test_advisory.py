import json

import pytest

from backend.agents.fake import ScriptedLLM
from backend.recovery import api as recovery
from backend.shared_state.zones import InMemoryZoneStore


def propose(demo, monkeypatch, sections, *, mid='MCH-018', key='ORD-00047', **changes):
    monkeypatch.setattr('backend.agents.gemini_decision.score_checks', lambda data, questions: dict.fromkeys(questions, 0.01))
    store = InMemoryZoneStore()
    ctx, release = demo[mid]
    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    baseline = recovery.propose(store, ctx, release, key, None, ctx.as_of)
    original = store.get('Z5', 'proposal', mid, key, baseline.version)
    assert original['source'] == 'fallback' and original['advisory_sections'] == []
    output = dict(option_id=original['selected_option_id'], action_code=baseline.action_code,
                  recoverable_vnd=baseline.recoverable_vnd, amount_basis=baseline.amount_basis,
                  knowledge_cited=[], advisory_sections=sections,
                  rationale_vi='Đối chiếu chứng từ gốc trước khi trình duyệt.')
    llm = ScriptedLLM({'recovery': [{**output, **changes}]})
    monkeypatch.setenv('FINORA_AI_MODE', 'live')
    result = recovery.propose(store, ctx, release, key, llm, ctx.as_of)
    row = store.get('Z5', 'proposal', mid, key, result.version)
    assert row['version'] == baseline.version + 1 and row['prompt_version'] == 'v5'
    assert store.get('Z5', 'proposal', mid, key, baseline.version)['advisory_sections'] == []
    assert 'advisory_sections' not in (result.draft_package or {})
    for field in ('selected_option_id', 'recoverable_vnd', 'amount_basis', 'action_code', 'approval_requirement',
                  'obligation_ids', 'evidence_checklist', 'steps'):
        assert row[field] == original[field]
    return row, json.loads(llm.calls[0]['messages'][1]['content'])


SHIPMENT = 'cod_shipments:SHP-000003'
ORDER = 'sales_orders:ORD-00047'
TRACE = dict(title='Đối chiếu bảng thu hộ với vận đơn',
             body='Hãng giao ngày 03/09/2026. Đối chiếu khoản thu 436.000 đ và phí 17.540 đ với bảng kê của hãng.',
             refs=[SHIPMENT])
ALTERNATIVE = dict(title='Nếu hãng xác nhận đã lập lệnh thì sao?',
                   body='Xin mã lệnh để dò khoản gộp trên sao kê. Nếu chưa lập lệnh, hỏi hãng lý do giữ tiền.',
                   refs=[SHIPMENT, ORDER])


def test_open_ended_advice_is_bound_to_the_published_case_and_version(demo, monkeypatch):
    terms = dict(title='Phân biệt ngày hẹn và hạn có gia hạn',
                 body='So sánh ngày hẹn chuyển 14/09/2026 với hạn có gia hạn 15/09/2026 trước khi tra soát.',
                 refs=[ORDER, SHIPMENT])
    sections = [TRACE, ALTERNATIVE, terms]
    row, inputs = propose(demo, monkeypatch, sections)
    assert row['source'] == 'ai' and row['advisory_sections'] == sections
    assert row['trace']['advisory_sections'] == []
    records = inputs['source_records']
    assert records[SHIPMENT]['carrier_fee_vnd'] == 17_540
    assert records[SHIPMENT]['delivered_at'].startswith('2026-09-03')
    assert records[ORDER]['engine_expectation']['due_with_grace'] == '2026-09-15'
    assert records[ORDER]['engine_expectation']['contractual_net_vnd'] == 418_460
    assert 'sales_orders:ORD-00373' not in records


def test_one_invalid_section_never_changes_valid_neighbors_or_the_action(demo, monkeypatch):
    bad = [None, {}, {**TRACE, 'refs': [None]}, {**TRACE, 'refs': ['payments:PAY-000368']},
           {**TRACE, 'body': 'Kiểm tra hạn có gia hạn 15/09/2026.'}, {**TRACE, 'title': 'Nhắc trả 999.999 đ'},
           {**TRACE, 'body': 'Đối chiếu ngày 28/12/2026.'}, {**TRACE, 'body': 'Gọi 0901234567.'},
           {**TRACE, 'body': 'Đối chiếu TXN-999999.'}, {**TRACE, 'body': 'Finora đã ghi sổ.'},
           {**TRACE, 'body': 'Kiểm tra khoản 20 triệu.'}, {**TRACE, 'body': 'Kiểm tra hạn 29-12-2026.'},
           {**TRACE, 'body': 'Tra cứu payments:PAY-FAKE.'}, {**TRACE, 'body': 'Thiếu 58 VNĐ.'},
           {**TRACE, 'body': 'Chuyển tiền ngay.'}, {**TRACE, 'steps': [{'kind': 'send'}]}]
    row, _ = propose(demo, monkeypatch, [TRACE, *bad, ALTERNATIVE])
    assert row['source'] == 'ai' and row['advisory_sections'] == [TRACE, ALTERNATIVE]
    assert row['rationale'] == 'Đối chiếu chứng từ gốc trước khi trình duyệt.'
    assert len(row['trace']['advisory_sections']) == len(bad)
    assert '0901234567' not in json.dumps(row)


def test_payment_refs_pair_to_the_transaction_and_batch_without_pii(demo, monkeypatch):
    refs = ['payments:PAY-000368', 'payments:PAY-000369']
    section = dict(title='Kiểm tra dấu vết đảo giao dịch',
                   body='Đối chiếu TXN-000362 và TXN-000363 với lịch sử hoàn trước khi đề xuất hoàn 931.000 đ.',
                   refs=refs)
    row, inputs = propose(demo, monkeypatch, [section], mid='MCH-011', key='ORD-00373')
    assert row['advisory_sections'] == [section] and row['amount_basis'] == 'gross'
    records = inputs['source_records']
    assert records[refs[0]]['provider_txn_id'] == 'TXN-000362'
    assert records[refs[1]]['net_vnd'] == 922_807
    assert records['settlements:STL-00203']['net_vnd'] == 1_845_614
    assert records['bank_statement:BNK-000512']['amount_vnd'] == 1_845_614
    for record in records.values():
        assert not set(record).intersection({'account_no', 'counterparty', 'bank_account_no', 'payer_name',
                                             'description', 'note', 'customer_name', 'customer_phone_masked'})


@pytest.mark.parametrize('sections', [None, 'bad', {'body': 'bad'}, []])
def test_optional_malformed_advice_preserves_valid_selection(demo, monkeypatch, sections):
    row, _ = propose(demo, monkeypatch, sections)
    assert row['source'] == 'ai' and row['advisory_sections'] == []


def test_invalid_selected_amount_removes_all_ai_advice(demo, monkeypatch):
    row, _ = propose(demo, monkeypatch, [TRACE], recoverable_vnd=436_000)
    assert row['source'] == 'fallback' and row['advisory_sections'] == []
    assert row['trace']['stop_reason'] == 'option_facts_mismatch'


def test_penalty_does_not_prove_entitlement_even_when_all_amounts_are_correct(demo, monkeypatch):
    check = dict(title='Đối chiếu điều khoản', body='Nếu tính từ giờ bàn giao cho hãng, cần xin biên bản bàn giao.',
                 refs=['settlement_lines:STL-00513-006'])
    unsupported = 'Khách nhận đúng giờ nên sàn phạt sai và phải hoàn khoản đã trừ.'
    row, _ = propose(demo, monkeypatch, [check, {**check, 'body': unsupported}],
                     mid='MCH-011', key='ORD-00655', rationale_vi=unsupported,
                     checklist_additions_vi=['Yêu cầu hoàn ngay.'],
                     draft_message_vi='ORD-00655, STL-00513, 15.000 đ. ' + unsupported)
    assert row['action_code'] == 'request_evidence' and row['recoverable_vnd'] == 0
    assert row['valid_actions'] == ['request_evidence'] and row['advisory_sections'] == []
    assert row['trace']['advisory_sections'] == [{'reason': 'evidence_hold'}]
    assert row['trace']['narrative']['rationale_vi']['reason'] == 'evidence_hold'
    assert 'mốc tính phạt' in row['rationale']
    assert row['checklist_additions_vi'] == []
    assert 'khoản tiền chưa về' not in row['draft_package']['subject']
    body = row['draft_package']['body']
    assert all(word in body for word in ('hạn khiếu nại', 'giờ bàn giao', 'giờ giao cho khách'))
    assert 'đề nghị hoàn' not in body
    assert unsupported not in body


def test_waiting_can_include_a_branching_check_without_triggering_collection(demo, monkeypatch):
    question = dict(title='Nếu hãng chuyển theo lô?',
                    body='Ngày 04/12/2026, nếu có bảng kê gộp, dò mã vận đơn trước khi so tiền vào tài khoản.',
                    refs=['cod_shipments:SHP-000136'])
    alternative = dict(title='Khi chưa có mã lô', body='Hỏi hãng về cách nhận diện đợt chuyển trên bảng kê.', refs=[])
    row, _ = propose(demo, monkeypatch, [{**question, 'body': 'Khoản này bị mất tiền.'}, question, alternative],
                     key='ORD-02186')
    assert row['action_kind'] == 'wait_and_recheck' and row['recoverable_vnd'] == 0
    assert row['draft_package'] is None
    assert row['advisory_sections'] == [question, alternative]
    assert row['trace']['advisory_sections'] == [{'index': 0, 'reason': 'labels_in_transit_as_loss'}]
