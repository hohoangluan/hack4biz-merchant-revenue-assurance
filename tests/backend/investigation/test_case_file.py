"""The investigator reads wording with labels for people, and code checks every allocation it proposes."""
import csv
from datetime import datetime
import json
from pathlib import Path

import pytest

from backend.agents.fake import ScriptedLLM
from backend.api.pipeline import run_pipeline
from backend.investigation.api import run_investigation
from backend.shared_state.zones import InMemoryZoneStore

ROOT = Path(__file__).resolve().parents[3] / 'datasets/hard-cases'
AS_OF = datetime.fromisoformat('2026-12-02T23:59:59+07:00')


@pytest.fixture(scope='module')
def cases():
    with (ROOT / 'answers.csv').open(encoding='utf-8-sig', newline='') as f:
        rows = {row['case_id']: row for row in csv.DictReader(f)}
    wanted = {rows[key]['merchant_id'] for key in ('H01', 'H02', 'H04', 'H21', 'H27')}
    run = run_pipeline(ROOT / 'package', AS_OF, wanted)
    return rows, {entry.merchant_id: entry for entry in run.results}


def investigate(cases, code, answer, **options):
    rows, entries = cases
    row = rows[code]
    entry = entries[row['merchant_id']]
    llm = ScriptedLLM({'investigation': [answer]}, model='cx/gpt-6.1-terra')
    report = run_investigation(InMemoryZoneStore(), entry.context, entry.release, row['order_id'], llm, AS_OF,
                               mode='live', **options)
    return report, json.loads(llm.calls[0]['messages'][1]['content']), [pair.split('>') for pair in row['answer'].split('|') if pair]


def quote(ref, value):
    return dict(ref=ref, field='source_text', relation='mentions', value=value, stance='supporting', statement='Nội dung ghi.')


def link(pairs):
    return [dict(source=f'bank_statement:{credit}', target=f'payments:{payment}') for credit, payment in pairs]


def test_wording_reaches_the_model_with_labels_instead_of_names(cases):
    _, request, _ = investigate(cases, 'H04', {'claims': []})
    rows = request['tool_results']['case_file']
    credit = next(row for ref, row in rows.items() if ref.startswith('bank_statement:'))
    order = next(row for row in rows.values() if row.get('order_ref') == 'WEB4102')
    assert order['person'] == 'Người A' and credit['person'] != 'Người A'
    assert 'ck tien vay va tui cho vo' in credit['source_text']
    text = json.dumps(request, ensure_ascii=False).casefold()
    assert not any(name in text for name in ('ngoc lan', 'dang van son', 'counterparty', 'payer_name', 'customer_name'))


def test_merged_transfer_is_proposed_only_when_quoted_and_equal(cases):
    pairs = [pair.split('>') for pair in cases[0]['H01']['answer'].split('|')]
    source = f'bank_statement:{pairs[0][0]}'
    answer = {'claims': [quote(source, 'don 1021 va 1024')], 'proposed_links': link(pairs)}
    report, _, _ = investigate(cases, 'H01', answer)
    (group,) = report.trace['proposed_links']
    assert group['total_vnd'] == 730000 and len(group['links']) == 2 and group['status'] == 'needs_accountant'
    assert report.cause_status == 'suspected' and report.ai_assessment == 'alternative_suspected'
    for changed, reason in (({**answer, 'proposed_links': link(pairs[:1])}, 'amounts_differ'),
                            ({**answer, 'claims': [dict(quote(source, None), field='amount_vnd', relation='eq', value=730000)]},
                             'no_quoted_source')):
        report, _, _ = investigate(cases, 'H01', changed)
        assert not report.trace['proposed_links'] and {row['reason'] for row in report.trace['rejected_links']} == {reason}


def test_invented_quote_and_other_order_are_rejected(cases):
    rows, entries = cases
    pairs = [pair.split('>') for pair in rows['H01']['answer'].split('|')]
    source = f'bank_statement:{pairs[0][0]}'
    report, _, _ = investigate(cases, 'H01', {'claims': [quote(source, 'don 1099')], 'proposed_links': link(pairs)})
    assert report.trace['stop_reason'] == 'no_valid_claims' and not report.trace.get('proposed_links')
    foreign = [('BNK-999999', pairs[0][1])]
    report, _, _ = investigate(cases, 'H01', {'claims': [quote(source, '1021')], 'proposed_links': link(foreign)})
    assert report.trace['rejected_links'][0]['reason'] == 'link_outside_case'


def test_without_wording_neither_text_nor_people_are_sent(cases):
    _, request, _ = investigate(cases, 'H01', {'claims': []}, use_wording=False)
    text = json.dumps(request['tool_results'], ensure_ascii=False)
    assert 'source_text' not in text and 'Người A' not in text


def test_engine_opens_a_case_but_never_books_another_payers_money(cases):
    """H02: the credit equals a third order to the dong. Amount alone used to book it there."""
    rows, entries = cases
    release = entries[rows['H02']['merchant_id']].release
    assert {row.primary_code for row in release.orders} == {'ENG_AMBIGUOUS_MATCH'}
    assert all(row.open_exposure_vnd is None and not row.attributed_receipt_vnd for row in release.orders)
    short = entries[rows['H21']['merchant_id']].release
    assert [row.rule_id for row in short.findings] == ['DX-TRF-03']


def test_only_the_shop_accountant_can_resolve_a_label(cases):
    from backend.governance.identity import Principal
    from backend.presentation.accountant import named_people
    rows, entries = cases
    entry = entries[rows['H04']['merchant_id']]
    mid = entry.merchant_id
    pairs = [pair.split('>') for pair in rows['H04']['answer'].split('|')]
    report, _, _ = investigate(cases, 'H04', {'claims': [quote(f'bank_statement:{pairs[0][0]}', 'cho vo')]})
    stored = report.to_dict()
    assert 'NGOC LAN' not in json.dumps(stored, ensure_ascii=False).upper()
    names = {row['label']: row['name'].upper() for row in named_people(entry.context, stored, Principal('a', 'Mai', {mid: 'accountant'}))}
    assert 'LAN' in names['Người A'] and names['Người B'] == 'DANG VAN SON'
    for roles in ({mid: 'owner'}, {'MCH-999': 'accountant'}, {}):
        assert named_people(entry.context, stored, Principal('a', 'Mai', roles)) == []


def test_goods_and_city_are_readable(cases):
    _, request, _ = investigate(cases, 'H01', {'claims': []})
    order = next(row for ref, row in request['tool_results']['case_file'].items() if ref.startswith('sales_orders:'))
    assert order['items'] == ['1 x Hàng bán lẻ mô phỏng'] and order['city'] == 'Hà Nội'
