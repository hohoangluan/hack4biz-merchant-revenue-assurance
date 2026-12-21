"""Owner notes change the statement breakdown, never the released sales or obligations."""
from backend.api.pipeline import DEFAULT_DATASET
from backend.knowledge.bank_credits import credit_report
from test_case_flow import call
from test_receipt_recovery import services
from test_refund_receipts import MID, baseline, stack  # noqa: F401
from test_source_import import API, SAMPLE, item, stage


OWNER = 'ACC-LEHA'
PATH = f'/api/merchants/{MID}/bank-credits/BB-900/source'


def test_single_booking_period_switch_and_balanced_allocations(stack):
    from dataclasses import replace
    from backend.knowledge.bank_credits import _payouts

    def read(period):
        status, report = call(stack.url, f'/api/owner/dashboard?merchant_id={MID}&period={period}d', actor=OWNER)
        assert status == 200
        credits = report['bank_credits']
        assert credits['total_vnd'] == sum(row['amount_vnd'] for row in credits['items'])
        assert len(credits['items']) == len({row['statement_id'] for row in credits['items']})
        for row in credits['items']:
            if batch := row['batch']:
                assert sum(part['amount_vnd'] for part in batch['orders']) + batch['period_vnd'] == row['amount_vnd']
        return credits

    older = read(90)
    line, = [r for r in older['items'] if r['statement_id'] == 'BNK-000518']
    assert line['amount_vnd'] == 131_100
    assert line['batch'] == dict(batch_id='STL-00513', net_vnd=131_100, period_vnd=0,
                                 orders=[dict(order_id='ORD-00655', amount_vnd=131_100)])
    first, week, today, again = map(read, (28, 7, 1, 28))
    assert first == again and line not in first['items'] and older == read(90)
    assert len(first['items']) > len(week['items']) > len(today['items'])
    ctx, release = stack.api.binding(MID)
    # Refuse to split a receipt with ambiguous, omitted or duplicate signed components.
    for source in ('BNK-000518', 'STL-00513-006'):
        part = next(a for a in release.allocations if a.source.key == source)
        for changed in ([a for a in release.allocations if a != part], [*release.allocations, part]):
            assert 'BNK-000518' not in _payouts(ctx, replace(release, allocations=changed))


def dashboard(stack):
    status, data = call(stack.url, f'/api/owner/dashboard?merchant_id={MID}&period=1d', actor=OWNER)
    assert status == 200, data
    return data


def test_owner_tags_unknown_funding_with_cas_and_record_scope(stack):
    before = dashboard(stack)
    _, command = stage(stack, item())
    assert call(stack.url, API + 'apply', command)[1]['applied']
    report = dashboard(stack)
    assert before['totals']['sales_vnd'] == report['totals']['sales_vnd']
    credits = report['bank_credits']
    assert credits['unidentified_vnd'] - before['bank_credits']['unidentified_vnd'] == 60_000
    assert credits['total_vnd'] - before['bank_credits']['total_vnd'] == 60_000
    tx = next(row for row in credits['items'] if row['statement_id'] == 'BB-900')
    assert tx['editable'] and tx['version'] == 0 and tx['source'] == 'unidentified_credit'
    body = dict(release_id=tx['release_id'], expected_version=0, source='owner_funding')
    assert call(stack.url, PATH, body)[0] == 403
    assert call(stack.url, PATH.replace(MID, 'MCH-018'), body, OWNER)[0] == 403
    assert call(stack.url, PATH.replace('BB-900', 'OTHER'), body, OWNER)[0] == 404
    assert call(stack.url, PATH, dict(body, source='sale'), OWNER)[0] == 400
    assert call(stack.url, PATH, dict(body, expected_version=True), OWNER)[0] == 400
    assert call(stack.url, PATH, dict(body, release_id='stale'), OWNER)[0] == 409
    status, result = call(stack.url, PATH, body, OWNER)
    assert status == 200 and result['version'] == 1, result
    assert call(stack.url, PATH, body, OWNER)[0] == 409
    updated = dashboard(stack)
    assert updated['totals'] == report['totals'] and updated['position'] == report['position']
    tagged = updated['bank_credits']
    assert tagged['unidentified_vnd'] == credits['unidentified_vnd'] - 60_000
    assert tagged['non_sales_vnd'] == credits['non_sales_vnd'] + 60_000
    assert tagged['total_vnd'] == credits['total_vnd']
    tx = next(row for row in tagged['items'] if row['statement_id'] == 'BB-900')
    assert tx['confirmed_by'] and tx['source'] == 'owner_funding' and tx['editable']
    assert call(stack.url, PATH, dict(body, source='unidentified_credit', expected_version=1), OWNER)[0] == 200
    assert dashboard(stack)['bank_credits']['unidentified_vnd'] == credits['unidentified_vnd']
    assert call(stack.url, PATH, dict(body, expected_version=2), OWNER)[0] == 200
    preview, update = stage(stack, item(SAMPLE.replace('60.000', '61.000')), correction=True)
    status, result = call(stack.url, API + 'apply', update)
    assert result.get('applied'), (status, result, preview.get('errors'))
    changed = dashboard(stack)['bank_credits']
    assert changed['unidentified_vnd'] == credits['unidentified_vnd'] + 1_000
    assert call(stack.url, PATH, dict(body, expected_version=3), OWNER)[0] == 409


def test_tag_survives_unrelated_release_and_fresh_database_connection(stack, tmp_path):
    _, command = stage(stack, item())
    assert call(stack.url, API + 'apply', command)[1]['applied']
    tx = next(row for row in dashboard(stack)['bank_credits']['items'] if row['statement_id'] == 'BB-900')
    body = dict(release_id=tx['release_id'], expected_version=0, source='owner_funding')
    assert call(stack.url, PATH, body, OWNER)[0] == 200
    other = SAMPLE.replace('BB-900', 'CONTACT-123456789012').replace('02/12', '01/12').replace('INCOMING-A', 'INCOMING-B')
    _, command = stage(stack, item(other))
    assert call(stack.url, API + 'apply', command)[1]['applied']
    assert call(stack.url, PATH, dict(body, expected_version=1), OWNER)[0] == 409
    with services(tmp_path / 'receipts.sqlite', MID, DEFAULT_DATASET, initialize=False) as (fresh, _):
        ctx, release = fresh.binding(MID)
        assert release.release_id != tx['release_id']
        def report(start):
            return credit_report(fresh.workflow.store, [({'id': MID}, ctx, release)], start, ctx.as_of_date)['items']
        today = report(ctx.as_of_date)
        tagged = next(row for row in today if row['statement_id'] == 'BB-900')
        assert tagged['source'] == 'owner_funding' and tagged['version'] == 1
        assert tagged['release_id'] == release.release_id
        both = report(ctx.as_of_date.replace(day=1))
        masked = next(row for row in both if row['statement_id'].startswith('ref-') and row['amount_vnd'] == 60000)
        assert masked not in today and masked['source'] == 'unidentified_credit'
        assert '123456789012' not in str(both) and 'INCOMING-B' not in str(both)


def test_statement_bridges_to_received_sales():
    """Credits plus batch offsets minus sales debits equals the owner's received figure."""
    from datetime import datetime, timedelta, timezone
    from types import SimpleNamespace
    from backend.api.pipeline import run_pipeline
    from backend.financial_intelligence.owner_metrics import dashboard_amounts

    as_of = datetime(2026, 12, 2, 23, 59, 59, tzinfo=timezone(timedelta(hours=7)))
    cut, start = as_of.date(), as_of.date() - timedelta(days=27)
    bindings = [({'id': r.merchant_id}, r.context, r.release) for r in
                run_pipeline(DEFAULT_DATASET, as_of, {'MCH-011', 'MCH-038'}).results]
    report = credit_report(SimpleNamespace(list=lambda *_: []), bindings, start, cut)
    received = dashboard_amounts(bindings, start, cut)['totals']['received_vnd']
    assert report['batch_offset_vnd'] == 1_000_000  # ad fee netted out of one Shopee payout
    assert report['sales_debits_vnd'] == 281_000  # chargeback and a negative payout, not bank fees
    assert report['sales_credits_vnd'] + report['batch_offset_vnd'] - report['sales_debits_vnd'] == received
