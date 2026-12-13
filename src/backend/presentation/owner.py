"""Aggregate C02 observations and pending owner decisions without order detail."""
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta

from backend.contracts import ResolutionProposal
from backend.financial_intelligence.owner_metrics import channel_summary, dashboard_amounts, recovery_amounts
from backend.governance.approval import list_approvals
from backend.knowledge.api import list_alerts
from backend.optimization.api import get_recommendations
from backend.optimization.owner import owner_context, recommendation_options
from backend.orchestrator.strategy import strategy_version
from backend.resolution import api as resolution

from .accountant import alert_view, case_row

LABELS = {'POS': 'Tại quầy', 'WEB': 'Website', 'SHOPEE': 'Shopee', 'TIKTOK': 'TikTok Shop'}


def _label_channels(rows):
    return [dict(row, label=LABELS.get(row['channel'], row['channel'])) for row in rows]


def channels(release):
    model = channel_summary(release)
    return dict(model, channels=_label_channels(model['channels']))

def pending(store, ctx, release, principal):
    mid = release.merchant_id
    for row in resolution.queue(store, mid):
        if row['status'] != 'awaiting_approval' or row['release_id'] != release.release_id:
            continue
        key = row['case_ref']['case_key']
        data = store.get('Z5', 'proposal', mid, key, row['proposal_version'])
        if not data or data['approval_requirement']['approvers_required'] != 2:
            continue
        records = list_approvals(store, mid, principal, key, data['version'])
        if len(records) == 1 and records[0].decision == 'approve' and records[0].actor != principal.account_id:
            yield row, ResolutionProposal.from_dict(data), records[0]

def bound_stores(api, directory):
    return [(entry, *api.binding(entry['id'])) for entry in directory]


def inbox(api, directory, principal):
    store = api.workflow.store
    items = []
    def store_items(binding):
        entry, ctx, release = binding
        result = []
        for row, proposal, first in pending(store, ctx, release, principal):
            case = case_row(ctx, release, row)
            result.append(dict(merchant_id=entry['id'], store_name=entry['name'], case_key=proposal.case_key,
                              proposal_id=proposal.proposal_id, proposal_version=proposal.version,
                              title=case['title'], amount_vnd=proposal.recoverable_vnd, amount_basis=proposal.amount_basis,
                              reason=proposal.approval_requirement['reason'], rationale=proposal.rationale,
                              next_action=proposal.action_kind, source=proposal.source,
                              first=dict(actor=first.actor, name=api.principal(first.actor).name, at=first.at),
                              evidence=[dict(ref=proposal.case_key, label='Yêu cầu chứng từ', detail=check)
                                        for check in proposal.evidence_checklist]))
        return result
    bindings = bound_stores(api, directory)
    with ThreadPoolExecutor(max_workers=5) as pool:
        for result in pool.map(store_items, bindings):
            items.extend(result)
    return {'items': items}


def dashboard(api, directory, selected, period, principal):
    cut = api.as_of.date()
    start = cut - timedelta(days=int(period[:-1]) - 1)
    bindings = bound_stores(api, selected)
    model = dashboard_amounts(bindings, start, cut)
    issues, outcomes = [], []
    approvals_count = 0
    store = api.workflow.store
    for entry, ctx, release in bindings:
        mid = entry['id']
        approvals_count += sum(1 for _ in pending(store, ctx, release, principal))
        for alert in list_alerts(store, mid, ctx.as_of):
            if alert.escalated_to_owner_by:
                issues.append(dict(merchant_id=mid, title=alert_view(alert)['title'],
                                   assignee=api.principal(alert.escalated_to_owner_by).name, amount_vnd=None))
        outcomes.extend(store.outbox(mid, 'CaseOutcomeRecorded'))
    return dict(model, period=period, as_of=cut.isoformat(), start=start.isoformat(), end=cut.isoformat(),
                directory=directory, issues=issues, approvals_count=approvals_count,
                recovered=recovery_amounts(outcomes, start, cut), channels=_label_channels(model['channels']))

FIELDS = {'allow_process_changes': 'Có thể thử thay đổi quy trình đối soát?',
          'allow_provider_change': 'Có thể cân nhắc đổi nhà cung cấp?',
          'allow_new_channel': 'Có thể thử thêm phương thức thu tiền?',
          'allow_drop': 'Có thể bỏ phương thức thu hiện tại?',
          'replacement_confirmed': 'Đã có phương thức thay thế phù hợp?'}


def recommendations(store, release):
    mid = release.merchant_id
    selections = {row['key']: row['payload'] for row in store.list('Z7c', 'selection', mid)}
    context = owner_context(store, mid)
    options_by_channel = recommendation_options(store, release)
    items = []
    for row in get_recommendations(store, mid):
        channel = row['channel']
        settings = context.get(channel, {})
        alt = row.get('vpbank_alternative')
        if alt and alt['product']:
            alt = dict(product=alt['product'], comparison=alt['comparison'],
                       when_better=' '.join(alt['when_better']),
                       sources=[f"{src['path']} ({src['observed_on']})" for src in alt['sources']])
        else:
            alt = None
        options = options_by_channel[channel]
        selection = selections.get(channel, {})
        questions = [dict(field=field, label=label, answer=settings.get(field),
                          choices=[dict(value=True, label='Có'), dict(value=False, label='Không')])
                     for field, label in FIELDS.items()]
        items.append(dict(channel=channel, decision=row['decision'], source=row['source'], rationale=row['rationale'],
                          benefit=row.get('benefit'), drawback=row.get('drawback'),
                          narrative=row.get('trace', {}).get('narrative', {}), tradeoffs_vi=row.get('tradeoffs_vi', []),
                          questions_for_owner_vi=row.get('unknowns_for_owner', []), vpbank_note_vi=row.get('vpbank_note_vi'),
                          condition=' '.join(row['conditions']), vpbank=alt, questions=questions, options=options,
                          selected=selection.get('decision') if selection.get('decision') in options else None))
    version = strategy_version(store, mid)
    return dict(version=version, items=items)
