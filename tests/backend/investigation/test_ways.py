"""Every way free money can pay open orders: merged, split, after a partner's fee, less refunds and returned freight."""
import csv
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

import pytest

from backend.agents.pii import mask_pii
from backend.api.pipeline import run_pipeline
from backend.investigation.agent import _reasons
from backend.investigation.case_file import case_file
from backend.investigation.links import checked_links
from backend.investigation.scope import CaseScope
from backend.investigation.settle import settling
from backend.investigation.ways import MAX_COMBINED, combined_trials, plans_for_case

ROOT = Path(__file__).resolve().parents[3] / 'datasets/sourced-cases'
AS_OF = datetime.fromisoformat('2026-12-02T23:59:59+07:00')
CASES = {row['case_id']: row for row in csv.DictReader((ROOT / 'answers.csv').open(encoding='utf-8-sig'))}
KIND = {'PAY': 'payments', 'RFD': 'refunds', 'SHP': 'cod_shipments'}


@pytest.fixture(scope='module')
def scopes():
    run = run_pipeline(ROOT / 'package', AS_OF, {row['merchant_id'] for row in CASES.values()})
    assert not run.failures
    entries = {entry.merchant_id: entry for entry in run.results}

    def scope(case):
        row = CASES[case]
        entry = entries[row['merchant_id']]
        result = CaseScope(entry.context, entry.release, row['order_id'])
        result.widen()
        return result
    return scope


def answer(case):
    pairs = (pair.split('>') for pair in CASES[case]['answer'].split('|') if pair)
    return frozenset((f'bank_statement:{credit}', f'{KIND[target[:3]]}:{target}') for credit, target in pairs)


def propose(scope, links, quote=True):
    rows = [dict(source=source, target=target) for source, target in sorted(links)]
    return checked_links(rows, scope, {rows[0]['source']: ['COD']} if quote else {})


def test_the_right_answer_is_always_among_the_ways_and_passes_the_link_check(scopes):
    for case in (case for case, row in CASES.items() if row['answer']):
        scope, expected = scopes(case), answer(case)
        ways = plans_for_case(scope)
        # A credit that pays part of an order alone is only a way together with the other part.
        assert expected in ways, case
        accepted, rejected = propose(scope, expected)
        assert not rejected and {(link['source'], link['target']) for group in accepted for link in group['links']} == expected, case


def test_code_alone_cannot_settle_the_solvable_partner_payouts_with_a_rival(scopes):
    for case in ('S23', 'S25', 'S27', 'S29', 'S32', 'S35', 'S39', 'S41', 'S43'):
        assert len(plans_for_case(scopes(case))) > 1, case


def test_a_payout_with_an_unexplained_gap_has_no_way_at_all(scopes):
    for case in ('S24', 'S30', 'S33', 'S34', 'S36', 'S37', 'S40', 'S45'):
        assert plans_for_case(scopes(case)) == [] and combined_trials(scopes(case)) == [], case


def test_the_trial_lists_rivals_and_says_what_the_partner_took_off(scopes):
    rows = combined_trials(scopes('S38'))
    assert len(rows) == 4 and {row['outcome'] for row in rows} == {'ambiguous'}
    assert all(len(row['alternatives']) == 3 and row['basis'] == 'simulation_only' and row['needed'] for row in rows)
    assert all('đối tác đã trừ 1 khoản' in row['summary'] and 'sau phí của đối tác' in row['summary'] for row in rows)
    assert len(combined_trials(scopes('S44'))) == MAX_COMBINED


def test_links_reject_a_wrong_sum_a_wrong_payer_and_a_missing_quote(scopes):
    scope, right = scopes('S39'), answer('S39')
    only_sale = {pair for pair in right if pair[1].startswith('payments:')}
    assert {row['reason'] for row in propose(scope, only_sale)[1]} == {'amounts_differ'}
    assert {row['reason'] for row in propose(scope, right, quote=False)[1]} == {'no_quoted_source'}
    accepted, _ = propose(scope, right)
    assert accepted[0]['after_fee'] and accepted[0]['taken_off_vnd'] == 45500 and accepted[0]['total_vnd'] == 199600

    transfer = scopes('S02')
    source, target = next(iter(answer('S02')))
    transfer.partner_of = lambda row: 'GHN' if row.collection == 'bank_statement' else None
    assert {row['reason'] for row in propose(transfer, {(source, target)})[1]} == {'payer_does_not_fit'}


def test_the_case_file_shows_the_partner_amounts_and_never_calls_a_partner_a_person(scopes):
    scope = scopes('S39')
    rows = case_file(scope, scope.people)
    credit = next(row for ref, row in rows.items() if ref.startswith('bank_statement:'))
    assert credit['partner'] == 'GHN' and 'person' not in credit
    due = {row['due_vnd'] for ref, row in rows.items() if ref.startswith('payments:') and 'due_vnd' in row}
    off = {row['taken_off_vnd'] for row in rows.values() if 'taken_off_vnd' in row}
    assert due == {245100} and off == {45500}


def test_a_refund_is_taken_off_once_and_only_by_the_partner_that_paid_the_sale(scopes):
    scope = scopes('S32')
    refund = next(row for row in scope.records.values() if row.collection == 'refunds')
    assert scope.part(refund) == -150000 and scope.partner_of(refund) == 'SHOPEE'
    scope._index.lines_by_order[refund.get('order_id')].append(SimpleNamespace(
        get={'amount_vnd': -150000, 'line_type': 'refund'}.get))
    try:
        assert scope.part(refund) is None
    finally:
        scope._index.lines_by_order[refund.get('order_id')].pop()


def test_reasoning_that_looks_personal_is_left_out_of_the_review():
    def claim(statement):
        return SimpleNamespace(statement=statement, ref='bank_statement:B1', field='source_text', value='tt don 5102',
                               relation='mentions', stance='supporting')
    report = SimpleNamespace(claims=[claim('Nội dung ghi mã đơn 5102.'), claim('Khách gọi từ số 0912345678.')])
    assert [row['statement'] for row in _reasons(report, set())] == ['Nội dung ghi mã đơn 5102.']


def test_the_reviewer_reads_a_deadline_as_a_deadline_and_not_as_the_delivery_time():
    late = SimpleNamespace(statement='Đơn giao trước hạn.', ref='sales_orders:O1', field='delivered_at', relation='before',
                           value='2026-09-25T10:51:44+07:00', stance='supporting')
    row, = _reasons(SimpleNamespace(claims=[late]), set())
    assert (row['field'], row['relation'], row['value']) == ('delivered_at', 'before', '2026-09-25T10:51:44+07:00')


def accepted(scope, case):
    return propose(scope, answer(case))[0]


def test_what_code_compared_reaches_the_screen_unmasked(scopes):
    kinds = set()
    for case in (case for case, row in CASES.items() if row['answer']):
        for row in accepted(scopes(case), case):
            assert mask_pii(row['checks']) == row['checks']
            kinds.add(row['checks']['name_check'])
    assert 'partner' in kinds and len(kinds) > 1


def test_an_open_choice_shows_every_way_and_names_the_record_that_settles_it(scopes):
    choice = settling(scopes('S38'))
    assert choice['total'] == 4 and choice['chosen'] is None and choice['holder'] == 'carrier'
    assert 'Xin GHN bảng kê của khoản 199.600 đ ngày 26/10' in choice['ask']
    # One reply is enough: no two ways would be described by the same line of the statement.
    assert len({way['tell'] for way in choice['ways']}) == 4
    assert all(way['taken_off'][0]['amount_vnd'] == 45500 and 'HARDVD' in way['tell'] for way in choice['ways'])


def test_one_reply_settles_every_open_case_that_has_rivals(scopes):
    rivals = 0
    for case in CASES:
        choice = settling(scopes(case))
        if choice and choice['ways']:
            rivals += 1
            assert choice['ask'] and len({way['tell'] for way in choice['ways']}) == len(choice['ways']), case
    assert rivals >= 20


def test_a_proposal_is_shown_next_to_its_rivals_without_asking_again(scopes):
    scope = scopes('S39')
    choice = settling(scope, accepted(scope, 'S39'))
    assert choice['chosen'] == 0 and choice['total'] == 4 and choice['ask'] == ''
    assert {tuple(pair) for pair in choice['ways'][0]['pairs']} == answer('S39')


def test_a_gap_no_record_explains_is_stated_to_the_dong(scopes):
    choice = settling(scopes('S24'))
    assert choice['ways'] == [] and choice['gap']['missing_vnd'] == 27000 and '27.000 đ chưa có chứng từ' in choice['ask']
    assert settling(scopes('S45'))['gap']['missing_vnd'] == 5000
    short = settling(scopes('S14'))
    assert short['holder'] == 'payer' and short['gap']['missing_vnd'] == 1000
