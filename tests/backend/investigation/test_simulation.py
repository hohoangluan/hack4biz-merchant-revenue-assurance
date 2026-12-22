"""Allocation trials: R04 on a copy, never a balance change and never evidence."""
import csv
import hashlib
import io
import json
import shutil
from datetime import date, datetime, timedelta
from pathlib import Path

import pytest

from backend.agents.fake import ScriptedLLM
from backend.common.canonical import digest, to_plain
from backend.data_integration.service import ingest_package
from backend.financial_intelligence.context import EvaluationContext
from backend.financial_intelligence.engine import evaluate, index_context
from backend.financial_intelligence.matching import batch_gaps, open_transfers, transfer_credits, transfer_gaps
from backend.governance.identity import Principal
from backend.investigation.api import run_investigation
from backend.investigation.scope import CaseScope
from backend.investigation.simulation import MAX_ALTERNATIVES, MAX_GROUP_RECORDS, AllocationTrial, compact
from backend.investigation.tools import MAX_TOOL_CALLS, InvestigationTools, KnowledgeReads
from backend.policy_engine.projections import investigation_view
from backend.policy_catalog import build_policy
from backend.presentation.accountant import dossier
from backend.recovery.actions import obligation_groups
from backend.recovery.context import bind_context
from backend.resolution import api as resolution
from backend.shared_state.zones import InMemoryZoneStore

PACKAGE = Path(__file__).resolve().parents[3] / 'datasets/merchant-scenarios/package'
AS_OF = datetime.fromisoformat('2026-12-02T23:59:59+07:00')
D = date(2026, 9, 7)


def build(tmp_path, edits, merchant='MCH-901'):
    """Feed changed source rows through the real intake and engine."""
    root = tmp_path / 'package'
    shutil.copytree(PACKAGE, root)
    manifest_path = root / 'data/_manifest.json'
    manifest = json.loads(manifest_path.read_text(encoding='utf-8-sig'))
    for name, edit in edits.items():
        path = root / f'data/{name}.csv'
        rows = edit(list(csv.DictReader(io.StringIO(path.read_text(encoding='utf-8-sig')))))
        out = io.StringIO()
        writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
        path.write_bytes(('\ufeff' + out.getvalue()).encode())
        manifest['files'][f'data/{name}.csv'].update(rows=len(rows), md5=hashlib.md5(path.read_bytes()).hexdigest())
    manifest_path.write_text(json.dumps(manifest), encoding='utf-8')
    snapshot = ingest_package(root, 'RCPT-TEST', AS_OF, merchants={merchant}).snapshots[merchant]
    ctx = EvaluationContext(snapshot, build_policy(snapshot), AS_OF)
    return ctx, evaluate(ctx)


def transfers(tmp_path, sales, credits):
    """sales: {id: (amount, payer)}; credits: {id: (day offset from D, amount, payer)}."""
    def add(rows, new):
        return rows + [{**rows[0], **row} for row in new]

    return build(tmp_path, {
        'sales_orders': lambda rows: add(rows, [dict(
            order_id=f'ORD-{key}', channel_order_ref=f'REF{key}', order_time='2026-09-07T10:00:00+07:00',
            oms_settlement_status='unsettled', customer_name=payer,
            **dict.fromkeys(('oms_paid_amount_vnd', 'gmv_vnd', 'seller_basis_vnd', 'customer_payable_vnd'), amount))
            for key, (amount, payer) in sales.items()]),
        'payments': lambda rows: add(rows, [dict(
            payment_id=f'PAY-{key}', order_id=f'ORD-{key}', provider_code='BANK', method_code='TRANSFER',
            provider_txn_id='', provider_order_ref='', initiated_at='2026-09-07T10:00:00+07:00', completed_at='',
            status='pending', amount_vnd=amount, fee_vnd=0, net_vnd=amount, payer_name=payer)
            for key, (amount, payer) in sales.items()]),
        'ar_subledger': lambda rows: add(rows, [dict(
            order_id=f'ORD-{key}', invoice_ar_vnd=amount, revenue_511_vnd=amount, bank_booked_vnd=amount)
            for key, (amount, _) in sales.items()]),
        'bank_statement': lambda rows: add(rows, [dict(
            statement_line_id=key, booking_date=D + timedelta(days=day), value_date=D + timedelta(days=day),
            amount_vnd=amount, counterparty=payer, bank_ref=key, end_to_end_id='', description='')
            for key, (day, amount, payer) in credits.items()]),
    })


def pair(credit, payment):
    return dict(source=f'bank_statement:{credit}', target=f'payments:PAY-{payment}')


def gateway(ctx, release, key):
    scope = CaseScope(ctx, release, key)
    empty = KnowledgeReads(lambda subject: [], lambda: [], lambda: [])
    return InvestigationTools(scope, investigation_view(ctx, scope), empty, lambda code: None, {'Người mua bí mật'})


def simulate(ctx, release, key, *pairs):
    return list(gateway(ctx, release, key).simulate_allocation(list(pairs)).values())


TWO_SALES = {'X01': (120000, 'Người mua bí mật'), 'W02': (120000, 'Khách W')}


@pytest.fixture(scope='module')
def ambiguous(tmp_path_factory):
    """AC-M3.1: two 120,000 VND obligations and one 120,000 VND credit of unknown purpose."""
    return transfers(tmp_path_factory.mktemp('ambiguous'), TWO_SALES, {'CR-1': (2, 120000, 'KHONG RO')})


def test_two_obligations_and_one_credit_stay_open_and_unallocated(ambiguous):
    ctx, release = ambiguous
    assert [row.layer for row in release.allocations if row.source.key == 'CR-1'] == ['bank->unapplied']
    row, = simulate(ctx, release, 'ORD-X01')
    assert row['outcome'] == 'ambiguous' and not row['unique'] and not row['truncated']
    assert row['before'] == row['after'] == {'open_vnd': 240000, 'unallocated_vnd': 120000}
    assert row['alternatives'] == [[['bank_statement:CR-1', 'payments:PAY-W02']],
                                   [['bank_statement:CR-1', 'payments:PAY-X01']]]
    assert row['needed'] and row['basis'] == 'simulation_only'

    stated, = simulate(ctx, release, 'ORD-X01', pair('CR-1', 'X01'))
    assert stated['outcome'] == 'ambiguous' and stated['pairs'][0]['other_candidates'] == 1
    assert stated['alternatives'] == [[['bank_statement:CR-1', 'payments:PAY-W02']]]
    assert stated['after'] == {'open_vnd': 240000, 'unallocated_vnd': 120000}
    assert stated['if_proved'] == {'open_vnd': 120000, 'unallocated_vnd': 0}


def test_a_contested_credit_keeps_both_causes_open_until_one_match_remains(ambiguous, tmp_path):
    # AC-M3.1: no collection from either payer while one unallocated credit may belong to both.
    ctx, release = ambiguous
    for key in ('ORD-X01', 'ORD-W02'):
        context = bind_context(ctx, release, key)
        assert context.ref.cause_status == 'suspected' and context.ref.money_state == 'short'
        assert not obligation_groups(context)
    ctx, release = transfers(tmp_path, TWO_SALES, {})
    context = bind_context(ctx, release, 'ORD-X01')
    assert context.ref.cause_status == 'verified' and obligation_groups(context)


def test_one_credit_cannot_cover_two_transfers_even_when_the_sum_matches(tmp_path):
    ctx, release = transfers(tmp_path, {'X01': (70000, 'A'), 'W02': (50000, 'B')}, {'CR-1': (1, 120000, 'KHONG RO')})
    scope = CaseScope(ctx, release, 'ORD-X01')
    # The credit is no R04 candidate, so the case must already show it for the hypothesis to be stated at all.
    scope.records.update({row.ref.short(): row for name in ('bank_statement', 'payments')
                          for row in ctx.snapshot.records(name) if row.key in ('CR-1', 'PAY-W02')})
    row, = scope.trial.run([pair('CR-1', 'X01'), pair('CR-1', 'W02')])
    assert row['outcome'] == 'infeasible'
    assert [(item['kind'], item['difference_vnd']) for item in row['conflicts']] == [('credit_reused', 0)]
    assert [item['difference_vnd'] for item in row['pairs']] == [50000, 70000]
    assert row['after'] == {'open_vnd': 120000, 'unallocated_vnd': 120000}


def test_only_day_d_and_d_plus_five_are_candidates(tmp_path):
    ctx, release = transfers(tmp_path, {'X01': (120000, 'A')}, {
        f'CR-{day}': (day, 120000, 'KHONG RO') for day in (-1, 0, 5, 6)})
    row, = simulate(ctx, release, 'ORD-X01')
    assert row['outcome'] == 'ambiguous'
    assert {item['source'] for item in row['pairs']} == {'bank_statement:CR-0', 'bank_statement:CR-5'}
    assert {item['source']: item['reasons'] for item in row['rejected']} == {
        'bank_statement:CR--1': ['outside_window'], 'bank_statement:CR-6': ['outside_window']}
    assert '07/09/2026 đến 12/09/2026' in row['rejected'][0]['text']
    stated, = simulate(ctx, release, 'ORD-X01', pair('CR-0', 'X01'), pair('CR-5', 'X01'))
    assert stated['conflicts'][0]['kind'] == 'payment_split' and stated['conflicts'][0]['difference_vnd'] == 120000


@pytest.mark.parametrize('delta', [-1, 1])
def test_one_dong_off_is_infeasible_and_moves_nothing(tmp_path, delta):
    ctx, release = transfers(tmp_path, {'X01': (120000, 'A')}, {'CR-1': (1, 120000 + delta, 'A')})
    row, = simulate(ctx, release, 'ORD-X01', pair('CR-1', 'X01'))
    assert row['outcome'] == 'infeasible' and row['pairs'][0]['reasons'] == ['amount_differs']
    assert row['pairs'][0]['difference_vnd'] == delta and 'lệch 1 đ' in row['pairs'][0]['text']
    assert row['after'] == {'open_vnd': 120000, 'unallocated_vnd': 120000 + delta}
    found, = simulate(ctx, release, 'ORD-X01')
    assert found['outcome'] == 'no_candidate' and found['rejected'][0]['reasons'] == ['amount_differs']
    assert found['after'] == row['after']


def test_allocated_credit_names_its_owner_and_a_name_match_is_disclosed(tmp_path):
    ctx, release = transfers(tmp_path, {'X01': (120000, 'A'), 'W02': (120000, 'B')}, {'CR-1': (1, 120000, 'B')})
    row, = simulate(ctx, release, 'ORD-X01', pair('CR-1', 'X01'))
    assert row['outcome'] == 'infeasible' and row['pairs'][0]['reasons'] == ['credit_allocated']
    assert row['pairs'][0]['allocated_to'] == 'payments:PAY-W02' and 'PAY-W02' in row['pairs'][0]['text']
    assert row['after'] == {'open_vnd': 120000, 'unallocated_vnd': 0}
    owner, = CaseScope(ctx, release, 'ORD-X01').trial.run([pair('CR-1', 'W02')])
    assert owner['outcome'] == 'confirmed' and not owner['unique'] and owner['pairs'][0]['other_candidates'] == 1


def test_last_remaining_candidate_is_unique_but_still_only_a_trial(tmp_path):
    ctx, release = transfers(tmp_path, {'X01': (120000, 'A'), 'W02': (120000, 'B')},
                             {'CR-1': (1, 120000, 'B'), 'CR-2': (2, 120000, 'KHONG RO')})
    allocated = {row.source.key: row.layer for row in release.allocations}
    assert (allocated['CR-1'], allocated['CR-2']) == ('bank->order', 'bank->unapplied')
    row, = simulate(ctx, release, 'ORD-X01', pair('CR-2', 'X01'))
    assert row['outcome'] == 'unique' and row['unique'] and row['alternatives'] == []
    assert row['before'] == {'open_vnd': 120000, 'unallocated_vnd': 120000}
    assert row['after'] == {'open_vnd': 0, 'unallocated_vnd': 0} and row['needed']


@pytest.mark.parametrize('lost', ['credit', 'both'])
def test_cod_batch_is_tried_as_a_whole_net_of_fees(tmp_path, lost):
    def bank(rows):
        return [{**row, 'end_to_end_id': ''} if row['statement_line_id'] == 'BST-800038' else row for row in rows]

    def headers(rows):
        return [{**row, 'bank_reference': ''} if row['settlement_id'] == 'STL-80034' else row for row in rows]

    edits = {'bank_statement': bank, **({'settlements': headers} if lost == 'both' else {})}
    ctx, release = build(tmp_path, edits, 'MCH-902')
    batch = dict(source='bank_statement:BST-800038', target='settlements:STL-80034')
    row, = simulate(ctx, release, 'ORD-80041', batch)
    assert row['outcome'] == 'infeasible' and row['after'] == {'open_vnd': 643500, 'unallocated_vnd': 643500}
    assert row['pairs'][0]['reasons'] == ['missing_reference' if lost == 'both' else 'reference_differs', 'totals_equal']
    detail, = row['batches']
    assert (detail['lines_vnd'], detail['header_vnd'], detail['bank_vnd']) == (643500, 643500, 643500)
    assert detail['case_orders'] == [dict(order='sales_orders:ORD-80041', net_vnd=383000, expected_net_vnd=383000)]
    assert (detail['other_orders'], detail['other_orders_vnd'], detail['no_order_vnd']) == (1, 284500, -24000)
    # The other merchant order in the batch is counted, never named.
    assert 'ORD-80042' not in json.dumps(row)
    found, = simulate(ctx, release, 'ORD-80041')
    assert found['outcome'] == 'no_candidate' and found['rejected'][0]['source'] == batch['source']


@pytest.mark.parametrize('table,key,change,reason', [
    ('bank_statement', 'BST-800038', dict(account_no='TEST999'), 'wrong_account'),
    ('settlements', 'STL-80032', dict(bank_reference='E2ESTL80034'), 'reference_shared'),
])
def test_batch_account_and_reference_conflicts_follow_the_engine(tmp_path, table, key, change, reason):
    ctx, release = build(tmp_path, {table: lambda rows: [
        {**row, **change} if key in row.values() else row for row in rows]}, 'MCH-902')
    task, = [row for row in release.verification_tasks if row.target == 'settlements:STL-80034']
    assert task.candidates == ('bank_statement:BST-800038',)
    row, = [row for row in simulate(ctx, release, 'ORD-80041')
            if row['batches'][0]['settlement'] == 'settlements:STL-80034']
    assert 'ORD-80042' not in json.dumps(row)
    assert row['outcome'] == 'infeasible' and row['pairs'][0]['reasons'][0] == reason and row['needed']


def test_partner_lines_and_non_transfer_payments_keep_their_own_route(tmp_path):
    ctx, release = build(tmp_path, {})
    scope = CaseScope(ctx, release, 'BATCH-STL-80025')
    line = next(ref for ref in scope.records if ref.startswith('settlement_lines:'))
    owner = scope.trial.ix.line_order[line.split(':')[1]]
    other = next(ref for ref in scope.records if ref.startswith('sales_orders:') and not ref.endswith(owner))
    assert scope.trial.run([dict(source=line, target=f'sales_orders:{owner}')])[0]['outcome'] == 'confirmed'
    wrong, = scope.trial.run([dict(source=line, target=other)])
    assert wrong['pairs'][0]['allocated_to'] == f'sales_orders:{owner}' and wrong['outcome'] == 'infeasible'
    payment = next(ref for ref in scope.records if ref.startswith('payments:'))
    direct, = scope.trial.run([dict(source='bank_statement:BST-800026', target=payment)])
    assert direct['pairs'][0]['reasons'] == ['credit_allocated', 'not_direct_transfer']
    odd, = scope.trial.run([dict(source=payment, target=line)])
    assert odd['pairs'][0]['reasons'] == ['unsupported_pair'] and odd['after'] == odd['before']


@pytest.mark.parametrize('key,reason', [('BATCH-STL-80025', 'amount_differs'), ('BATCH-STL-80022', 'lines_differ'),
                                        ('ORD-80028', 'payout_reversed')])
def test_linked_batches_report_the_exact_gap(tmp_path, key, reason):
    ctx, release = build(tmp_path, {})
    row, = simulate(ctx, release, key)
    assert row['outcome'] == 'infeasible' and all(item['reasons'] == [reason] for item in row['pairs'])
    detail, = row['batches']
    finding = next(item for item in release.findings if item.code in (
        'ENG_BATCH_BANK_GAP', 'ENG_BATCH_HEADER_GAP', 'ENG_PAYOUT_REVERSAL') and detail['settlement'] in item.evidence)
    assert {name: finding.details[name] for name in ('lines_vnd', 'header_vnd', 'bank_vnd')} == {
        name: detail[name] for name in ('lines_vnd', 'header_vnd', 'bank_vnd')}


def test_search_is_bounded_and_says_so(tmp_path):
    count = 6
    ctx, release = transfers(tmp_path, {f'S{i}': (120000, 'A') for i in range(count)},
                             {f'CR-{i}': (1, 120000, 'KHONG RO') for i in range(count)})
    row, = simulate(ctx, release, 'ORD-S0')
    assert row['outcome'] == 'ambiguous' and row['truncated'] and not row['unique']
    assert len(row['alternatives']) == len(row['pairs']) == MAX_ALTERNATIVES
    assert 'hơn 12 cách' in row['summary'] and row['after']['open_vnd'] == count * 120000
    trial = AllocationTrial(index_context(ctx), {}, {}, 5)
    trial.pays_for = {f'b{i}': [f'p{j}' for j in range(60)] for i in range(60)}
    trial.credits_for = {f'p{j}': [f'b{i}' for i in range(60)] for j in range(60)}
    payments, credits, cut = trial._group({'p0'}, set())
    assert cut and len(payments) + len(credits) == MAX_GROUP_RECORDS


def test_trial_and_engine_share_one_rule(ambiguous):
    ctx, release = ambiguous
    index = index_context(ctx)
    fits = {(b.key, p.key) for b in transfer_credits(index) for p in open_transfers(index)
            if not transfer_gaps(b, p, ctx.engine_config.transfer_window_days)}
    tasks = [task for task in release.verification_tasks if task.target == 'bank_statement:CR-1']
    assert {('CR-1', ref.split(':')[1]) for ref in tasks[0].candidates} == fits
    assert batch_gaps(10, 10, 9) == {'bank': -1} and batch_gaps(11, 10, None) == {'lines': 1}
    assert batch_gaps(None, 10, 10) == batch_gaps(5, None, 6) == {}


def _state(ctx, release):
    records = [(row.collection, row.payload_digest_input()) for name in ctx.snapshot.coverage
               for row in ctx.snapshot.records(name)]
    return digest(to_plain(records)), ctx.snapshot.snapshot_digest, digest(to_plain(release)), digest(
        to_plain(release.allocations)), digest(to_plain(evaluate(ctx)))


def test_simulation_leaves_ledger_snapshot_and_release_untouched(ambiguous):
    ctx, release = ambiguous
    before = _state(ctx, release)
    tools = gateway(ctx, release, 'ORD-X01')
    for pairs in ([], [pair('CR-1', 'X01')], [pair('CR-1', 'W02')], [pair('CR-1', 'X01'), pair('CR-1', 'W02')]):
        tools.simulate_allocation(pairs)
    assert _state(ctx, release) == before
    held = [*vars(tools.scope.trial).values(), *vars(tools.scope).values()]
    assert not any(hasattr(value, 'put') or hasattr(value, 'transaction') for value in held)


def test_other_merchants_records_and_unlinked_records_are_refused(ambiguous):
    ctx, release = ambiguous
    tools = gateway(ctx, release, 'ORD-X01')
    read = {tool.name: tool for tool in tools.definitions()}['simulate_allocation'].read
    with pytest.raises(PermissionError):
        read('MCH-902', {})
    refused = [read('MCH-901', {'hypothesis': [dict(source=ref, target='payments:PAY-X01')]}) for ref in (
        'bank_statement:BST-800038', 'bank_statement:BST-800001', 'bank_statement:NOPE')]
    # A record of another case and one that does not exist look the same.
    assert refused[0] == refused[1] == refused[2] and refused[0].keys() == {'not_simulated'}
    assert not tools.simulations
    shown = json.dumps(read('MCH-901', {}), ensure_ascii=False)
    assert 'bí mật' not in shown and 'KHONG RO' not in shown and 'Khách W' not in shown
    # Hidden rivals still count against uniqueness, without a name.
    del tools.scope.records['payments:PAY-W02']
    row, = tools.scope.trial.run()
    assert row['outcome'] == 'ambiguous' and 'PAY-W02' not in json.dumps(row) and 'outside_case' in json.dumps(row)


def test_identical_call_is_answered_once_and_costs_nothing(ambiguous):
    ctx, release = ambiguous
    tools = gateway(ctx, release, 'ORD-X01')
    read = {tool.name: tool.read for tool in tools.definitions()}
    pairs = [pair('CR-1', 'X01'), pair('CR-1', 'W02')]
    first = read['simulate_allocation']('MCH-901', dict(hypothesis=pairs))
    again = read['simulate_allocation']('MCH-901', dict(hypothesis=pairs[::-1]))
    assert again['already_answered']['result_refs'] == list(first) == ['simulation:1']
    assert again['already_answered']['remaining_tool_calls'] == MAX_TOOL_CALLS - 1 and len(tools.simulations) == 1
    assert read['simulate_allocation']('MCH-901', {}).keys() == {'simulation:2'}
    assert 'already_answered' in read['simulate_allocation']('MCH-901', dict(hypothesis=[]))
    records = dict(ref_list=['payments:PAY-X01', 'payments:PAY-W02'], fields=['status', 'amount_vnd'])
    read['read_records']('MCH-901', records)
    assert 'already_answered' in read['read_records']('MCH-901', {
        'ref_list': records['ref_list'][::-1], 'fields': ['amount_vnd', 'status', 'status']})
    assert [call['status'] for call in tools.calls] == ['ok', 'repeated', 'ok', 'repeated', 'ok', 'repeated']
    assert tools.remaining_calls == MAX_TOOL_CALLS - 3


# ---------------------------------------------------------------------- scripted investigations
def call(name, **args):
    return dict(id=f'call-{name}', type='function', function=dict(name=name, arguments=json.dumps(args)))


def claim(ref, field, value, **extra):
    return dict(ref=ref, field=field, value=value, relation='eq', stance='supporting',
                statement='Đã đối chiếu chứng từ.', **extra)


class WatchedStore(InMemoryZoneStore):
    def __init__(self):
        super().__init__()
        self.written = []

    def put(self, zone, kind, *args, **kwargs):
        self.written.append((zone, kind))
        return super().put(zone, kind, *args, **kwargs)


def investigate(ctx, release, *replies):
    llm, store = ScriptedLLM({'investigation': list(replies)}), WatchedStore()
    report = run_investigation(store, ctx, release, 'ORD-X01', llm, ctx.as_of)
    return report, llm, store


READ = {'tool_calls': [call('read_trace', case_key='ORD-X01'), call(
    'read_records', ref_list=['bank_statement:CR-1', 'payments:PAY-X01'], fields=['amount_vnd', 'booking_date', 'status'])]}
TRY = {'tool_calls': [call('simulate_allocation'),
                      call('simulate_allocation', hypothesis=[pair('CR-1', 'X01')])]}


def test_agent_simulates_competing_hypotheses_and_leaves_the_cause_open(ambiguous):
    ctx, release = ambiguous
    before = _state(ctx, release)
    text = 'Báo có CR-1 khớp số tiền với hai giao dịch. Phép thử chưa phân định được. Cần biên lai của người trả.'
    report, llm, store = investigate(ctx, release, READ, TRY, {
        'claims': [claim('bank_statement:CR-1', 'amount_vnd', 120000)], 'ai_assessment': 'insufficient',
        'explanation': {'accountant': text, 'owner': 'Có khoản tiền chưa rõ của đơn nào. Kế toán đang kiểm tra.'}})
    request = json.loads(llm.calls[0]['messages'][1]['content'])
    assert request['remaining_tool_calls'] == MAX_TOOL_CALLS and request['open_allocations'] == {
        'sources': ['bank_statement:CR-1'], 'targets': ['payments:PAY-W02', 'payments:PAY-X01']}
    assert report.source == 'ai' and report.prompt_version == 'v11'
    assert report.explanation['accountant'] == text
    shown = report.trace['simulations']
    assert [(row['mode'], row['outcome'], row['alternatives']) for row in shown.values()] == [
        ('enumerated', 'ambiguous', 2), ('stated', 'ambiguous', 1)]
    assert all(row['basis'] == 'simulation_only' for row in shown.values())
    assert report.cause_status == CaseScope(ctx, release, 'ORD-X01').case.cause_status
    assert store.written == [('Z4a', 'InvestigationReport')] and _state(ctx, release) == before
    assert 'bí mật' not in json.dumps(llm.calls, ensure_ascii=False)


def test_an_open_match_is_valid_counter_evidence_and_keeps_the_explanation(ambiguous):
    ctx, release = ambiguous
    against = {'kind': 'engine_cause', 'target': 'FALSE_PAYMENT_SUCCESS'}
    text = 'Báo có CR-1 khớp số tiền với hai giao dịch. Cần biên lai của người trả.'
    answer = {'claims': [{**claim('bank_statement:CR-1', 'amount_vnd', 120000), 'stance': 'contradicting', 'against': against}],
              'ai_assessment': 'alternative_suspected', 'explanation': {'accountant': text, 'owner': 'Kế toán đang kiểm tra.'}}
    report, *_ = investigate(ctx, release, READ, TRY, answer)
    assert not report.rejected_claims and report.ai_assessment == 'alternative_suspected'
    assert report.explanation['accountant'] == text and report.cause_status == 'suspected'
    # Another field of the same credit says nothing about whether the money arrived.
    other = {**answer, 'claims': [answer['claims'][0], {**claim('bank_statement:CR-1', 'direction', 'credit'),
                                                        'stance': 'contradicting', 'against': against}]}
    report, *_ = investigate(ctx, release, READ, TRY, other)
    assert [row['reason'] for row in report.rejected_claims] == ['no_validated_conflicting_proposition']
    assert report.explanation['accountant'] != text


def test_rules_alone_explain_an_open_match_and_pause_collection(ambiguous):
    ctx, release = ambiguous
    report = run_investigation(InMemoryZoneStore(), ctx, release, 'ORD-X01', None, AS_OF, mode='off')
    assert report.source == 'fallback' and 'tạm dừng nhắc thu' in report.explanation['owner']
    assert all(key in report.explanation['accountant'] for key in ('CR-1', 'PAY-X01', 'PAY-W02'))


@pytest.mark.parametrize('stance', ['supporting', 'contradicting'])
def test_a_simulation_can_never_carry_a_claim_or_a_hypothesis(ambiguous, stance):
    ctx, release = ambiguous
    cited = {**claim('simulation:1', 'outcome', 'ambiguous'), 'stance': stance,
             'against': {'kind': 'engine_cause', 'target': 'FALSE_PAYMENT_SUCCESS'}}
    only, *_ = investigate(ctx, release, TRY, {'claims': [cited]})
    assert only.source == 'fallback' and only.trace['stop_reason'] == 'no_valid_claims' and not only.claims
    assert [row['reason'] for row in only.rejected_claims] == ['simulation_is_not_evidence']
    assert only.trace['simulations']  # what was tried stays visible even when the answer is rejected

    code = 'FALSE_PAYMENT_SUCCESS'
    mixed, *_ = investigate(ctx, release, READ, TRY, {
        'claims': [claim('payments:PAY-X01', 'status', 'pending')],
        'explanation': {'accountant': 'Phép thử đã chứng minh tiền thuộc đơn này.', 'owner': 'Đang kiểm tra.'},
        'proposed_hypotheses': [dict(code=code, statement='Cần kiểm tra thêm.', refs=refs)
                                for refs in (['simulation:1'], ['simulation:1', 'payments:PAY-X01'])]})
    assert mixed.source == 'ai' and [row['refs'] for row in mixed.proposed_hypotheses] == [['payments:PAY-X01']]
    assert 'Phép thử' not in mixed.explanation['accountant']
    assert mixed.trace['narrative']['explanation:accountant'] == 'simulation_is_not_evidence'


def test_accountant_dossier_shows_the_trial_and_opens_its_records(ambiguous):
    ctx, release = ambiguous
    _, _, store = investigate(ctx, release, READ, TRY, {'claims': [claim('payments:PAY-X01', 'status', 'pending')]})
    resolution.sync_cases(store, release)
    data = dossier(store, ctx, release, 'ORD-X01', Principal('acc', 'Kế toán', {'MCH-901': 'accountant'}))
    shown = data['report']['trace']['simulations']
    assert 'Giữ 240.000 đ còn mở và 120.000 đ chưa phân bổ' in shown['simulation:1']['summary']
    refs = {item[side] for row in shown.values() for item in row['pairs'] for side in ('source', 'target')}
    assert refs == {'bank_statement:CR-1', 'payments:PAY-W02', 'payments:PAY-X01'} <= set(data['evidence'])


def test_repeated_calls_in_a_run_keep_the_budget_for_new_questions(ambiguous):
    ctx, release = ambiguous
    same = {'tool_calls': [call('simulate_allocation')] * 6}
    report, llm, _ = investigate(ctx, release, same, same, READ,
                                 {'claims': [claim('payments:PAY-X01', 'status', 'pending')]})
    assert report.source == 'ai' and len(report.trace['simulations']) == 1
    assert sum(row['status'] == 'repeated' for row in report.trace['tools']) == 11
    assert 'already_answered' in llm.calls[1]['messages'][-1]['content']


def test_compact_summary_keeps_reasons_without_the_search_detail(ambiguous):
    ctx, release = ambiguous
    row = compact(simulate(ctx, release, 'ORD-X01', pair('CR-1', 'X01'), pair('CR-1', 'W02'))[0])
    assert row['alternatives'] == 2 and 'if_proved' not in row and len(row['conflicts']) == 1
    assert set(row['pairs'][0]) == {'source', 'target', 'status', 'text'}
