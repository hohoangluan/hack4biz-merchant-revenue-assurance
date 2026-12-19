"""Source counterevidence and signed human objections pause claims independently of model availability."""
from dataclasses import replace

import pytest

from backend.financial_intelligence.engine import evaluate
from backend.governance import decision_review
from backend.governance.identity import Principal
from backend.investigation.api import get_report, run_investigation
from backend.investigation.human import record_disposition
from backend.investigation.scope import CaseScope
from backend.presentation.accountant import dossier
from backend.recovery.api import propose, revise
from backend.resolution import api as resolution
from backend.shared_state.errors import VersionConflict
from backend.shared_state.zones import InMemoryZoneStore

MID, KEY = 'MCH-018', 'ORD-00047'
ACTOR = Principal('acc', 'Kế toán', {MID: 'accountant'})


@pytest.fixture
def gate(demo, monkeypatch):
    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'off')
    return InMemoryZoneStore(), *demo[MID]


@pytest.mark.parametrize('status,dated', [('remitted', False), ('pending', True), ('remitted', True)])
def test_reported_transfer_without_bank_receipt(gate, status, dated):
    store, ctx, _ = gate
    collections = dict(ctx.snapshot.collections)
    collections['cod_shipments'] = tuple(
        replace(r, fields={**r.fields, 'remittance_status':status, 'remitted_at':ctx.as_of if dated else None})
        if r.key == 'SHP-000003' else r for r in collections['cod_shipments'])
    ctx = replace(ctx, snapshot=replace(ctx.snapshot, collections=collections, snapshot_digest='new-proof'))
    release = evaluate(ctx)
    resolution.sync_cases(store, release)
    # C05 must also be safe if the case has never been investigated.
    initial = dossier(store, ctx, release, KEY, ACTOR)
    assert initial['case']['amount_at_stake_vnd'] == 418460 and 'mã lô' in initial['form']['message']
    draft = propose(store, ctx, release, KEY, None, ctx.as_of)
    assert draft.action_kind == 'request_data' and draft.recoverable_vnd == 0
    assert 'claim_cod' not in draft.valid_actions
    resolution.consume_plan_proposed(store, MID, store.outbox(MID, 'ResolutionPlanProposed')[-1])
    data = dossier(store, ctx, release, KEY, ACTOR)
    assert data['orders'][0]['reported_remittance'] and data['case']['reported_remittance']
    for text in (draft.rationale, data['form']['message'], draft.draft_package['body']):
        assert 'mã lô' in text and 'Đề nghị chuyển tiền' not in text
    with pytest.raises(ValueError):
        revise(store, ctx, release, KEY, draft.version, 'Chuyển tiền ngay', 'Chuyển tiền ngay', principal=ACTOR)


@pytest.mark.parametrize('status', ['reported_remittance', None])
def test_objection_pauses_approved_plan_and_keeps_balance(gate, status):
    store, ctx, release = gate
    resolution.sync_cases(store, release)
    scope = CaseScope(ctx, release, KEY)
    initial = run_investigation(store, ctx, release, KEY, None, ctx.as_of)
    draft = propose(store, ctx, release, KEY, None, ctx.as_of)
    assert draft.action_code == 'claim_cod'
    resolution.consume_plan_proposed(store, MID, store.outbox(MID, 'ResolutionPlanProposed')[-1])
    payload = store.get('Z5', 'proposal', MID, KEY)
    record_disposition(store, ACTOR, KEY, 'rejected', None, 'Thông báo từ hãng.', False,
                       case=scope.case, evidence_status=status)
    assert decision_review.for_display(payload, store=store, merchant_id=MID)['blocking']
    assert get_report(store, MID, KEY) is None
    with pytest.raises(VersionConflict):
        resolution.approve(store, MID, ACTOR, KEY, draft.version)
    with pytest.raises(VersionConflict):
        revise(store, ctx, release, KEY, draft.version, 'Chuyển tiền', 'Chuyển tiền', principal=ACTOR)
    data = dossier(store, ctx, release, KEY, ACTOR)
    assert data['case']['evidence_hold'] and not data['proposal'] and not data['approvals']
    report = run_investigation(store, ctx, release, KEY, None, ctx.as_of)
    assert report.amount_at_stake_vnd == initial.amount_at_stake_vnd == 418460
    assert 'Tạm dừng' in report.explanation['owner']
    record_disposition(store, ACTOR, KEY, 'confirmed', None, 'Tiếp tục xác minh.', False, case=scope.case)
    replacement = propose(store, ctx, release, KEY, None, ctx.as_of)
    assert replacement.action_kind == 'request_data' and not replacement.recoverable_vnd
    with pytest.raises(ValueError):
        record_disposition(store, ACTOR, KEY, 'confirmed', None, 'Căn cứ kiểm tra', False, case=scope.case,
                           evidence_status='reviewed_original', reviewed_version=1)
    record_disposition(store, ACTOR, KEY, 'confirmed', None, 'Căn cứ kiểm tra', False, case=scope.case,
                       evidence_status='reviewed_original', reviewed_version=2)
    assert decision_review.for_display(payload, store=store, merchant_id=MID)['blocking']
    assert propose(store, ctx, release, KEY, None, ctx.as_of).action_code == 'claim_cod'


def _copy(record, key, **fields):
    return replace(record, key=key, ref=replace(record.ref, key=key), tokens=(), fields={**record.fields, **fields})


@pytest.mark.parametrize('reference', ['batch', 'order', 'missing'])
def test_candidate_search_never_allocates_a_whole_payout_or_reuses_old_claim(gate, reference):
    store, ctx, release = gate
    resolution.sync_cases(store, release)
    before = run_investigation(store, ctx, release, KEY, None, ctx.as_of)
    initial = propose(store, ctx, release, KEY, None, ctx.as_of)
    assert initial.action_code == 'claim_cod'
    resolution.consume_plan_proposed(store, MID, store.outbox(MID, 'ResolutionPlanProposed')[-1])
    old = store.get('Z5', 'proposal', MID, KEY)
    col = dict(ctx.snapshot.collections)
    primary = next(r for r in col['cod_shipments'] if r.key == 'SHP-000003')
    when = ctx.as_of
    # Two same-carrier remittances. No bank account, buyer or free text enters the leads.
    if reference != 'order':
        col['cod_shipments'] = tuple(_copy(r, r.key, remitted_at=when, remittance_status='remitted')
                                     if r == primary else r for r in col['cod_shipments']) + (
            _copy(primary, 'SHP-TEST', shipment_id='SHP-TEST', order_id='ORD-OTHER', tracking_no='JNT-OTHER',
                  remitted_at=when, remittance_status='remitted', cod_amount_vnd=100000, carrier_fee_vnd=0),)
    if reference == 'batch':
        col['settlements'] += (_copy(col['settlements'][0], 'STL-TEST', provider_code='JNT',
                                    settlement_id='STL-TEST', settlement_date=when.date(), net_vnd=518460,
                                    gross_credit_vnd=518460, gross_debit_vnd=0, bank_reference='BATCH-TEST'),)
        col['settlement_lines'] += (_copy(col['settlement_lines'][0], 'STL-TEST-1', provider_code='JNT',
                                           line_id='STL-TEST-1', settlement_id='STL-TEST', amount_vnd=518460,
                                           provider_txn_id=None, channel_order_ref=None),)
    bank = _copy(col['bank_statement'][0], 'BNK-TEST', statement_line_id='BNK-TEST', amount_vnd=518460,
                 bank_ref={'batch':'BATCH-TEST', 'order':'JNT00000002', 'missing':None}[reference],
                 booking_date=when.date(), value_date=when.date(), counterparty=None, end_to_end_id=None)
    other = replace(_copy(bank, 'BNK-OTHER'), merchant_id='MCH-011')
    col['bank_statement'] += (bank, other)
    refreshed = replace(ctx, snapshot=replace(ctx.snapshot, collections=col, snapshot_digest='proof-' + reference))
    updated = evaluate(refreshed)
    assert release.release_id != updated.release_id
    resolution.sync_cases(store, updated)
    store._db.active_release = lambda _: {'release_id':updated.release_id}
    with pytest.raises(VersionConflict):
        resolution.approve(store, MID, ACTOR, KEY, initial.version)
    data = dossier(store, refreshed, updated, KEY, ACTOR)
    assert data['proposal'] is None and data['report'] is None and data['prior_proposal']['version'] == old['version']
    review = data['cod_review']
    assert review['blocked'] and 'bank_statement:BNK-OTHER' not in review['source_refs']
    row = next(c for c in review['credits'] if c['ref'] == 'bank_statement:BNK-TEST')
    assert row['reason'] == {'batch':'batch_reference', 'order':'order_reference', 'missing':'same_day_sum'}[reference]
    assert row['missing_reference'] and 'bank_statement:BNK-TEST' in data['evidence']
    assert review['missing'] and 'counterparty' not in str(review) and 'account_no' not in str(review)
    report = run_investigation(store, refreshed, updated, KEY, None, when)
    assert report.cache_key != before.cache_key and report.amount_at_stake_vnd == 418460
    assert report.trace['counterevidence'][0]['credits'] == review['credits']
    safe = propose(store, refreshed, updated, KEY, None, when)
    assert safe.action_kind == 'request_data' and safe.recoverable_vnd == 0


def test_confirmed_bank_batch_retires_old_cod_conclusion(gate):
    store, ctx, release = gate
    resolution.sync_cases(store, release)
    run_investigation(store, ctx, release, KEY, None, ctx.as_of)
    draft = propose(store, ctx, release, KEY, None, ctx.as_of)
    resolution.consume_plan_proposed(store, MID, store.outbox(MID, 'ResolutionPlanProposed')[-1])
    col = dict(ctx.snapshot.collections)
    order = next(o for o in release.orders if o.order_id == KEY)
    now = ctx.as_of
    batch = 'STL-COD'
    account = col['bank_statement'][0].get('account_no')
    col['settlements'] += (_copy(col['settlements'][0], batch, settlement_id=batch, settlement_date=now.date(),
                                 paid_out_at=now, provider_code='JNT', net_vnd=418460, gross_credit_vnd=436000,
                                 gross_debit_vnd=17540, bank_account_no=account, bank_reference='E2E-COD'),)
    col['settlement_lines'] += tuple(
        _copy(col['settlement_lines'][0], 'LINE-' + name, line_id='LINE-' + name, settlement_id=batch,
              provider_code='JNT', provider_txn_id='TXN-000045', channel_order_ref='WEB00000039',
              line_type=name, amount_vnd=value) for name, value in order.expected.components.items() if value)
    col['bank_statement'] += (_copy(col['bank_statement'][0], 'CREDIT', statement_line_id='CREDIT', amount_vnd=418460,
                                    booking_date=now.date(), value_date=now.date(), end_to_end_id='E2E-COD'),)
    updated = replace(ctx, snapshot=replace(ctx.snapshot, collections=col, snapshot_digest='confirmed-cod'))
    refreshed = evaluate(updated)
    assert next(o for o in refreshed.orders if o.order_id == KEY).attributed_receipt_vnd == 418460
    assert not any(f.scope_id == KEY and f.code == 'COD_NOT_REMITTED' for f in refreshed.findings)
    resolution.sync_cases(store, refreshed)
    store._db.active_release = lambda _: {'release_id':refreshed.release_id}
    with pytest.raises(VersionConflict):
        resolution.approve(store, MID, ACTOR, KEY, draft.version)
    assert not any(r['case_ref']['case_key'] == KEY and r['case_ref']['primary_code'] == 'COD_NOT_REMITTED'
                   for r in resolution.queue(store, MID))
    data = dossier(store, updated, refreshed, KEY, ACTOR)
    assert not data['report'] and not data['proposal'] and not data['cod_review']
    assert data['case']['cod_cleared'] and data['case']['amount_at_stake_vnd'] == 0
