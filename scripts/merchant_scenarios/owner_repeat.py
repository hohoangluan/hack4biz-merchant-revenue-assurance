"""Compare two fresh C07 rule/live runs. Report only decisions, guard states and reviewed facts."""
from collections import Counter
from datetime import datetime
import os
from time import monotonic
from unittest.mock import patch

from backend.agents.llm import OpenAICompatibleLLM, observe_calls
from backend.api.pipeline import REPO, run_pipeline
from backend.cli import DEFAULT_AS_OF
from backend.presentation.owner import recommendations
from backend.prevention.api import recommend
from backend.shared_state.zones import InMemoryZoneStore


def run():
    package = REPO / 'datasets/merchant-scenarios/package'
    entry, = run_pipeline(package, datetime.fromisoformat(DEFAULT_AS_OF), {'MCH-901'}).results
    baseline = None
    for repeat in (1, 2):
        for mode in ('off', 'live'):
            calls = Counter()
            store = InMemoryZoneStore()
            started = monotonic()
            with patch.dict(os.environ, FINORA_AI_MODE=mode, FINORA_DECISION2_MODE='enforce',
                            GEMINI_DECISION_MODEL='gemini-decision-2'), observe_calls(lambda event: calls.update([event])):
                llm = OpenAICompatibleLLM.from_env() if mode == 'live' else None
                rows = recommend(store, entry.context, entry.release, llm, dataset=package)
                items = recommendations(store, entry.release)['items']
            elapsed = round(monotonic() - started, 2)
            facts = {item['channel']: item['review_priorities'] for item in items}
            if baseline is None:
                baseline = facts
            assert baseline == facts and any(facts.values())
            print(repeat, mode, llm.model if llm else '-', elapsed, dict(calls),
                  {channel: [(task['method'], task['amount_vnd']) for task in tasks] for channel, tasks in facts.items()})
            for row in rows:
                trace = row['trace']
                print(row['channel'], row['decision'], row['source'], trace.get('stop_reason'),
                      trace.get('decision_review', {}).get('verdict'),
                      {k: v['source'] for k, v in trace['narrative'].items() if isinstance(v, dict) and 'source' in v},
                      flush=True)


if __name__ == '__main__':
    run()
