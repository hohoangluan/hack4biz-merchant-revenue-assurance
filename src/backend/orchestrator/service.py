"""Coordinate release consumers and replayable merchant-local events."""
from pathlib import Path

from backend.agents.llm import ai_mode
from backend.governance import consent
from backend.governance.authz import require
from backend.investigation.api import get_report, run_investigation
from backend.investigation.human import DISPOSITION_KIND
from backend.knowledge import api as knowledge
from backend.optimization.api import recommend
from backend.optimization.owner import apply_owner_context, recommendation_options, validate_owner_context
from backend.recovery.api import propose
from backend.resolution import api as resolution
from backend.shared_state.errors import VersionConflict
from backend.shared_state.locking import merchant_lock
from backend.shared_state.zones import ZoneStore


from .events import EVENTS
from .strategy import strategy_version

def demo_cases():
    path = Path(__file__).resolve().parents[1] / 'api' / 'demo-cases.txt'
    return {merchant: tuple(keys.split(',')) for merchant, keys in
            (line.split(':', 1) for line in path.read_text(encoding='utf-8').splitlines() if line)}


class Orchestrator:
    def __init__(self, db, dataset, llm=None, *, demo=False):
        self.store = ZoneStore(db)
        self.dataset = dataset
        self.llm = llm
        self.cases = demo_cases() if demo else {}
        self.degraded = {}

    def publish(self, entry):
        ctx, release = entry.context, entry.release
        mid = release.merchant_id
        store = self.store
        self.degraded[mid] = set()
        try:
            result = knowledge.build_knowledge(store, ctx, release, ctx.as_of, dataset=self.dataset)
        except Exception:
            result = {'status': 'degraded'}
        if result.get('status') == 'degraded':
            self.degraded[mid].add('knowledge')
        resolution.evaluate_outcomes(store, release, ctx=ctx)
        cases = resolution.sync_cases(store, release)
        configured = self.cases.get(mid, ())
        priorities = [row['case_ref']['case_key'] for row in resolution.queue(store, mid)][:1]
        active = {row['case_ref']['case_key']: row for row in cases}
        keys = [key for key in dict.fromkeys((*configured, *priorities)) if key in active]
        for key in keys:
            report = get_report(store, mid, key)
            if report and report.release_id == release.release_id and key not in configured:
                continue
            self.investigate(ctx, release, key, mode=None if key in configured else 'off')
        self.drain(ctx, release)
        for key in keys:
            if active[key]['status'] in ('open', 'reopened'):
                self.propose(ctx, release, key)
        rows = recommend(store, ctx, release, self.llm, dataset=self.dataset)
        if ai_mode() != 'off' and any(row['source'] == 'fallback' for row in rows):
            self.degraded[mid].add('optimization_ai')

    def investigate(self, ctx, release, key, *, mode=None):
        mid = release.merchant_id
        try:
            report = run_investigation(self.store, ctx, release, key, self.llm, ctx.as_of,
                                       mode=mode or ai_mode())
        except (KeyError, ValueError):
            raise
        except Exception:
            self.degraded.setdefault(mid, set()).add('investigation_ai')
            report = run_investigation(self.store, ctx, release, key, None, ctx.as_of, mode='off',
                                       use_knowledge=False)
        if mode not in ('off', 'fallback') and ai_mode() != 'off' and report.source == 'fallback':
            self.degraded.setdefault(mid, set()).add('investigation_ai')
        return report

    def propose(self, ctx, release, key, **kwargs):
        proposal = propose(self.store, ctx, release, key, self.llm, ctx.as_of, dataset=self.dataset, **kwargs)
        self.drain(ctx, release)
        if ai_mode() != 'off' and proposal.source == 'fallback':
            self.degraded.setdefault(release.merchant_id, set()).add('recovery_ai')
        return proposal

    def decide_step_two(self, release, principal, key, proposal_id, version, decision, note):
        record = resolution.decide_step_two(self.store, release, principal, key, proposal_id, version, decision, note)
        return dict(status='approved' if decision == 'approve' else 'rejected', approval=record.to_dict())

    def change_context(self, ctx, release, principal, expected, answers):
        return self._strategy(ctx, release, principal, expected, answers=validate_owner_context(answers))

    def select_strategy(self, ctx, release, principal, expected, channel, decision):
        if not isinstance(channel, str) or not isinstance(decision, str):
            raise ValueError('invalid strategy selection')
        return self._strategy(ctx, release, principal, expected, channel=channel, decision=decision)

    def _strategy(self, ctx, release, principal, expected, *, answers=None, channel=None, decision=None):
        mid, store = release.merchant_id, self.store
        require(principal, mid, 'select_strategy')
        with merchant_lock(mid):
            if expected != strategy_version(store, mid):
                raise VersionConflict('recommendations changed')
            options = recommendation_options(store, release)
            if answers is not None:
                if not answers or set(answers) - options.keys():
                    raise ValueError('unknown channel')
                event, subject = 'GoalsOrConstraintsChanged', release.release_id
                fields = dict(answers=answers, actor=principal.account_id)
                result = dict(status='updated')
            else:
                if decision not in options.get(channel, ()):
                    raise VersionConflict('option no longer eligible')
                event, subject = 'StrategySelected', channel
                fields = dict(decision=decision, actor=principal.account_id,
                              release_id=release.release_id, expected_version=expected)
                result = dict(channel=channel, selected=decision)
            store.emit(event, mid, [subject], fields)
            self.drain(ctx, release)
            revision = store.get_entry('Z10', 'strategy_revision', mid, 'current')
            store.put('Z10', 'strategy_revision', mid, 'current', {'expected_version': expected},
                      'orchestrator', revision['version'] if revision else 0)
            return dict(result, version=strategy_version(store, mid))

    def change_consent(self, ctx, release, principal, purpose, action, expected):
        mid, store = release.merchant_id, self.store
        require(principal, mid, 'consent')
        with merchant_lock(mid):
            current = store.get_entry('Z9', 'consent', mid, purpose)
            if expected != (current['version'] if current else 0):
                raise VersionConflict('consent version changed')
            command = consent.grant_consent if action == 'grant' else consent.revoke_consent
            record = command(store, mid, principal, purpose).to_dict()
            self.drain(ctx, release)
            return dict(version=expected + 1, record=record)

    def drain(self, ctx, release):
        mid, store = release.merchant_id, self.store
        with merchant_lock(mid):
            handled = {row['key'] for row in store.list('Z10', 'event_receipt', mid)}
            for event in store.outbox(mid):
                name, event_id = event['event'], event['event_id']
                route = EVENTS.get(name)
                if not route or route.delivery != 'outbox' or event_id in handled:
                    continue
                try:
                    self._route(ctx, release, event)
                    store.put('Z10', 'event_receipt', mid, event_id, {'event': name}, 'orchestrator', 0)
                except Exception:
                    if route.consumers == ('C14',):
                        self.degraded.setdefault(mid, set()).add('knowledge')
                        continue
                    raise

    def _route(self, ctx, release, event):
        route = EVENTS[event['event']]
        return getattr(self, route.handler)(ctx, release, event)

    def _bind_plan(self, ctx, release, event):
        if event['attributes']['release_id'] == release.release_id:
            resolution.consume_plan_proposed(self.store, release.merchant_id, event)

    def _apply_approval(self, ctx, release, event):
        resolution.consume_approval_recorded(self.store, release.merchant_id, event)

    def _harvest_investigation(self, ctx, release, event):
        for hypothesis in event['attributes']['proposed_hypotheses']:
            knowledge.submit_candidate(self.store, release.merchant_id, hypothesis, 'investigation')

    def _harvest_disposition(self, ctx, release, event):
        fields, mid = event['attributes'], release.merchant_id
        if not fields['save_as_knowledge']:
            return
        key = event['subject_refs'][0]
        disposition = self.store.get('Z4b', DISPOSITION_KIND, mid, key, fields['version'])
        report = get_report(self.store, mid, key)
        if disposition and disposition['disposition'] != 'rejected':
            code = disposition['corrected_code'] or (report.cause_codes[0] if report and report.cause_codes else None)
            knowledge.submit_candidate(self.store, mid, dict(subject={'code': code} if code else {'topic': 'case_review'},
                statement=disposition['note'] or 'Case reviewed by accountant.', source_refs=[]), fields['actor'])

    def _harvest_outcome(self, ctx, release, event):
        knowledge.record_case_outcome(self.store, release.merchant_id, event['subject_refs'][0], event['attributes'])

    def _apply_context(self, ctx, release, event):
        store, mid, fields = self.store, release.merchant_id, event['attributes']
        state = store.get_entry('Z8', 'owner_context', mid, 'current')
        if not state or state['payload']['event_id'] != event['event_id']:
            store.put('Z8', 'owner_context', mid, 'current', {**fields, 'event_id': event['event_id']},
                      'orchestrator', state['version'] if state else 0)
        apply_owner_context(store, mid, fields['answers'])
        recommend(store, ctx, release, self.llm, dataset=self.dataset)

    def _project_selection(self, ctx, release, event):
        store, mid = self.store, release.merchant_id
        key, fields = event['subject_refs'][0], event['attributes']
        current = store.get_entry('Z7c', 'selection', mid, key)
        if not current or current['payload'] != fields:
            store.put('Z7c', 'selection', mid, key, fields, 'orchestrator', current['version'] if current else 0)

    def _project_consent(self, ctx, release, event):
        store, mid = self.store, release.merchant_id
        key, fields = event['subject_refs'][0], event['attributes']
        current = store.get_entry('Z10', 'consent_state', mid, key)
        if not current or current['payload'] != fields:
            store.put('Z10', 'consent_state', mid, key, fields, 'orchestrator', current['version'] if current else 0)
