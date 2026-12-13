"""Accountant UI projections of the pinned financial and workflow state."""
from backend.agents.pii import mask_pii
from backend.contracts import ResolutionProposal
from backend.investigation.api import get_report
from backend.investigation.human import get_disposition
from backend.investigation.scope import CaseScope
from backend.investigation.tools import snapshot_pii
from backend.knowledge import api as knowledge
from backend.resolution import api as resolution


def alert_view(alert):
    fields = alert.to_dict()
    metric = fields['metric']
    subject = ' / '.join(str(value) for value in fields['subject'].values() if value)
    if alert.type == 'channel_concentration':
        title = f'Ngoại lệ tập trung ở kênh {subject}'
        summary = (f"{metric['exception_orders']}/{metric['orders']} đơn có ngoại lệ. "
                   f"Cận dưới Wilson {metric['wilson_lower']:.1%}, tỷ lệ toàn cửa hàng {metric['merchant_rate']:.1%}.")
    else:
        title = ('Vấn đề lặp lại' if alert.type == 'recurring' else 'Vấn đề cần ưu tiên') + f' · {subject}'
        summary = f"{len(fields['case_keys'])} hồ sơ liên quan tại ngày chốt."
    names = ('alert_id', 'merchant_id', 'type', 'subject', 'case_keys', 'metric', 'threshold',
             'created_at', 'escalated_to_owner_by')
    return {**{name: fields[name] for name in names}, 'title': title, 'summary': summary}


def case_row(ctx, release, row, findings=None):
    ref = row['case_ref']
    if findings is None:
        findings = {finding.finding_key: finding for finding in release.findings}
    hit = next((findings[key] for key in ref['finding_keys'] if key in findings and
                findings[key].code == ref['primary_code']), None)
    order = next((record for record in ctx.snapshot.records('sales_orders') if record.key in row['order_ids']), None)
    party = next((item.counterparty for item in release.obligations if item.obligation_id in ref['obligation_ids']
                  and item.kind != 'watch'), None)
    fields = {key: value for key, value in ref.items() if key not in ('finding_keys', 'obligation_ids')}
    root = ctx.policy.root_causes.get(ref['primary_code'])
    title = root.name_vi if root else None
    return dict(fields, status=row['status'], deadline=row['deadline'],
                title=title or ref['primary_code'].replace('_', ' ').capitalize(),
                summary=hit.summary if hit else 'Theo dõi trạng thái theo chứng từ tại ngày chốt.',
                partner=party or (order.get('channel_code') if order else None))


def workspace(store, ctx, release):
    mid = release.merchant_id
    findings = {finding.finding_key: finding for finding in release.findings}
    return dict(merchant_id=mid, release_id=release.release_id, as_of=ctx.as_of.date().isoformat(),
                queue=[case_row(ctx, release, row, findings) for row in resolution.queue(store, mid)],
                alerts=[alert_view(alert) for alert in knowledge.list_alerts(store, mid, ctx.as_of)])


def dossier(store, ctx, release, key, principal):
    mid = release.merchant_id
    row = resolution.get_case(store, mid, key, principal)
    if not row:
        raise KeyError(key)
    try:
        scope = CaseScope(ctx, release, key)
    except KeyError:
        scope = None
    report = get_report(store, mid, key)
    disposition = get_disposition(store, mid, key)
    proposal = ResolutionProposal.from_dict(row['proposal']).to_dict() if row['proposal'] else None
    if proposal is not None:
        proposal.update(rejected_vi=row['proposal'].get('rejected_vi', []),
                        checklist_additions_vi=row['proposal'].get('checklist_additions_vi', []),
                        deadline=row['proposal'].get('deadline'), deadline_basis=row['proposal'].get('deadline_basis'),
                        narrative=row['proposal'].get('trace', {}).get('narrative', {}))
    case = case_row(ctx, release, row)
    similar = knowledge.find_similar_cases(store, mid, key, ctx.as_of, 5)
    items = knowledge.search_knowledge(store, mid, {'code': case['primary_code']}, ctx.as_of, 5)
    trace = [step.to_dict() for step in scope.trace] if scope else []
    evidence = {}
    labels = {'sales_orders': 'Đơn bán hàng', 'bank_statement': 'Sao kê ngân hàng',
              'payments': 'Giao dịch thanh toán', 'settlement_lines': 'Dòng bảng kê',
              'cod_shipments': 'Bảng kê thu hộ', 'ar_subledger': 'Bút toán', 'refunds': 'Hoàn tiền'}
    for step in trace:
        for ref in step['source_refs']:
            collection = ref.partition(':')[0]
            evidence[ref] = {'label': labels.get(collection, collection), 'detail': ref}
    payload = dict(case=case, trace=trace, report=report.to_dict() if report and
                   report.release_id == release.release_id else None,
                   human_disposition=disposition.to_dict() if disposition else None,
                   knowledge=items, similar_cases=[item.to_dict() for item in similar], proposal=proposal,
                   approvals=row['approvals'], status=row['status'], handoff=row['handoff'],
                   progress=row['progress'], outcome=row['outcome'], evidence=evidence)
    return mask_pii(payload, known_values=snapshot_pii(scope, ctx.snapshot) if scope else (), authored='scan')
