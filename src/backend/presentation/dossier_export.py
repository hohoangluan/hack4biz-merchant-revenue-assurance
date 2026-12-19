"""Read-only merchant case export. An exported copy is never an approval or a handoff."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from backend.agents.pii import mask_narrative, mask_pii, pii_values
from backend.governance import agreements
from backend.policy_agent.service import resolve_policy
from backend.resolution import daily_work

from .evidence import evidence_for
from .journey import OrderBook
from .plain import FIELD_VI
from .view_model import vnd


STATES = {
    'open': 'Chưa lập đề xuất', 'proposed': 'Bản nháp', 'awaiting_approval': 'Đang chờ duyệt',
    'approved': 'Đã đủ chữ ký', 'rejected': 'Đã từ chối', 'reopened': 'Cần kiểm tra lại',
    'handed_off': 'Đã bàn giao mô phỏng', 'sent_simulated': 'Đã gửi mô phỏng',
    'awaiting_response': 'Đang chờ phản hồi', 'resolved': 'Đã đóng hồ sơ',
    'watching': 'Đang theo dõi', 'no_action': 'Không cần xử lý',
}
PROGRESS = {
    'submitted': 'Đã nộp hồ sơ', 'partner_acknowledged': 'Đối tác đã tiếp nhận',
    'partner_requested_evidence': 'Đối tác yêu cầu chứng từ', 'partner_declined': 'Đối tác từ chối',
    'partner_reported_paid': 'Đối tác báo đã trả, cần kiểm chứng', 'no_response': 'Chưa có phản hồi',
}


def _day(value):
    return '/'.join(reversed(value[:10].split('-'))) if value else None


def _time(value):
    return datetime.fromisoformat(value).astimezone(timezone(timedelta(hours=7))).strftime('%d/%m/%Y %H:%M:%S')


def _history(store, mid, key, data):
    rows = []
    for event in store.audit_trail(mid, key):
        detail = event['detail']
        if event['action'] == 'case_transition':
            status = STATES.get(detail['to'], detail['to'])
        elif event['action'] == 'case_opened':
            status = 'Mở hồ sơ'
        elif event['action'] == 'approval_recorded':
            status = ('Đã ký' if detail['decision'] == 'approve' else 'Từ chối') + f" bước {detail['step']}"
        elif event['action'] == 'HumanDispositionRecorded':
            status = 'Kế toán ghi nhận kết quả xác minh'
        else:
            continue
        version = detail.get('proposal_version')
        rows.append((event['at'], event['actor'], status, f'Bản {version}' if version else ''))
    for item in daily_work.history(store, mid, key):
        rows.append((item['at'], item['actor'], f"Giao cho {item['recipient']}", f"Hạn nội bộ {_day(item['due'])}"))
    for item in data['progress']:
        rows.append((item['at'], item['actor'], PROGRESS.get(item['status'], item['status']), 'Mô phỏng'))
    if receipt := data['handoff']:
        rows.append((receipt['at'], receipt['actor'], 'Mã bàn giao mô phỏng', receipt['handoff_id']))
    return [(_time(at), *rest) for at, *rest in sorted(rows)]


def _terms(store, ctx, release, key, data):
    proposal, report = data['proposal'] or {}, data['report'] or {}
    try:
        terms = resolve_policy(ctx, release, key, amendments=agreements.records(store, release.merchant_id))
    except KeyError:  # A fully settled order may no longer have a live policy case.
        terms = {}
    clauses, checks = [], []
    for claim in terms.get('claims', []):
        sources = [' '.join(str(source[field]) for field in ('document', 'reference', 'locator', 'version')
                            if source.get(field)) for source in claim['sources']]
        clauses.append((claim['title'], claim['answer'], '\n'.join(sources)))
        checks.extend(('Còn thiếu', gap) for gap in claim['missing'])
    for path in terms.get('resolution_paths', []):
        checks.extend(('Còn thiếu', gap) for gap in path['missing'])
        checks.extend(('Cần đối chiếu', FIELD_VI.get(item, item)) for item in path['evidence'])
        checks.append(('Bước tiếp theo', path['next_step']))
    checks.extend(('Còn thiếu', gap['what']) for gap in report.get('missing_data', []))
    checks.extend(('Cần đối chiếu', item) for item in proposal.get('evidence_checklist', []))
    checks.extend(('Kiểm tra thêm', item) for item in proposal.get('checklist_additions_vi', []))
    if not any(status == 'Còn thiếu' for status, _ in checks):
        checks.append(('Mức độ đầy đủ', 'Chưa xác định mục nào còn thiếu. Cần kiểm tra bản gốc trước khi gửi.'))
    return clauses, list(dict.fromkeys(checks))


def _calculations(book, data):
    rows = []
    for order in data['orders']:
        oid = order['order_id']
        balance = order.get('refund_balance')
        if balance and balance.get('original_vnd'):
            rows.append((oid, 'Hoàn khách', balance['original_vnd'], balance['settled_vnd'],
                         balance['remaining_vnd'], 'Phải hoàn ban đầu trừ tiền đã hoàn. '
                         f"Đang chờ {vnd(balance['pending_vnd'])}. Được yêu cầu thêm {vnd(balance['max_new_request_vnd'])}."))
        for record, detail in zip(book.traces.get(oid, ()), book.journey(oid), strict=True):
            if record.step == 'refund' and balance and balance.get('original_vnd'):
                continue
            expected, actual = record.expected_vnd, record.actual_vnd
            difference = expected - actual if expected is not None and actual is not None else None
            rows.append((oid, detail['label'], expected, actual, difference, detail['note']))
    return rows


def _source_records(book, release, data):
    refs = set(data['evidence'])
    refs.update((data['outcome'] or {}).get('evidence_refs', ()))
    refs.update(f"sales_orders:{o['order_id']}" for o in data['orders'])
    for finding in release.findings:
        if finding.scope_type == 'settlement' and 'BATCH-' + finding.scope_id == data['case']['case_key']:
            refs.update(finding.evidence)
    rows = []
    for ref in sorted(refs):
        record = book.records.get(ref)
        if not record:
            continue
        evidence = evidence_for(book, ref)
        rows.append((ref, record.ref.locator, evidence['label'], evidence['detail']))
    return rows


def sections(store, ctx, release, data):
    """One allowlisted view for the workbook, print report and archived attachments."""
    book = OrderBook(ctx, release)
    case, proposal = data['case'], data['proposal'] or {}
    mid, key = release.merchant_id, case['case_key']
    private = {value for group in ctx.snapshot.collections.values() for row in group if row.merchant_id == mid
               for value in pii_values(row.fields)}
    terms, checks = _terms(store, ctx, release, key, data)
    review = proposal.get('decision_review') or {}
    version = proposal.get('version')
    signed = [a for a in data['approvals'] if a['decision'] == 'approve' and a['proposal_version'] == version]
    blocked = case.get('evidence_hold') or proposal.get('policy_stale') or review.get('blocking')
    approved = (data['status'] in ('approved', 'handed_off', 'sent_simulated', 'awaiting_response', 'resolved')
                and signed and len(signed) == data['approvers_required'] and not blocked)
    label = 'TẠM DỪNG KÝ' if blocked else 'ĐÃ DUYỆT' if approved else 'BẢN NHÁP'
    form = data['form']
    # Preserve the stored version, including its exact order lines, before UI wording substitutions.
    stored = store.get('Z5', 'proposal', mid, key, version) if version else None
    draft = (stored or {}).get('draft_package') or {}
    message = draft.get('body') or draft.get('message') or '\n'.join([form['message'], *form['lines']])
    if blocked:
        message = 'Cần kiểm tra và lập lại đề xuất trước khi sử dụng biểu mẫu.'
    message = mask_narrative(message, known_values=private)
    deadline = _day(proposal.get('deadline') or case.get('deadline'))
    summary = [
        ('Trạng thái bản xuất', label), ('Hồ sơ', key), ('Cửa hàng', f'{book.shop} ({mid})'),
        ('Vấn đề', case['title']), ('Tiến độ', STATES.get(data['status'], data['status'])),
        ('Phải hoàn khách' if case['customer_money'] else 'Giá trị cần đối chiếu', case['amount_at_stake_vnd']),
        ('Ngày chốt dữ liệu', _day(release.as_of)), ('Hạn phản hồi', deadline or 'Chưa có hạn được xác minh'),
        ('Ngày kiểm lại', _day(case.get('recheck_on')) or 'Chưa có lịch'),
        ('Đề xuất', f"{proposal['proposal_id']} / Bản {version}" if version else 'Chưa lập đề xuất'),
        ('Chữ ký', f"{len(signed)} / {data['approvers_required']}" if data['approvers_required'] else 'Không yêu cầu'),
        ('Nơi nhận dự kiến', form['party']), ('Nội dung biểu mẫu', message),
        ('Phạm vi', 'Bản đối chiếu nội bộ. Finora không gửi hồ sơ hoặc chuyển tiền thật.'),
        ('Phiên dữ liệu', release.release_id), ('Phiên chính sách', ctx.policy.policy_id),
    ]
    if proposal:
        summary.append((proposal.get('amount_label', 'Giá trị đề xuất'), proposal['recoverable_vnd']))
        summary.append(('Phiên dữ liệu của đề xuất', stored['release_id']))
    if data['outcome']:
        outcome = data['outcome']
        summary.append(('Kết quả mô phỏng' if outcome.get('simulated') else 'Giá trị đã đối chiếu', outcome.get('amount_vnd')))
    approvals = []
    for row in data['approvals']:
        proof = row.get('refund_verification') or {}
        proof_text = '\n'.join(f"{p['payment_id']} / {p['provider_txn_id']} / {vnd(p['amount_vnd'])}"
                               for p in proof.get('transactions', ()))
        approvals.append((f"Bản {row['proposal_version']}", f"Bước {row['step']}", row['actor'], _time(row['at']),
                          'Đã ký' if row['decision'] == 'approve' else 'Từ chối',
                          '\n'.join(filter(None, [proof.get('reference'), proof_text]))))
    summary.extend((o['order_id'], o['net_assumption']) for o in data['orders'] if o.get('net_assumption'))
    orders = [(o['order_id'], o['partner_ref'], _day(o['ordered_at']), o['payable_vnd'], o['expected_net_vnd'],
               o['received_vnd'], o.get('adjustment_vnd')) for o in data['orders']]
    groups = [
        ('Hồ sơ', ['Thông tin', 'Nội dung'], [32, 96], summary),
        ('Đơn liên quan', ['Mã đơn', 'Mã đối tác', 'Ngày đặt', 'Giá trị đơn', 'Dự kiến sau phí', 'Đã nhận', 'Lệch sổ'],
         [19, 25, 16, 19, 20, 19, 18], orders),
        ('Đối chiếu', ['Mã đơn', 'Bước', 'Dự kiến (A)', 'Thực tế (B)', 'A trừ B', 'Căn cứ từng bước'],
         [18, 23, 17, 17, 17, 48], _calculations(book, data)),
        ('Điều khoản', ['Nội dung', 'Điều khoản và cách áp dụng', 'Tài liệu và vị trí'], [32, 66, 42], terms),
        ('Cần kiểm tra', ['Yêu cầu', 'Hạng mục chứng từ'], [30, 96], checks),
        ('Chữ ký', ['Đề xuất', 'Lượt', 'Tài khoản', 'Thời điểm (GMT+7)', 'Quyết định', 'Phiếu tra soát và giao dịch'],
         [14, 12, 18, 26, 16, 50], approvals),
        ('Lịch sử', ['Thời điểm (GMT+7)', 'Tài khoản', 'Hoạt động', 'Tham chiếu'], [26, 22, 46, 42],
         _history(store, mid, key, data)),
        ('Chứng từ', ['Mã nguồn', 'Vị trí', 'Loại chứng từ', 'Trích dữ liệu đã lọc'], [34, 18, 27, 67],
         _source_records(book, release, data)),
    ]
    return mask_pii(groups, known_values=private)
