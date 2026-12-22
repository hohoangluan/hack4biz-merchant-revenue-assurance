"""One published review per shop. It is recomputed from evidence and never from a saved text."""
from dataclasses import replace
from types import SimpleNamespace

import pytest

from backend.agents.fake import ScriptedLLM
from backend.api.routes.channel_review import routes
from backend.channel_review import api as review
from backend.channel_review.api import recommend
from backend.channel_review.artifacts import RUN_KEY, RUN_KIND, recommendation_version
from backend.channel_review.owner import apply_owner_context, owner_context
from backend.channel_review.rules import RULE_VERSION
from backend.channel_review.vpbank import focused_comparison
from backend.common.paths import DEFAULT_DATASET
from backend.governance.identity import Principal
from backend.orchestrator.service import Orchestrator
from backend.orchestrator.strategy import strategy_version
from backend.presentation.owner import recommendations
from backend.shared_state import zones
from backend.shared_state.errors import VersionConflict
from backend.shared_state.zones import InMemoryZoneStore
from test_channel_baseline import demo_releases


@pytest.fixture
def shop(demo_releases):
    ctx, release = next(pair for pair in demo_releases if pair[0].merchant_id == 'MCH-018')
    store = InMemoryZoneStore()
    ready(store, release)
    return store, ctx, release


def ready(store, release):
    """Bind the store to one active release, as publication does."""
    def require(_, release_id):
        if release_id != release.release_id:
            raise VersionConflict('release changed')
    store.require_active_release = require


def by_channel(rows):
    return {row['channel']: row for row in rows}


def test_every_channel_gets_a_sourced_decision_and_a_vpbank_answer(demo_releases):
    for ctx, release in demo_releases:
        rows = recommend(InMemoryZoneStore(), ctx, release)
        assert {row['channel'] for row in rows} == {order.channel_code for order in release.orders}
        for row in rows:
            assert row['source'] == 'rules' and row['rule_version'] == RULE_VERSION and row['status'] == 'advisory'
            # Without owner scenarios no change has a price, so every channel stays with a condition.
            assert row['channel_decision'] == 'keep' and row['decision'] in ('keep', 'process_change')
            assert all(row['keep_review'][k] for k in ('weak_point', 'action', 'condition', 'review_basis'))
            assert row['rationale'] and 'VPBank' in row['vpbank_note']
            assert not any(item['eligible'] for item in row['alternatives'] if item['decision'] != 'keep')
            for alt in row['vpbank_comparisons']:
                assert alt['vpbank_fee_bps']['value'] is alt['vpbank_settlement_days']['value'] is None
                assert alt['top_choice'] is None and alt['sources'][0]['observed_on'] == '2026-12-07'
        web = by_channel(rows)['WEB']
        gateway = [c['break_even'] for c in web['vpbank_comparisons'] if c['product'] == 'EcomPay' and 'break_even' in c]
        assert {(t['count'], t['fee_vnd'], t['base_vnd']) for t in gateway} == {{
            'MCH-018': (16, 65485, 3969000), 'MCH-011': (13, 167899, 10181000)}[ctx.merchant_id]}


def test_keep_puts_customer_money_before_the_book_plan(demo_releases):
    ctx, release = next(pair for pair in demo_releases if pair[0].merchant_id == 'MCH-011')
    web = by_channel(recommend(InMemoryZoneStore(), ctx, release))['WEB']
    assert web['decision'] == 'process_change' and web['plan']['code'] == 'STALE_FEE_SCHEDULE'
    assert (web['keep_review']['method'], web['keep_review']['partner']) == ('QR_GATEWAY', 'VNPAY')
    assert web['keep_review']['weak_point'].startswith('Cửa hàng nhận thừa 922.807 đ')
    # The overdue COD on ORD-00985 is the channel's largest missing amount and must not be hidden.
    assert 'COD qua J&T còn thiếu 1.723.585 đ' in web['keep_review']['weak_point']
    assert 'vận đơn cho J&T' in web['keep_review']['action']
    assert web['keep_review']['customer_money'] and 'của khách' in web['keep_review']['weak_point']
    assert web['keep_review']['review_on'] > release.as_of[:10]


def test_cash_and_each_incumbent_stay_separate(demo_releases):
    for ctx, release in demo_releases:
        store = InMemoryZoneStore()
        rows = recommend(store, ctx, release)
        for row, item in zip(rows, recommendations(store, release, rows)['items'], strict=True):
            expected = {(s['method'], s['partner']) for s in row['segments']
                        if s['method'] not in {'unknown', 'CASH'} and s['partner'] != 'VPBANK'}
            assert {(c['method'], c['partner']) for c in item['vpbank_comparisons']} == expected
            if item['vpbank']:
                assert all(item['vpbank'][k] == item['focus_segment'][k] for k in ('method', 'partner'))
            momo = next((c for c in item['vpbank_comparisons'] if c['partner'] == 'MOMO'), None)
            if ctx.merchant_id == 'MCH-018' and item['channel'] == 'POS':
                assert momo['order_count'] == 6 and momo['status'] == 'no_direct_equivalent'
                assert not focused_comparison([momo], 'WEB', momo)
                assert not focused_comparison([momo], 'POS', dict(method='EWALLET', partner='ZALOPAY'))


def test_trial_counts_one_cause_once_per_batch_and_respects_the_owner(shop):
    store, ctx, release = shop
    rows = recommend(store, ctx, release)
    web = by_channel(rows)['WEB']
    trial = web['process_trial']
    assert (trial['affected'], trial['total'], trial['other_orders'], trial['events']) == (2, 8, 6, 2)
    assert trial['order_refs'] == ['ORD-00394', 'ORD-01107']
    assert trial['amount_vnd'] == 70000 and trial['code'] == web['plan']['code'] == 'SHIPPING_OMITTED'
    assert web['focus_segment'] == dict(method='CARD', partner='ONEPAY') and trial['recommended']
    assert web['vpbank_alternative']['product'] == 'EcomPay'
    view = recommendations(store, release, rows)
    assert 'order_refs' not in str(view) and 'accountant' not in by_channel(view['items'])['WEB']['verified_plan']
    apply_owner_context(store, ctx.merchant_id, {'WEB': {'allow_process_changes': False}})
    held = by_channel(recommend(store, ctx, release))['WEB']
    assert held['decision'] == 'keep' and held['process_trial'] is held['plan'] is None and not held['related_issues']

    # One payout covering two orders gives only one observed incident.
    lines = ctx.snapshot.records('settlement_lines')
    merged = tuple(replace(row, fields={**row.fields, 'settlement_id': 'STL-00295'})
                   if row.get('settlement_id') == 'STL-00877' else row for row in lines)
    snapshot = replace(ctx.snapshot, collections={**ctx.snapshot.collections, 'settlement_lines': merged})
    single = by_channel(recommend(InMemoryZoneStore(), replace(ctx, snapshot=snapshot), release))['WEB']
    assert single['decision'] == 'keep' and not single['process_trial']


def test_priced_change_keeps_the_recurring_cause_as_its_own_card(shop):
    store, ctx, release = shop
    apply_owner_context(store, ctx.merchant_id, {'WEB': dict(allow_provider_change=True, economics=dict(
        release_id=release.release_id, switching_cost_vnd=26, equivalent_service=True))})
    rows = recommend(store, ctx, release)
    web = by_channel(recommendations(store, release, rows)['items'])['WEB']
    assert web['decision'] == web['channel_decision'] == 'change_provider' and web['keep_review'] is None
    assert '500 đ' in web['verified_plan']['impact'] and web['verified_plan']['code'] is None
    card, = web['issue_plans']
    assert card['verified_plan']['code'] == 'SHIPPING_OMITTED' and card['source'] == 'rules'


def test_rejecting_every_option_says_so_and_offers_no_plan(shop):
    store, ctx, release = shop
    apply_owner_context(store, ctx.merchant_id, {'POS': {'rejected_decisions': ['keep']}})
    rows = recommend(store, ctx, release)
    pos = by_channel(recommendations(store, release, rows)['items'])['POS']
    assert by_channel(rows)['POS']['status'] == 'blocked' and pos['decision'] is pos['verified_plan'] is None
    assert 'nới một giới hạn' in pos['rationale'] and pos['options'] == [] and pos['plan_task'] is None


def test_review_is_published_once_and_moves_only_when_its_content_changes(shop):
    store, ctx, release = shop
    mid = ctx.merchant_id
    first = recommend(store, ctx, release)
    assert recommend(store, ctx, release) == first == store.get('Z7a', RUN_KIND, mid, RUN_KEY)['rows']
    assert recommendation_version(store, mid) == 1
    # A preference that orders work but changes no advice leaves the same review in place.
    apply_owner_context(store, mid, {'WEB': {'goal': 'continuity'}})
    assert recommend(store, ctx, release) == first and recommendation_version(store, mid) == 1
    apply_owner_context(store, mid, {'WEB': {'allow_provider_change': False}})
    assert recommend(store, ctx, release) != first and recommendation_version(store, mid) == 2
    # Channels without a new answer read exactly as before.
    assert by_channel(recommend(store, ctx, release))['POS'] == by_channel(first)['POS']


def test_a_rule_change_refreshes_the_saved_review(shop, monkeypatch):
    store, ctx, release = shop
    recommend(store, ctx, release)
    monkeypatch.setattr(review, 'RULE_VERSION', 'channel-review.next')
    assert {row['rule_version'] for row in recommend(store, ctx, release)} == {'channel-review.next'}
    assert recommendation_version(store, ctx.merchant_id) == 2


def test_disputed_case_retires_the_cause_until_it_is_settled(shop):
    store, ctx, release = shop
    mid = ctx.merchant_id
    assert by_channel(recommend(store, ctx, release))['WEB']['decision'] == 'process_change'
    before = recommendation_version(store, mid)
    store.put('Z4b', 'HumanDisposition', mid, 'ORD-00394',
              dict(disposition='rejected', evidence_status='disputed'), 'investigation')
    web = by_channel(recommend(store, ctx, release))['WEB']
    assert web['decision'] == 'keep' and web['valid_actions'] == ['keep'] and web['process_trial'] is None
    assert not any(segment.get('signal') for segment in web['segments'])
    assert recommendation_version(store, mid) == before + 1
    store.put('Z4b', 'HumanDisposition', mid, 'ORD-00394',
              dict(disposition='confirmed', evidence_status='confirmed'), 'investigation')
    assert by_channel(recommend(store, ctx, release))['WEB']['decision'] == 'process_change'


def test_books_dispute_uses_the_shared_books_case(demo_releases):
    ctx, release = next(pair for pair in demo_releases if pair[0].merchant_id == 'MCH-011')
    store = InMemoryZoneStore()
    store.put('Z4b', 'HumanDisposition', ctx.merchant_id, 'BOOKS-STALE_FEE_SCHEDULE',
              dict(disposition='corrected'), 'investigation')
    assert by_channel(recommend(store, ctx, release))['WEB']['process_trial'] is None


def test_saved_ai_reviews_are_ignored_and_the_version_never_goes_back(shop, monkeypatch):
    store, ctx, release = shop
    mid, writer = ctx.merchant_id, 'prevention'
    constraints = {'WEB': {'allow_drop': False}}
    with monkeypatch.context() as old:
        old.setattr(zones, 'ZONE_OWNERS', {**zones.ZONE_OWNERS, 'Z7a': writer})
        store.put('Z7a', 'OptimizationContext', mid, 'owner', constraints, writer)
        store.put('Z7a', 'StrategyRecommendation', mid, 'WEB', dict(source='ai', rationale='Bản AI cũ.'), writer)
        for kind, key in (('OptimizationRun', 'a'), ('OptimizationRun', 'b'), ('PreventionRun', 'c')):
            store.put('Z7a', kind, mid, 'current', dict(input_key=key, release_id=release.release_id,
                      recommendation_refs=[dict(zone='Z7a', kind='missing', key='WEB', version=9)]), writer)
    before = strategy_version(store, mid)
    assert before == 3 and owner_context(store, mid) == constraints
    rows = recommend(store, ctx, release)
    assert strategy_version(store, mid) == before + 1 and 'Bản AI cũ' not in str(rows)
    apply_owner_context(store, mid, {'WEB': {'goal': 'continuity'}})
    assert owner_context(store, mid)['WEB'] == {'allow_drop': False, 'goal': 'continuity'}
    assert store.get('Z7a', 'OptimizationContext', mid, 'owner') == constraints
    assert not owner_context(store, 'other') and recommendation_version(store, 'other') == 0


def test_only_the_current_checked_release_of_the_same_shop_is_reviewed(demo_releases, shop):
    store, ctx, release = shop
    other = next(r for c, r in demo_releases if c.merchant_id != ctx.merchant_id)
    with pytest.raises(PermissionError):
        recommend(store, ctx, other)
    with pytest.raises(ValueError):
        recommend(store, ctx, replace(release, as_of='2026-12-01T00:00:00+07:00'))
    with pytest.raises(ValueError):
        recommend(store, ctx, replace(release, integrity={'status': 'failed'}))
    ready(store, replace(release, release_id='newer'))
    with pytest.raises(VersionConflict):
        recommend(store, ctx, release)
    assert recommendation_version(store, ctx.merchant_id) == 0


def test_no_step_of_the_review_reaches_a_model(shop, monkeypatch):
    _, ctx, release = shop
    monkeypatch.setenv('FINORA_AI_MODE', 'live')

    def refuse(*_, **__):
        raise AssertionError('a model was called')

    monkeypatch.setattr('backend.agents.gemini_decision.score_checks', refuse)
    monkeypatch.setattr('backend.agents.llm.provider_request', refuse)
    llm = ScriptedLLM({})
    workflow = Orchestrator(InMemoryZoneStore()._db, None, llm)
    monkeypatch.setattr(workflow.store, 'require_active_release', lambda *_: None)
    owner = Principal('owner', 'Owner', {ctx.merchant_id: 'owner'})
    rows = workflow.recommend(ctx, release)
    version = strategy_version(workflow.store, ctx.merchant_id)
    updated = workflow.change_context(ctx, release, owner, version, {'WEB': {'allow_process_changes': False}})
    # The new answer is already applied when the command returns. There is nothing to wait for or retry.
    assert set(updated) == {'status', 'version'} and updated['version'] > version
    assert by_channel(workflow.recommend(ctx, release))['WEB']['decision'] == 'keep'
    assert by_channel(rows)['WEB']['decision'] == 'process_change'
    with pytest.raises(VersionConflict):
        workflow.select_strategy(ctx, release, owner, version, 'WEB', 'keep')
    with pytest.raises(VersionConflict):
        workflow.select_strategy(ctx, release, owner, updated['version'], 'WEB', 'process_change')
    chosen = workflow.select_strategy(ctx, release, owner, updated['version'], 'WEB', 'keep')
    assert chosen['selected'] == 'keep' and llm.calls == [] and not workflow.degraded.get(ctx.merchant_id)


def test_missing_vpbank_document_is_said_plainly(shop, tmp_path):
    store, ctx, release = shop
    rows = recommend(store, ctx, release, dataset=tmp_path)
    assert 'Chưa có tài liệu' in by_channel(rows)['WEB']['vpbank_note']
    assert not any(alt['sources'] for row in rows for alt in row['vpbank_comparisons'])


def test_routes_enforce_principal_scope_and_split_the_two_roles(shop):
    store, ctx, release = shop
    workflow = SimpleNamespace(recommend=lambda c, r: recommend(store, c, r))

    def no_account(_):
        raise PermissionError('unknown account')

    api = SimpleNamespace(db=store._db, principal=no_account, binding=lambda _: (ctx, release), workflow=workflow)
    endpoints = {pattern.rsplit('/', 1)[-1]: handler for _, pattern, handler in routes(api)}
    assert set(endpoints) == {'channels$', 'recommendations$', 'assign$', 'suggest$'}
    owner = Principal('owner', 'Test Owner', {ctx.merchant_id: 'owner'})
    outsider = Principal('other', 'Other Owner', {'another-merchant': 'owner'})
    manager = Principal('manager', 'Test Manager', {ctx.merchant_id: 'manager'})
    args = (ctx.merchant_id,), {}, {}
    for name in ('channels$', 'recommendations$'):
        with pytest.raises(PermissionError):
            endpoints[name](*args, outsider)
        with pytest.raises(PermissionError):
            endpoints[name](*args, None)
    with pytest.raises(PermissionError):
        endpoints['assign$'](*args, manager)
    assert endpoints['channels$'](*args, owner)['segments']
    full = by_channel(endpoints['recommendations$'](*args, owner)['recommendations'])['WEB']
    assert full['verified_plan']['accountant'] and full['vpbank_alternative']['fee_reference']['scope'] == 'web_card'
    assert full['source'] == 'rules' and full['issue_plans'][0]['verified_plan'] == full['verified_plan']
    view = endpoints['recommendations$']((ctx.merchant_id,), {'view': ['owner']}, {}, owner)
    web = by_channel(view['items'])['WEB']
    assert 'accountant' not in web['verified_plan'] and web['keep_review'] == full['keep_review']
    assert view['version'] == strategy_version(store, ctx.merchant_id) and 'preparing' not in view


@pytest.mark.skipif(not DEFAULT_DATASET.is_dir(), reason='BTC dataset is not present')
def test_all_four_demo_shops_get_complete_grounded_text():
    from datetime import datetime
    from backend.api.pipeline import run_pipeline
    from backend.channel_review.rules import candidates
    from backend.cli import DEFAULT_AS_OF
    from backend.governance.validation import grounded_facts
    from scripts.evaluate import channel_ok

    shops = {'MCH-003', 'MCH-005', 'MCH-011', 'MCH-018'}
    results = run_pipeline(DEFAULT_DATASET, datetime.fromisoformat(DEFAULT_AS_OF), shops).results
    assert {entry.merchant_id for entry in results} == shops
    for entry in results:
        for row in recommend(InMemoryZoneStore(), entry.context, entry.release):
            reference = dict(valid_actions=candidates(row['segments'], {}, entry.release.release_id),
                             facts=grounded_facts(row['segments'], row['alternatives'], row['channel_summary']))
            assert channel_ok(row, reference), (entry.merchant_id, row['channel'])
