"""Settling one case never sells a payment service. Channel reviews own that comparison."""
import json

from backend.agents.fake import ScriptedLLM
from backend.recovery import api
from backend.shared_state.zones import InMemoryZoneStore

KEY = 'ORD-00394'


def test_promotional_text_never_reaches_the_partner_even_on_replay(demo, monkeypatch):
    promo = 'V P Bank và EcomPay bảo đảm miễn phí.'
    ctx, release = demo['MCH-018']
    store = InMemoryZoneStore()
    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    api.propose(store, ctx, release, KEY, None, ctx.as_of)
    before = store.get('Z5', 'proposal', ctx.merchant_id, KEY)
    llm = ScriptedLLM({'recovery': [dict(
        option_id=before['selected_option_id'], action_code=before['action_code'], amount_basis=before['amount_basis'],
        recoverable_vnd=before['recoverable_vnd'], knowledge_cited=[], rationale_vi=promo,
        advisory_sections=[dict(title='Đề xuất', body=promo, refs=[])], checklist_additions_vi=[promo],
        draft_message_vi=f'{KEY}, PAY-000390, 35.000 đ. {promo}')]})
    monkeypatch.setenv('FINORA_AI_MODE', 'cached')
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'off')
    for stop in ('completed', 'cache_hit'):
        api.propose(store, ctx, release, KEY, llm, ctx.as_of)
        row = store.get('Z5', 'proposal', ctx.merchant_id, KEY)
        assert row['source'] == 'ai' and row['trace']['stop_reason'] == stop and len(llm.calls) == 1
        assert row['draft_package'] == before['draft_package'] and row['advisory_sections'] == []
        assert 'EcomPay' not in json.dumps(row, ensure_ascii=False)
