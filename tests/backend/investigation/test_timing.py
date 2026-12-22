"""Bills of the same amount told apart by the minutes between the bill and the money."""
import csv
from datetime import datetime
from pathlib import Path

import pytest

from backend.agents.fake import ScriptedLLM
from backend.api.pipeline import run_pipeline
from backend.investigation.api import run_investigation
from backend.investigation.links import checked_links
from backend.investigation.scope import CaseScope
from backend.investigation.timing import timing
from backend.shared_state.zones import InMemoryZoneStore

ROOT = Path(__file__).resolve().parents[3] / 'datasets/counter-cases'
AS_OF = datetime.fromisoformat('2026-12-02T23:59:59+07:00')
CASES = {row['case_id']: row for row in csv.DictReader((ROOT / 'answers.csv').open(encoding='utf-8-sig'))}


@pytest.fixture(scope='module')
def entries():
    run = run_pipeline(ROOT / 'package', AS_OF, {row['merchant_id'] for row in CASES.values()})
    assert not run.failures
    return {entry.merchant_id: entry for entry in run.results}


def scope(entries, case):
    entry = entries[CASES[case]['merchant_id']]
    result = CaseScope(entry.context, entry.release, CASES[case]['order_id'])
    result.widen()
    return result


def answer(case):
    credit, payment = CASES[case]['answer'].split('>')
    return f'bank_statement:{credit}', f'payments:{payment}'


def test_time_settles_only_what_it_can_prove(entries):
    settled = {case: {(ref, row['settled']) for ref, row in timing(scope(entries, case)).items() if row['settled']} for case in CASES}
    for case in ('T01', 'T03', 'T05', 'T09', 'T11'):
        assert answer(case) in settled[case], case
    # Two bills both possible, a shop without history, a table number that has to choose, no clock time, a scan while printing.
    assert not any(settled[case] for case in ('T02', 'T04', 'T06', 'T07', 'T10', 'T12'))


def test_the_pace_comes_from_booked_sales_of_the_same_shop(entries):
    row, = timing(scope(entries, 'T05')).values()
    assert (row['basis'], row['pace']) == ('shop_pace', dict(payments=24, slowest=9))
    row, = timing(scope(entries, 'T06')).values()
    assert row['pace'] is None and {bill['fit'] for bill in row['bills']} == {'fits'}


def test_a_link_needs_wording_or_a_clock_that_leaves_one_bill(entries):
    source, target = answer('T01')
    group, = checked_links([dict(source=source, target=target)], scope(entries, 'T01'), {})[0]
    assert group['support'] == [] and group['checks']['clock']['basis'] == 'issue_order'
    other = next(bill['payment'] for bill in timing(scope(entries, 'T01'))[source]['bills'] if bill['payment'] != target)
    assert checked_links([dict(source=source, target=other)], scope(entries, 'T01'), {source: ['CK']})[1][0]['reason'] == 'paid_before_order'
    open_case = scope(entries, 'T02')
    credit, row = next(iter(timing(open_case).items()))
    assert checked_links([dict(source=credit, target=row['bills'][0]['payment'])], open_case, {})[1][0]['reason'] == 'no_quoted_source'


def test_the_investigator_gets_the_minutes_only_when_the_statement_prints_them(entries):
    for case, present in (('T01', True), ('T10', False)):
        entry, llm = entries[CASES[case]['merchant_id']], ScriptedLLM({'investigation': [dict(claims=[])]}, model='cx/gpt-6.1-terra')
        run_investigation(InMemoryZoneStore(), entry.context, entry.release, CASES[case]['order_id'], llm, AS_OF, mode='live')
        assert ('bill_and_money_times' in str(llm.calls[0]['messages'][1:])) is present
