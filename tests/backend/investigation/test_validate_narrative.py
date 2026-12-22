"""AI prose is shown only when its money and date facts are grounded; contradictions need a checkable target."""
import json
from datetime import datetime

import pytest

from backend.agents.fake import ScriptedLLM
from backend.api.pipeline import DEFAULT_DATASET, run_pipeline
from backend.financial_intelligence.context import EvaluationContext
from backend.governance.validation import group_money
from backend.investigation.api import run_investigation
from backend.investigation.scope import CaseScope
from backend.investigation.validate import narrative_issue
from backend.policy_catalog import build_policy
from backend.shared_state.zones import InMemoryZoneStore

FACTS = ({436000, 17540, 418460}, {(14, 9, 2026), (14, 9, None)})


@pytest.mark.parametrize('text,issue', [
    ('Hãng đã thu hộ 436.000 đ, phí 17.540 đ, còn phải nộp 418.460 đ trước 14/09/2026.', None),
    ('Vận đơn SHP-000003 của đơn ORD-02186 còn chờ nộp 7 ngày.', None),
    ('Hãng còn nợ 500.000 đ.', 'ungrounded_number'),
    ('Hạn nộp là 20/09/2026.', 'ungrounded_date'),
    ('Finora đã gửi yêu cầu cho hãng.', 'asserts_action_taken'),
    ('Khoản 418.460 đ đã thu hồi xong.', 'asserts_action_taken'),
    ('Cửa hàng đã hoàn tiền cho khách.', 'asserts_action_taken'),
    ('Bảng kê ghi khoản trừ -25.000 đ.', 'ungrounded_number'),
    ('Bảng kê ghi khoản trừ −25.000 đ.', 'ungrounded_number'),
    ('Phí trừ -17.540 đ khớp hợp đồng; dòng STL-00513-006 cần kiểm.', None),
])
def test_narrative_guard_on_overdue_money(text, issue):
    assert narrative_issue(text, FACTS, in_transit=False, settled=False) == issue


def test_in_transit_money_is_never_called_lost_and_unpaid_money_never_paid():
    assert narrative_issue('Khoản 418.460 đ đã thất thoát.', FACTS, in_transit=True, settled=False) == \
        'labels_in_transit_as_loss'
    assert narrative_issue('Hãng đã nộp đủ tiền.', FACTS, in_transit=False, settled=False) == \
        'contradicts_engine_money_state'
    assert narrative_issue('Hãng đã nộp đủ tiền.', FACTS, in_transit=False, settled=True) is None
    assert narrative_issue('Khách xác nhận đã nhận đủ.', FACTS, in_transit=False, settled=False) == \
        'contradicts_engine_money_state'
    assert narrative_issue('Chưa xác nhận đã nhận đủ tiền.', FACTS, in_transit=False, settled=False) is None


@pytest.fixture(scope='module')
def mch018():
    as_of = datetime.fromisoformat('2026-12-02T23:59:59+07:00')
    item = run_pipeline(DEFAULT_DATASET, as_of, {'MCH-018'}).results[0]
    return EvaluationContext(item.snapshot, build_policy(item.snapshot), as_of), item.release


def _tool(name, **arguments):
    return {'tool_calls': [{'id': f'call-{name}', 'type': 'function',
                            'function': {'name': name, 'arguments': json.dumps(arguments)}}]}


def _shipment(ctx, release):
    scope = CaseScope(ctx, release, 'ORD-00047')
    ref = next(ref for ref, row in scope.records.items() if row.collection == 'cod_shipments')
    return scope, ref, scope.records[ref]


@pytest.mark.dataset
def test_grounded_ai_prose_is_kept_and_ungrounded_prose_replaced(mch018):
    ctx, release = mch018
    scope, ref, row = _shipment(ctx, release)
    amount = row.get('cod_amount_vnd')
    good = f'Hãng đã thu hộ {amount:,} đ nhưng chưa nộp về cửa hàng.'.replace(',', '.')
    reply = {'claims': [{'statement': good, 'ref': ref, 'field': 'cod_amount_vnd', 'relation': 'eq',
                         'value': amount, 'stance': 'supporting'},
                        {'statement': 'Chưa có thời điểm nộp tiền.', 'ref': ref, 'field': 'remitted_at',
                         'relation': 'missing', 'value': None, 'stance': 'supporting'}],
             'ai_assessment': 'agrees',
             'explanation': {'accountant': f'Vận đơn ghi đã thu hộ {amount} đ, chưa có ngày nộp tiền.',
                             'owner': 'Hãng vận chuyển còn giữ 999.999 đ của bạn.'}}
    llm = ScriptedLLM({'investigation': [_tool('read_records', ref_list=[ref],
                                               fields=['cod_amount_vnd', 'remitted_at']), reply]})
    report = run_investigation(InMemoryZoneStore(), ctx, release, 'ORD-00047', llm, ctx.as_of, mode='live')
    assert report.source == 'ai'
    assert report.claims[0].statement == good
    assert report.explanation['accountant'].startswith('Vận đơn ghi đã thu hộ')
    assert '999.999' not in report.explanation['owner']          # ungrounded number → engine text kept
    assert report.trace['narrative']['explanation:owner'] == 'ungrounded_number'
    assert report.amount_at_stake_vnd == scope.case.amount_at_stake_vnd


@pytest.mark.dataset
def test_contradiction_with_checkable_target_is_kept(mch018):
    ctx, release = mch018
    scope, ref, row = _shipment(ctx, release)
    step = scope.trace[-1].step
    reply = {'claims': [{'statement': 'Chưa có thời điểm nộp tiền.', 'ref': ref, 'field': 'remitted_at',
                         'relation': 'missing', 'value': None, 'stance': 'contradicting',
                         'against': {'kind': 'expected_step', 'target': step}},
                        {'statement': 'Không có mục tiêu.', 'ref': ref, 'field': 'remitted_at',
                         'relation': 'missing', 'value': None, 'stance': 'contradicting'}]}
    llm = ScriptedLLM({'investigation': [_tool('read_records', ref_list=[ref], fields=['remitted_at']), reply]})
    report = run_investigation(InMemoryZoneStore(), ctx, release, 'ORD-00047', llm, ctx.as_of, mode='live')
    kept = [claim for claim in report.claims if claim.stance == 'contradicting']
    assert len(kept) == 1 and f'mâu thuẫn với bước kỳ vọng {step}' in kept[0].statement
    assert {item['reason'] for item in report.rejected_claims} == {'no_validated_conflicting_proposition'}


@pytest.mark.dataset
def test_engine_tampering_drops_all_prose(mch018):
    ctx, release = mch018
    _, ref, row = _shipment(ctx, release)
    reply = {'claims': [{'statement': 'Hãng đã thu hộ.', 'ref': ref, 'field': 'remitted_at', 'relation': 'missing',
                         'value': None, 'stance': 'supporting'}],
             'amount_at_stake_vnd': 1, 'ai_assessment': 'alternative_suspected',
             'explanation': {'accountant': 'Không có vấn đề.', 'owner': 'Không có vấn đề.'}}
    llm = ScriptedLLM({'investigation': [_tool('read_records', ref_list=[ref], fields=['remitted_at']), reply]})
    report = run_investigation(InMemoryZoneStore(), ctx, release, 'ORD-00047', llm, ctx.as_of, mode='live')
    assert report.ai_assessment == 'insufficient'
    assert 'Không có vấn đề' not in report.explanation['owner']
    assert report.claims[0].statement != 'Hãng đã thu hộ.'


@pytest.mark.parametrize('text,shown', [
    ('J&T thu 436000 đồng, phí 17540đ, còn 418460 VND.', 'J&T thu 436.000 đồng, phí 17.540đ, còn 418.460 VND.'),
    ('Đơn ORD-00047 năm 2026 còn 931.000 đ.', 'Đơn ORD-00047 năm 2026 còn 931.000 đ.'),
    ('Mã 12345678 không phải tiền.', 'Mã 12345678 không phải tiền.'),
])
def test_amounts_are_shown_in_one_format(text, shown):
    assert group_money(text) == shown
