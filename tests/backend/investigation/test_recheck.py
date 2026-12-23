"""A match is a hypothesis: the whole reconciliation runs again with it, on a copy, before anyone sees it."""
import csv
import hashlib
import json
import shutil
from datetime import datetime
from pathlib import Path

import pytest

from backend.agents.fake import ScriptedLLM
from backend.api.pipeline import run_pipeline
from backend.investigation import links
from backend.investigation.api import run_investigation
from backend.investigation.recheck import hypotheses, payments_of, recheck, reconcile_all, singled_out
from backend.investigation.scope import CaseScope
from backend.investigation.settle import settling
from backend.investigation.tools import InvestigationTools, KnowledgeReads
from backend.policy_engine.projections import investigation_view
from backend.shared_state.zones import InMemoryZoneStore

DATA = Path(__file__).resolve().parents[3] / 'datasets'
AS_OF = datetime.fromisoformat('2026-12-02T23:59:59+07:00')
KIND = {'PAY': 'payments', 'RFD': 'refunds', 'SHP': 'cod_shipments'}


def rows_of(name):
    with (DATA / name / 'answers.csv').open(encoding='utf-8-sig') as file:
        return {row['case_id']: row for row in csv.DictReader(file)}


@pytest.fixture(scope='module')
def shops():
    loaded = {}

    def case(name, case_id):
        rows = rows_of(name)
        if name not in loaded:
            run = run_pipeline(DATA / name / 'package', AS_OF, {row['merchant_id'] for row in rows.values()})
            assert not run.failures
            loaded[name] = {entry.merchant_id: entry for entry in run.results}
        row = rows[case_id]
        entry = loaded[name][row['merchant_id']]
        scope = CaseScope(entry.context, entry.release, row['order_id'])
        scope.widen()
        pairs = [pair.split('>') for pair in row['answer'].split('|') if pair]
        return scope, frozenset((f'bank_statement:{a}', f'{KIND[b[:3]]}:{b}') for a, b in pairs), entry
    return case


def test_every_right_answer_closes_its_orders_and_hurts_no_other(shops):
    for name in ('hard-cases', 'sourced-cases', 'counter-cases', 'incident-cases'):
        for case_id in (key for key, row in rows_of(name).items() if row['answer']):
            scope, answer, _ = shops(name, case_id)
            result = recheck(scope, answer)
            assert result['status'] == 'closes' and result['orders'], (case_id, result)
            assert all(row['received_after_vnd'] > (row['received_before_vnd'] or 0) for row in result['orders'])


def test_a_match_that_leaves_money_unexplained_fails(shops):
    scope, answer, _ = shops('hard-cases', 'H01')          # one transfer that pays two orders
    result = recheck(scope, frozenset(sorted(answer)[:1]))
    assert result['status'] == 'fails' and 'totals_differ' in result['problems']


def test_a_partner_payout_is_priced_with_the_contract_not_with_the_amount_the_shop_noted(shops):
    scope, answer, _ = shops('sourced-cases', 'S25')       # a payout less the freight of a returned parcel
    assert recheck(scope, answer)['status'] == 'closes'
    without = frozenset(link for link in answer if link[1].startswith('payments:'))
    assert 'payout_differs_from_contract' in recheck(scope, without)['problems']


def test_the_run_is_a_trial_and_changes_nothing(shops):
    scope, answer, entry = shops('hard-cases', 'H01')
    before = (entry.release.release_id, dict(scope._index.bank_payment), entry.context.snapshot.semantic_digest,
              len(entry.context.snapshot.records('bank_statement')))
    reconcile_all(scope, answer)
    assert before == (entry.release.release_id, scope._index.bank_payment, entry.context.snapshot.semantic_digest,
                      len(entry.context.snapshot.records('bank_statement')))


def test_twins_both_reconcile_so_the_reader_is_told_to_look_at_the_grounds(shops):
    scope, answer, _ = shops('counter-cases', 'T07')
    result = reconcile_all(scope, answer)
    assert result['status'] == 'closes' and result['others_close'] == result['others_tried'] > 0


def test_a_match_that_does_not_reconcile_is_refused(shops, monkeypatch):
    scope, answer, _ = shops('counter-cases', 'T01')
    monkeypatch.setattr(links, 'reconcile_all', lambda *_: dict(status='fails', problems=['order_still_open']))
    (source, target), = answer
    accepted, rejected = links.checked_links([dict(source=source, target=target)], scope, {source: ['CK']})
    assert not accepted and rejected[0]['reason'] == 'does_not_reconcile'


def test_the_agent_can_reconcile_a_hypothesis_before_it_concludes(shops):
    scope, answer, entry = shops('hard-cases', 'H01')
    tools = InvestigationTools(scope, investigation_view(entry.context, scope), KnowledgeReads(lambda _: [], lambda: [], lambda: []),
                               lambda _: None, set())
    pairs = [dict(source=source, target=target) for source, target in sorted(answer)]
    first = next(iter(tools.simulate_allocation(pairs).values()))
    assert first['reconciliation']['status'] == 'closes' and first['basis'] == 'simulation_only'
    assert payments_of(scope, [dict(source='bank_statement:BNK-0', target=pairs[0]['target'])]) is None


def test_a_refuted_match_goes_back_to_the_agent_once_with_the_reason(shops):
    scope, answer, entry = shops('counter-cases', 'T01')
    (source, target), = answer
    late = next(ref for ref, row in scope.records.items() if ref.startswith('payments:') and ref != target and scope.is_open_transfer(row.key))
    amount = dict(statement='Báo có 85.000 đ.', ref=source, field='amount_vnd', relation='eq', value=scope.records[source].get('amount_vnd'), stance='supporting')
    llm = ScriptedLLM({'investigation': [dict(claims=[amount], proposed_links=[dict(source=source, target=to)]) for to in (late, target)]},
                      model='cx/gpt-6.1-terra')
    report = run_investigation(InMemoryZoneStore(), entry.context, entry.release, scope.case.case_key, llm, AS_OF, mode='live')
    assert [link['target'] for group in report.trace['proposed_links'] for link in group['links']] == [target]
    assert report.trace['previous_review']['verdict'] == 'match_refuted' and len(llm.calls) == 2
    assert 'the money arrived before this bill existed' in str(llm.calls[1]['messages'])


def test_the_way_code_singles_out_is_always_the_right_answer(shops):
    """It may stay silent. It may never point at a way the answer key refuses, nor at money that must stay open."""
    pointed = 0
    for name in ('hard-cases', 'sourced-cases', 'counter-cases', 'incident-cases'):
        for case_id in rows_of(name):
            if case_id == 'I6b':                             # its statement settles it before any agent runs
                continue
            scope, answer, _ = shops(name, case_id)
            if way := singled_out(scope):
                assert frozenset(way) == answer, (name, case_id)
                pointed += 1
    assert pointed >= 13


def test_money_left_open_against_a_named_way_is_questioned_once(shops):
    scope, answer, entry = shops('incident-cases', 'I1b')   # the payout names the sale and the refund it nets
    source = min(source for source, _ in answer)
    quote = dict(statement='Nội dung ghi hai đơn.', ref=source, field='source_text', relation='mentions', value='4101', stance='supporting')
    pairs = [dict(source=a, target=b) for a, b in sorted(answer)]
    for second, linked, calls in (([dict(claims=[quote], proposed_links=pairs)], True, 2), ([dict(claims=[quote])], False, 2)):
        llm = ScriptedLLM({'investigation': [dict(claims=[quote]), *second]}, model='cx/gpt-6.1-terra')
        report = run_investigation(InMemoryZoneStore(), entry.context, entry.release, scope.case.case_key, llm, AS_OF, mode='live')
        assert bool(report.trace.get('proposed_links')) is linked and len(llm.calls) == calls
        # The rule text never says the AI found nothing next to a match it proposes.
        assert ('AI không có thêm phát hiện.' in report.explanation['accountant']) is not linked
        assert ('AI đề xuất một cách ghép tiền' in report.explanation['accountant']) is linked
        assert report.trace['previous_review']['verdict'] == 'left_open'


def test_words_copied_into_a_refused_objection_still_support_the_match(shops):
    scope, answer, entry = shops('incident-cases', 'I1b')
    source = min(source for source, _ in answer)
    words = dict(statement='Nội dung ghi hai đơn.', ref=source, field='source_text', relation='mentions', value='4101',
                 stance='contradicting', against=dict(kind='engine_cause', target='NOT_A_CODE_OF_THIS_CASE'))
    amount = dict(statement='Báo có.', ref=source, field='amount_vnd', relation='eq', value=1020960, stance='supporting')
    for value, linked in (('4101', True), ('4999', False)):  # words the text does not hold support nothing
        reply = dict(claims=[amount, dict(words, value=value)], proposed_links=[dict(source=a, target=b) for a, b in sorted(answer)])
        llm = ScriptedLLM({'investigation': [reply, reply]}, model='cx/gpt-6.1-terra')
        report = run_investigation(InMemoryZoneStore(), entry.context, entry.release, scope.case.case_key, llm, AS_OF, mode='live')
        assert bool(report.trace.get('proposed_links')) is linked
        assert 'no_validated_conflicting_proposition' in {row['reason'] for row in report.rejected_claims}


def test_the_reserve_of_a_marketplace_is_settled_by_its_statement(shops):
    rows = rows_of('incident-cases')
    assert hypotheses(shops('incident-cases', 'I6a')[0]) == {}   # without it no set of sales gives the amount
    run = run_pipeline(DATA / 'incident-cases/package', AS_OF, {rows['I6b']['merchant_id']})
    (after,) = run.results
    assert {order.primary_code for order in after.release.orders} == {'NONE'}
    assert {order.money_state for order in after.release.orders} == {'received'}


def test_the_tickets_of_competing_orders_reach_the_agent(shops):
    scope, _, _ = shops('incident-cases', 'I4b')
    assert any(ref.startswith('ops_tickets:') for ref in scope.records)
    ways = hypotheses(scope)['ways']
    assert [bool(way.get('tickets')) for way in ways] == [False, True]


def test_a_crowd_of_equal_bills_is_tried_in_full_and_a_short_list_says_so(tmp_path):
    """Seventeen bills of the same amount wait for one transfer. None may drop out without the reader knowing."""
    package = tmp_path / 'package'
    shutil.copytree(DATA / 'counter-cases/package', package)
    row = rows_of('counter-cases')['T02']                    # two equal bills, one transfer, open
    listing = package / 'data/_manifest.json'
    manifest = json.loads(listing.read_text(encoding='utf-8'))
    for name in ('sales_orders', 'order_lines', 'payments', 'ar_subledger', 'gl_journal'):
        path = package / 'data' / f'{name}.csv'
        with path.open(encoding='utf-8-sig', newline='') as file:
            reader = csv.DictReader(file)
            fields, rows = reader.fieldnames, list(reader)
        own = [item for item in rows if row['order_id'] in item.values() or f"PAY-{row['order_id'][4:]}" in item.values()]
        for number in range(15) if own else ():
            swap = {row['order_id']: f'ORD-9{number:04}'}
            rows.extend({key: value.replace(row['order_id'], swap[row['order_id']]).replace(f"PAY-7{int(row['order_id'][5:]):05}", f'PAY-9{number:05}')
                         if key.endswith('_id') and key != 'merchant_id' else f'POS9{number:03}' if key in ('channel_order_ref', 'provider_order_ref') else value
                         for key, value in item.items()} for item in own)
        with path.open('w', encoding='utf-8-sig', newline='') as file:
            writer = csv.DictWriter(file, fields)
            writer.writeheader()
            writer.writerows(rows)
        manifest['files'][f'data/{name}.csv'] = dict(rows=len(rows), md5=hashlib.md5(path.read_bytes()).hexdigest())
    listing.write_text(json.dumps(manifest), encoding='utf-8')
    entry, = run_pipeline(package, AS_OF, {row['merchant_id']}).results
    scope = CaseScope(entry.context, entry.release, row['order_id'])
    scope.widen()
    found = hypotheses(scope)
    assert len(found['ways']) == 12 and found['also_possible'] == 5
    choice = settling(scope)
    assert choice['total'] == 17 and all(way['reconciles'] == 'closes' for way in choice['ways'])
    source, target = choice['ways'][0]['pairs'][0]
    tried = reconcile_all(scope, {(source, target)})
    assert (tried['others_tried'], tried['others_left'], tried['others_close']) == (16, 0, 16)
