"""The C12 service comparison can never stand in for current partner terms."""
from dataclasses import replace
import json

import pytest

from backend.agents.fake import ScriptedLLM
from backend.governance import decision_review
from backend.governance.identity import Principal
from backend.governance.validation import UnsafeRevision
from backend.recovery import api, prevention
from backend.shared_state.zones import InMemoryZoneStore


@pytest.fixture
def run(demo, monkeypatch):
    reviews = []

    def review(data, questions):
        reviews.append(data)
        return dict.fromkeys(questions, .01)

    monkeypatch.setenv('FINORA_DECISION2_MODE', 'enforce')
    monkeypatch.setattr('backend.agents.gemini_decision.score_checks', review)

    def simulate(mid='MCH-018', key='ORD-00394', **changes):
        store = InMemoryZoneStore()
        ctx, release = demo[mid]
        monkeypatch.setenv('FINORA_AI_MODE', 'off')
        api.propose(store, ctx, release, key, None, ctx.as_of)
        before = store.get('Z5', 'proposal', mid, key)
        assert 'prevention_reference' not in before
        answer = dict(option_id=before['selected_option_id'], action_code=before['action_code'],
                      amount_basis=before['amount_basis'], recoverable_vnd=before['recoverable_vnd'],
                      knowledge_cited=[])
        llm = ScriptedLLM({'recovery': [{**answer, **changes}]})
        monkeypatch.setenv('FINORA_AI_MODE', 'cached')
        api.propose(store, ctx, release, key, llm, ctx.as_of)
        row = store.get('Z5', 'proposal', mid, key)
        assert len(llm.calls) == 1 and len(reviews) == 1 and not llm.calls[0]['tools']
        for field in ('selected_option_id', 'action_code', 'responsible_party', 'recoverable_vnd', 'amount_basis',
                      'approval_requirement', 'policy_sources', 'review_basis', 'evidence_checklist', 'obligation_ids',
                      'scope_key', 'deadline', 'steps'):
            assert row[field] == before[field]
        assert not decision_review.blocks(row)
        assert not any(term in reviews[0].lower() for term in ('vpbank', 'ecompay', 'merchantqr', 'prevention'))
        return store, row, llm, before

    return simulate


@pytest.mark.parametrize('mid,key,product,check', [
    ('MCH-018', 'ORD-00394', 'EcomPay', 'shipping'),
    ('MCH-018', 'ORD-01213', 'EcomPay', 'settlement'),
    ('MCH-018', 'ORD-01676', 'MerchantQR', 'match_order'),
    ('MCH-011', 'ORD-00373', 'EcomPay', 'duplicate'),
])
def test_case_scoped_read_is_separate_from_current_action_and_decision(run, mid, key, product, check):
    store, row, llm, before = run(mid, key, prevention_check=check)
    system, user = llm.calls[0]['messages']
    assert 'prevention_check' in system['content']
    data = json.loads(user['content'])
    item = data.pop('vpbank_prevention')
    assert item['product'] == product and item['scope'] == 'future_payments_only'
    assert item['as_of'] == '2026-12-07' and item['source'] == 'docs/vpbank-merchant-services-snapshot.md'
    assert item['capability_vi'] and 'description' not in item and product not in json.dumps(data)
    assert {'eligibility', 'fee', 'settlement_sla', 'reconciliation_export'} <= set(item['unknowns'])
    note = row['prevention_reference']
    assert row['trace'][prevention.VERSION] == 'accepted' and item.pop('allowed_checks') == [check]
    assert note == dict(item, check=check, question_vi=note['question_vi'])
    if key == 'ORD-00373':
        assert 'same_payment_flow' in item['unknowns'] and 'Xác minh trước' in note['question_vi']
        assert row['recoverable_vnd'] == 931_000 and row['approval_requirement']['approvers_required'] == 2
    assert row['draft_package'] == before['draft_package']
    current = api.get_proposal(store, mid, key)
    assert product not in json.dumps(current.to_dict()) and current.draft_package == before['draft_package']
    assert decision_review.blocks(dict(row, recoverable_vnd=1))


@pytest.mark.parametrize('mid,key', [
    ('MCH-018', 'ORD-00047'), ('MCH-011', 'ORD-00655'), ('MCH-018', 'BOOKS-FEE_NOT_ACCRUED'),
    ('MCH-011', 'ORD-02335'),
])
def test_no_service_prompt_for_cod_escrow_books_or_in_window(run, mid, key):
    _, row, llm, _ = run(mid, key)
    assert row['source'] == 'ai' and 'prevention_reference' not in row
    assert 'vpbank_prevention' not in str(llm.calls[0]) and prevention.VERSION not in row['trace']


def test_owner_gets_only_the_verified_service_question_for_the_recurring_group(run, demo, monkeypatch):
    from backend.prevention.api import recommend
    from backend.presentation.owner import recommendations

    store, row, _, _ = run(prevention_check='shipping')
    ctx, release = demo['MCH-018']
    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    recommend(store, ctx, release, None)
    items = recommendations(store, release)['items']
    web = next(i for i in items if i['channel'] == 'WEB')
    trial = web['process_trial']
    assert 'order_refs' not in trial and web.get('service_reference') is None
    assert trial['service_check'] == {k: row['prevention_reference'][k]
                                      for k in ('product', 'channel', 'method', 'as_of', 'question_vi')}
    assert all('service_check' not in (i['process_trial'] or {}) for i in items if i is not web)


def test_shipping_rejects_generic_order_matching_without_changing_the_claim(run):
    _, row, _, before = run(prevention_check='match_order')
    assert row['source'] == 'ai' and 'prevention_reference' not in row
    assert row['trace'][prevention.VERSION] == 'omitted' and row['draft_package'] == before['draft_package']


def test_invalid_check_and_promotional_text_never_reach_partner_even_on_replay(run, demo, monkeypatch):
    promo = 'V P Bank và EcomPay bảo đảm miễn phí.'
    store, row, llm, before = run(prevention_check={'code': 'shipping', 'fee': 0},
        rationale_vi=promo, advisory_sections=[dict(title='Đề xuất', body=promo, refs=[])],
        checklist_additions_vi=[promo], draft_message_vi='ORD-00394, PAY-000390, 35.000 đ. ' + promo)
    assert row['source'] == 'ai' and row['trace'][prevention.VERSION] == 'omitted'
    assert row['advisory_sections'] == [] and 'prevention_reference' not in row
    assert row['draft_package'] == before['draft_package'] and 'EcomPay' not in json.dumps(row)
    ctx, release = demo['MCH-018']
    key = 'ORD-00394'
    api.propose(store, ctx, release, key, llm, ctx.as_of)
    reread = store.get('Z5', 'proposal', ctx.merchant_id, key)
    assert len(llm.calls) == 1 and reread['trace']['stop_reason'] == 'cache_hit'
    assert reread['draft_package'] == before['draft_package'] and 'EcomPay' not in json.dumps(reread)
    author = Principal('acct', 'Accountant', {ctx.merchant_id: 'accountant'})
    with pytest.raises(UnsafeRevision):
        api.revise(store, ctx, release, key, reread['version'], promo, promo, principal=author)
    original = prevention.payment_service_reference
    monkeypatch.setattr(prevention, 'payment_service_reference',
                        lambda *a, **kw: dict(original(*a, **kw), as_of='2026-12-08'))
    api.propose(store, ctx, release, key, llm, ctx.as_of)
    changed = store.get('Z5', 'proposal', ctx.merchant_id, key)
    assert len(llm.calls) == 2 and changed['cache_key'] != row['cache_key']
    assert 'prevention_reference' not in changed and changed['source'] == 'fallback'


def test_mixed_payments_and_unconfirmed_links_fail_closed(demo):
    ctx, release = demo['MCH-011']
    key = 'ORD-00373'
    context = api.bind_context(ctx, release, key)
    records = api.source_records(ctx, context)
    binding = api.query_recovery_policy(InMemoryZoneStore(), ctx, release, key)['binding']
    assert prevention.reference(ctx, release, context, binding, records, None)
    bad = replace(release, links=tuple(l for l in release.links if str(l.source) != 'payments:PAY-000368'))
    assert prevention.reference(ctx, bad, context, binding, records, None) is None
    for field, value in [('provider_code', 'VPBANK'), ('order_id', 'ORD-00394'), ('method_code', 'CARD')]:
        changed = dict(records)
        changed['payments:PAY-000368'] = {**records['payments:PAY-000368'], field: value}
        assert prevention.reference(ctx, release, context, binding, changed, None) is None
    assert prevention.reference(ctx, release, context, dict(binding, human_review={'status': 'disputed'}),
                                records, None) is None
