"""P04. Two independent owner sessions compete with a receipt and a trusted fee publication."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from dataclasses import replace
from datetime import date, datetime, timedelta
from http.cookiejar import CookieJar
import json
from threading import Barrier
from urllib.error import HTTPError
from urllib.request import build_opener, HTTPCookieProcessor, Request

import pytest

from backend.api.db_client import DatabaseClient
from backend.api.pipeline import evaluate_snapshot, publication_body, run_pipeline
from backend.api.server import FinoraApi, serve
from backend.cli import DEFAULT_AS_OF
from backend.data_integration.snapshot import seal
from backend.financial_intelligence.forecast import charge_terms
from backend.financial_intelligence.matching import build_index
from backend.policy_catalog import build_policy
from backend.shared_state.locking import merchant_lock
from database.server import serve as serve_db
from test_receipt_recovery import SYNTHETIC
from test_refund_receipts import PARTIAL, PENDING, _start

MID, CONTROL, ORDER = 'MCH-901', 'MCH-902', 'ORD-80007'
ROOT = f'/api/merchants/{MID}/'
CASE = ROOT + 'cases/' + ORDER
TERMS = 'merchant_provider_contracts'


def _snapshot(ctx, *, reprice=False):
    """Synthetic normalized inputs only. Neither OCR output nor a user note can change rates."""
    source = ctx.snapshot
    rows, references = dict(source.collections), dict(source.reference_inputs)
    second = next(p for p in rows['payments'] if p.key == 'PAY-800016')
    if reprice:
        old = next(r for r in references[TERMS] if r.get('provider_code') == 'VNPAY')
        assert old.get('percent_bps') == 88
        name = 'P04-NEW'
        new = replace(old, key=name, ref=replace(old.ref, key=name),
                      fields=dict(old.fields, contract_id=name, effective_from=date(2026, 9, 16), percent_bps=100))
        expired = replace(old, fields=dict(old.fields, effective_to=date(2026, 9, 15)))
        references[TERMS] = (*(entry for entry in references[TERMS] if entry != old), expired, new)
        revised = second.fields  # A new contract changes expected fees only.
    else:
        revised = {k: v + timedelta(days=1) if k in ('initiated_at', 'completed_at') else v
                   for k, v in second.fields.items()}
    rows['payments'] = tuple(replace(p, fields=revised) if p == second else p for p in rows['payments'])
    snap = seal(replace(source, collections=rows, reference_inputs=references))
    return evaluate_snapshot(replace(ctx, snapshot=snap, policy=build_policy(snap)))


def _receipt(csv):
    return (csv.replace('MCH-011', MID).replace('ORD-00373', ORDER).replace('PAY-000369', 'PAY-800016')
            .replace('16/09/', '18/09/'))


def _session(base, actor):
    client = build_opener(HTTPCookieProcessor(CookieJar()))

    def request(path, payload=None):
        req = Request(base + path, data=json.dumps(payload).encode() if payload is not None else None,
                      headers={'Content-Type': 'application/json'})
        try:
            with client.open(req, timeout=45) as response:
                return response.status, json.load(response)
        except HTTPError as exc:
            return exc.code, json.load(exc)

    code, data = request('/api/session', {'account_id': actor})
    assert code == 200 and data['principal']['account_id'] == actor
    return request


def _parallel(*jobs):
    start = Barrier(len(jobs), timeout=20)

    def launch(job):
        start.wait()
        return job()

    with ThreadPoolExecutor(len(jobs)) as pool:
        return list(pool.map(launch, jobs))


@pytest.mark.parametrize('order', ['race', 'handoff_first', 'fee_first'])
def test_two_sessions_reprice_receipt_and_sign(tmp_path, monkeypatch, order):
    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'off')
    with ExitStack() as stack:
        db = serve_db(0, tmp_path / 'p04.sqlite', quiet=True, token='test-only')
        stack.callback(db.store.close)
        stack.callback(db.server_close)
        stack.callback(db.shutdown)
        client = DatabaseClient(_start(db), token='test-only')
        for entry in run_pipeline(SYNTHETIC, datetime.fromisoformat(DEFAULT_AS_OF), {MID, CONTROL}).results:
            if entry.merchant_id == MID:
                entry = _snapshot(entry.context)
            client.publish(entry.merchant_id, publication_body(entry, None))
        control = client.active_release(CONTROL)
        api = FinoraApi(client, dataset=SYNTHETIC, account_stores=((MID, 'owner'),))
        api.sync()
        server = serve(api, 0, quiet=True)
        stack.callback(server.server_close)
        stack.callback(server.shutdown)
        base = _start(server)
        maker = _session(base, 'ACC-MAI')
        phone, laptop = _session(base, 'ACC-LEHA'), _session(base, 'ACC-LEHA')

        def reprice():
            # Exercise the transactional publication boundary using a checked reference input.
            # Preserve any receipt that won the race, using the current financial head.
            with api._lock, merchant_lock(MID):
                head = client.active_release(MID)
                update = _snapshot(api.binding(MID)[0], reprice=True)
                client.publish(MID, publication_body(update, head))
                api.sync()
                api.workflow.ensure_cases(update.release)
                return update.release.release_id

        def preview(csv):
            payload = dict(release_id=client.active_release(MID)['release_id'], csv=_receipt(csv))
            code, result = maker(ROOT + 'receipts/preview', payload)
            assert code == 200 and result['can_apply'], result
            return dict(payload, confirm=True, preview_id=result['preview_id'])

        apply = ROOT + 'receipts/apply'
        original = client.active_release(MID)['release_id']
        plan = maker(CASE + '/propose', {})[1]['proposal']
        assert plan['recoverable_vnd'] == 931_000 and plan['approval_requirement']['approvers_required'] == 2
        proof = dict(release_id=original, reference='CHECK-P04-18', transactions=[
            dict(payment_id='PAY-800016', provider_txn_id='TXN-800016', amount_vnd=931_000)])
        assert maker(ROOT + 'proposals/' + plan['proposal_id'] + '/approve',
                     dict(version=plan['version'], refund_verification=proof))[0] == 200
        sign = dict(decision='approve', proposal_id=plan['proposal_id'], proposal_version=plan['version'])
        send = dict(proposal_id=plan['proposal_id'], version=plan['version'])
        second = CASE + '/approvals/step-2'
        devices = [lambda user=user: user(second, sign)[0] for user in (phone, laptop)]
        command = preview(PARTIAL)
        if order == 'handoff_first':
            assert sorted(_parallel(*devices)) == [200, 409]
            assert phone(CASE + '/handoff', send)[0] == 200
            _, response = _parallel(reprice, lambda: maker(apply, command))
        else:
            if order == 'fee_first':
                reprice()
            a, b, response, *_ = _parallel(*devices, lambda: maker(apply, command),
                                           *([reprice] if order == 'race' else []))
            assert sorted([a, b]) in ([409, 409], [200, 409])
            if order == 'fee_first':
                assert a == b == 409
        if response[0] == 409:
            command = preview(PARTIAL)
            response = maker(apply, command)
        assert response[0] == 200 and response[1]['applied'] and not response[1]['projection_pending'], response
        assert maker(apply, command)[1]['duplicate']
        assert phone(second, sign)[0] == laptop(second, sign)[0] == 409
        assert laptop(CASE + '/handoff', send)[0] == 409
        assert not phone('/api/owner/approvals')[1]['items']
        ctx, current = api.binding(MID)
        ix = build_index(ctx.snapshot, frozenset(t.provider_code for t in ctx.policy.contracts), ctx.engine_config)
        prices = charge_terms(ix, ctx.policy, ix.orders[ORDER])
        assert [(prices[key]['contract_id'], prices[key]['contractual_fee_vnd'])
                for key in ('PAY-800015', 'PAY-800016')] == [('SIM-901-CTR-0107', 8193), ('P04-NEW', 9310)]
        balance = next(row for row in current.orders if row.order_id == ORDER).refund_balance
        assert balance['remaining_vnd'] == balance['max_new_request_vnd'] == 631_000
        pending = preview(PENDING)
        assert maker(apply, pending)[0] == 200
        fresh = FinoraApi(client, dataset=SYNTHETIC)
        fresh.sync()
        _, latest = fresh.binding(MID)
        balance = next(row for row in latest.orders if row.order_id == ORDER).refund_balance
        assert balance['remaining_vnd'] == balance['pending_vnd'] == 631_000 and balance['max_new_request_vnd'] == 0
        store = fresh.workflow.store
        history = store.outbox(MID, 'ApprovalRecorded')
        assert history[0]['attributes']['step'] == 1 and len(history) in (1, 2)
        assert len(store.list('Z6', 'HandoffRecord', MID)) == int(order == 'handoff_first')
        assert len(store.list('Z1', 'refund_csv', MID)) == 2
        assert client.active_release(CONTROL) == control
