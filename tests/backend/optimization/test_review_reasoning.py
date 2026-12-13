from backend.agents.fake import ScriptedLLM
from backend.agents.prompts import load_prompt
from backend.optimization.agent import choose
from backend.optimization.recommend import Candidate
from backend.optimization.vpbank import comparison
from backend.shared_state.zones import InMemoryZoneStore


def test_identifiable_rail_keeps_vpbank_candidate_with_unknown_incumbent():
    metrics = {'effective_fee_bps': {'value': None}, 'settlement_business_days': {'value': None}}
    segment = dict(channel='WEB', method='CARD', partner='unknown', metrics=metrics)
    result = comparison(segment, 'change_provider', None)
    assert result['product'] == 'EcomPay' and result['top_choice'] is None
    assert result['comparator']['provider'] is None and result['status'] == 'incomplete'


def test_optimization_uses_checked_tradeoffs_and_prioritizes_owner_unknowns():
    prompt = load_prompt('optimization', 2)
    options = [Candidate('keep', 'Keep acceptance.', 'Matching gaps may continue.', 'Monitor.'),
               Candidate('process_change', 'Improve matching.', 'Staff time is needed.', 'Verify export.')]
    baseline = {'exception_rate': {'numerator': 3}, 'effective_fee_bps': {'value': 80}}
    evidence = dict(confirmed={'goal': 'reconciliation'}, alerts=[{'type': 'recurring'}], comparisons=[{'product': 'EcomPay'}])
    llm = ScriptedLLM({'optimization': [dict(decision='process_change', lead_with='benefit',
        tradeoffs=['reconciliation'], compare_decisions=['keep'], unknowns=['vpbank_fit', 'reconciliation'])]})
    store = InMemoryZoneStore()
    selected, rationale, result = choose(store, 'shop', prompt, options, [baseline], 'reconciliation',
                                         'input', 'policy', llm, 'live', **evidence)
    assert selected.decision == 'process_change' and result.source == 'ai'
    assert 'Matching gaps may continue' in rationale and 'stable transaction references' in rationale
    assert result.payload['owner_checks'][0].startswith('Confirm VPBank merchant eligibility')
    default, _, fallback = choose(store, 'shop', prompt, options, [baseline], 'reconciliation',
                                   'input', 'policy', None, 'off', **evidence)
    assert default.decision == 'keep' and not fallback.payload['owner_checks']
