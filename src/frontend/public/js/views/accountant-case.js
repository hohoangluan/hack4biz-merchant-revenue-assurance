(function (Finora) {
  'use strict';
  const { esc } = Finora.lib.format,
    { ic } = Finora.components.ui;
  const text = (value) => esc(value ?? '—');
  const money = (value) =>
    Number.isSafeInteger(value) ? new Intl.NumberFormat('vi-VN').format(value) + 'đ' : 'Chưa rõ';
  const date = (value) => (value ? text(value.slice(0, 10).split('-').reverse().join('/')) : 'Chưa có hạn');
  const names = {
    claim_cod: 'Tra soát thu hộ',
    refund_customer: 'Lập hồ sơ hoàn khách',
    correct_books: 'Đề nghị sửa sổ',
    investigate_pos: 'Đối chiếu máy thanh toán',
    claim_payout: 'Tra soát quyết toán',
    collect_customer_balance: 'Đối chiếu khoản còn phải thu',
    request_evidence: 'Yêu cầu chứng từ',
    excess: 'Tiền thừa của khách',
    realized_loss: 'Đã xác nhận mất',
    short: 'Quá hạn / thiếu',
    loss: 'Đã xác nhận mất',
    in_transit: 'Đang trong hạn',
    books_only: 'Lệch sổ',
    customer_refund: 'Phải hoàn khách',
    unknown: 'Chưa xác định',
    verified: 'Đã xác minh',
    suspected: 'Nghi vấn',
    confirmed: 'Xác nhận',
    corrected: 'Hiệu chỉnh',
    rejected: 'Đã bác',
    policy: 'Chính sách',
    observed: 'Quan sát',
    hypothesis: 'Giả thuyết',
    policy_source: 'Theo chính sách',
    human_confirmed: 'Người xác nhận',
    record_backed: 'Có chứng từ',
    active: 'Có hiệu lực',
    pending: 'Chờ xác nhận',
    expired: 'Hết hiệu lực',
    superseded: 'Đã thay thế',
    order: 'Giá trị đơn hàng',
    payment: 'Thanh toán',
    carrier_collection: 'Thu hộ',
    carrier_fee: 'Phí vận chuyển',
    carrier_remittance: 'Nộp tiền thu hộ',
    platform_settlement: 'Đối soát sàn',
    settlement: 'Quyết toán',
    bank: 'Tài khoản nhận',
    books: 'Sổ kế toán',
    ok: 'Khớp',
    diverged: 'Có chênh lệch',
    missing: 'Thiếu chứng từ',
    proposed: 'Có bản nháp',
    open: 'Mới mở',
    awaiting_approval: 'Chờ duyệt',
    approved: 'Đủ duyệt',
    sent_simulated: 'Đã bàn giao mô phỏng',
    handed_off: 'Đã bàn giao',
    awaiting_response: 'Chờ phản hồi',
    watching: 'Đang theo dõi',
    resolved: 'Đã đóng',
    reopened: 'Mở lại',
    no_action: 'Không cần xử lý',
    claim: 'Tra soát',
    request_data: 'Yêu cầu chứng từ',
    book_correction: 'Rà soát sổ',
    refund: 'Hoàn tiền khách',
    wait_and_recheck: 'Chờ và kiểm tra lại',
    self_arrived: 'Tiền tự về',
    after_intervention: 'Tiền về sau xử lý',
    attributed_recovery: 'Thu hồi có bằng chứng quy kết',
    partner_acknowledged: 'Đối tác đã tiếp nhận',
    partner_requested_evidence: 'Đối tác yêu cầu chứng từ',
    partner_reported_paid: 'Đối tác báo đã trả',
    no_response: 'Chưa có phản hồi',
    submitted: 'Đã nộp hồ sơ',
    partner_declined: 'Đối tác từ chối',
    primary_code: 'Cùng mã đối soát',
    net: 'Sau phí',
    gross: 'Trước phí',
    none: 'Không quy tiền',
  };
  const label = (key) => text(names[key] || key),
    amountLabel = (row) =>
      row.customer_money
        ? 'Phải hoàn khách'
        : row.money_state === 'in_transit'
          ? 'Đang trong hạn'
          : row.involves_books && row.amount_at_stake_vnd == null
            ? 'Lệch sổ'
            : names[row.money_state] || 'Cần kiểm tra';
  const tone = (row) =>
    row.customer_money
      ? 'red'
      : row.money_state === 'in_transit'
        ? 'blue'
        : row.money_state === 'books_only'
          ? 'gray'
          : 'amber';
  const chip = (value, color = 'gray') => `<span class="ac-chip ac-${color}">${value}</span>`;
  const btn = (cmd, title, kind = '', extra = '') =>
    `<button type="button" class="ac-btn ${kind}" data-cmd="${cmd}" ${extra}>${title}</button>`;
  const list = (rows, empty = 'Chưa có dữ liệu.') =>
    rows?.length
      ? `<ul class="ac-list">${rows.map((value) => `<li>${text(value)}</li>`).join('')}</ul>`
      : `<p class="ac-muted">${empty}</p>`;
  const source = (object) =>
    chip(
      object?.source === 'ai'
        ? `AI${object.model ? ' · ' + text(object.model) : ''}`
        : 'Dự phòng · theo quy tắc',
      object?.source === 'ai' ? 'blue' : 'gray',
    );
  const refLink = (ref) => btn('ref', ic('data') + text(ref), 'ac-ref', `data-ref="${text(ref)}"`);
  const refs = (values) => (values || []).map(refLink).join(' ');
  const steps = ['Chênh lệch', 'Truy vết', 'Điều tra', 'Tri thức', 'Đề xuất & duyệt', 'Kết quả'];
  const section = (index, title, body) =>
    `<section class="ac-section" id="ac-step-${index}" tabindex="-1"><div class="ac-section-title"><span>${String(index + 1).padStart(2, '0')}</span><h3>${title}</h3></div>${body}</section>`;
  function traceTable(data) {
    return `<div class="ac-table-wrap"><table class="ac-table"><caption class="sr-only">Chuỗi chứng từ từ đơn hàng đến sổ kế toán</caption><thead><tr><th>Điểm đối chiếu</th><th>Kỳ vọng</th><th>Thực tế</th><th>Trạng thái</th></tr></thead><tbody>${data.trace.map((step) => `<tr><th>${label(step.step)}${step.source_refs?.length ? `<small>${refs(step.source_refs)}</small>` : ''}${step.deduction_vnd != null ? `<small>Khấu trừ ${money(step.deduction_vnd)}</small>` : ''}</th><td>${step.expected_vnd == null ? '—' : money(step.expected_vnd)}</td><td>${step.actual_vnd == null ? '—' : money(step.actual_vnd)}</td><td>${chip(step.status === 'pending' ? 'Đang chờ' : label(step.status), { ok: 'green', diverged: 'amber', pending: 'blue' }[step.status])}</td></tr>`).join('')}</tbody></table></div>`;
  }
  function investigation(data) {
    const report = data.report,
      dispo = data.human_disposition;
    return `<div class="ac-pair"><div><small>Kết luận của engine</small><b>${label(data.case.cause_status)}</b></div><div><small>Ý kiến kế toán</small><b>${dispo ? label(dispo.disposition) : 'Chưa ghi nhận'}</b>${dispo ? `<small>${text(dispo.actor)} · ${text(dispo.note)}</small>` : ''}</div></div>${
      report
        ? `<div class="ac-rowhead"><h4>Nhận định điều tra</h4>${source(report)}</div><p>${text(report.explanation?.accountant)}</p>${[
            'supporting',
            'contradicting',
          ]
            .map(
              (stance, index) =>
                `<h4>${index ? 'Bằng chứng mâu thuẫn' : 'Bằng chứng ủng hộ'}</h4>${
                  report.claims
                    .filter((claim) => claim.stance === stance)
                    .map((claim) => `<p>${text(claim.statement)} ${refLink(claim.ref)}</p>`)
                    .join('') || '<p class="ac-muted">Chưa có nhận định kèm chứng từ.</p>'
                }`,
            )
            .join('')}<h4>Dữ liệu còn thiếu</h4>${list(
            report.missing_data.map((gap) => `${gap.what} — ${gap.holder || 'Chưa xác định bên giữ'}`),
            'Không ghi nhận thiếu chứng từ.',
          )}<h4>Câu hỏi cho kế toán</h4>${list(report.questions_for_accountant, 'Chưa có câu hỏi bổ sung.')}`
        : '<p>Chưa chạy điều tra cho hồ sơ này.</p>'
    }<div class="ac-actions">${btn('run', ic('spark') + 'Chạy điều tra')}${btn('disposition', 'Ghi ý kiến kế toán', 'ac-primary')}</div>`;
  }
  function knowledgeItem(item) {
    return `<article class="ac-fact"><div class="ac-meta">${chip(label(item.tier), item.tier === 'hypothesis' ? 'amber' : 'blue')}${chip(label(item.evidence_basis), item.evidence_basis === 'record_backed' ? 'green' : 'gray')}</div><p>${text(item.statement)}</p>${refs(item.source_refs)}</article>`;
  }
  function proposalPanel(data) {
    const proposal = data.proposal;
    if (!proposal)
      return `<p>Chưa có đề xuất cho hồ sơ này.</p>${btn('propose', 'Lập đề xuất và yêu cầu duyệt', 'ac-primary')}`;
    const proseSource = (key) => proposal.narrative?.[key]?.source === 'ai' ? chip('AI', 'blue') : chip('Quy tắc');
    const alternatives = (proposal.rejected_vi || []).map((row) => `<li>${proseSource(`rejected_vi.${row.option_id}`)} <b>${label(row.action_code)}</b>${row.counterparty ? ` · ${text(row.counterparty)}` : ''}: ${text(row.reason_vi)}</li>`);
    const additions = (proposal.checklist_additions_vi || []).map((value, idx) => `<li>${proseSource(`checklist_additions_vi.${idx}`)} ${text(value)}</li>`);
    const approved = data.approvals || [],
      need = proposal.approval_requirement.approvers_required;
    return `<div class="ac-rowhead"><h4>${label(proposal.action_kind)} · bản ${text(proposal.version)}</h4>${proseSource('rationale_vi')}</div><p>${text(proposal.rationale)}</p><div class="ac-pair"><div><small>${proposal.action_kind === 'refund' ? 'Khoản phải hoàn khách' : proposal.action_kind === 'book_correction' ? 'Khoản cần rà soát sổ' : proposal.action_kind === 'wait_and_recheck' ? 'Thu hồi từ can thiệp' : 'Số tiền có thể thu hồi'}</small><b>${money(proposal.recoverable_vnd)}</b><small>${label(proposal.amount_basis)}</small></div><div><small>Bên phụ trách</small><b>${text(proposal.responsible_party)}</b></div></div><h4>Hành động hợp lệ</h4><div class="ac-meta">${proposal.valid_actions.map((action) => chip(label(action))).join('')}</div>${alternatives.length ? `<h4>Phương án không chọn</h4><ul class="ac-list">${alternatives.join('')}</ul>` : ''}<h4>Chứng từ cần có</h4>${list(proposal.evidence_checklist)}${additions.length ? `<ul class="ac-list">${additions.join('')}</ul>` : ''}${proposal.recheck_on ? `<p>Kiểm tra lại ngày <b>${date(proposal.recheck_on)}</b>.</p>` : ''}${
      proposal.draft_package
        ? `<details class="ac-fold"><summary>Đọc hồ sơ nháp ${proseSource('draft_message_vi')}</summary>${Object.values(proposal.draft_package)
            .map((part) => `<p>${text(part)}</p>`)
            .join('')}</details>`
        : ''
    }<h4>Phê duyệt có tên · ${approved.filter((row) => row.decision === 'approve').length}/${text(need)}</h4><p>${need > 1 ? 'Cần hai người khác nhau; kế toán duyệt bước đầu.' : need === 1 ? 'Cần một người duyệt trước khi bàn giao.' : 'Không cần duyệt hoặc bàn giao.'}</p>${approved.map((row) => `<p>${text(row.actor)} · bước ${text(row.step)} · ${row.decision === 'approve' ? 'Đã duyệt' : 'Đã bác'} ${text(row.note)}</p>`).join('')}<div class="ac-actions">${['open', 'reopened', 'rejected', 'proposed'].includes(data.status) ? btn('propose', 'Yêu cầu duyệt', 'ac-primary') : ''}${data.status === 'awaiting_approval' && !approved.some((row) => row.actor === Finora.identity.id) ? btn('approve', `Duyệt bước ${approved.length + 1}`, 'ac-primary') + btn('reject', 'Yêu cầu chỉnh sửa') : ''}${data.status === 'approved' ? btn('handoff', 'Bàn giao · MÔ PHỎNG', 'ac-primary') : ''}</div>${data.handoff ? `<div class="ac-callout"><b>MÔ PHỎNG · Đã bàn giao</b><p>${text(data.handoff.actor)} · ${date(data.handoff.at)}. Finora không gửi thật.</p></div>${Finora.identity.roleKey !== 'owner' ? btn('progress', 'Ghi tiến độ mô phỏng') : ''}` : ''}${(data.progress || []).map((record) => `<p>${chip('MÔ PHỎNG', 'amber')} ${label(record.status)} · ${text(record.actor)} · ${text(record.note)}</p>`).join('')}`;
  }
  function render(data) {
    const row = data.case;
    return `<div class="ac-dossier-head"><div class="ac-meta">${chip(ic('orders') + 'Hồ sơ đối soát', 'dark')}<span>${text(row.case_key)}</span><span> / </span><span>${text(row.partner)}</span></div><div class="ac-dossier-line"><h2>${text(row.title)}</h2><div class="ac-exposure"><small>${text(amountLabel(row))}</small><strong>${money(row.amount_at_stake_vnd)}</strong></div></div></div><div class="ac-file-body"><nav class="ac-rail" aria-label="Các bước trong hồ sơ"><h4>Trong hồ sơ</h4>${steps.map((name, index) => `<button data-step="${index}" ${index === 0 ? 'aria-current="step"' : ''}><span>${String(index + 1).padStart(2, '0')}</span>${name}</button>`).join('')}</nav><div class="ac-scroll" tabindex="0" aria-label="Nội dung sáu bước">${section(0, steps[0], `<p>${text(row.summary).replaceAll(' ₫', 'đ')}</p><div class="ac-pair"><div><small>Hạn đối chiếu</small><b>${date(row.deadline)}</b></div><div><small>Trạng thái xử lý</small><b>${label(data.status)}</b></div></div>`)}${section(1, steps[1], `<p>${row.first_divergence_step ? `Lệch đầu tiên tại <b>${label(row.first_divergence_step)}</b>. Đây là vị trí, chưa phải nguyên nhân.` : 'Chưa ghi nhận điểm lệch đầu tiên.'}</p>${traceTable(data)}`)}${section(2, steps[2], investigation(data))}${section(3, 'Tri thức & hồ sơ tương tự', `${(data.knowledge || []).map(knowledgeItem).join('') || '<p>Chưa có tri thức phù hợp.</p>'}<h4>Hồ sơ có đặc điểm chung</h4>${(data.similar_cases || []).map((other) => `<div class="ac-rowhead">${btn('case', text(other.case_key), '', `data-id="${text(other.case_key)}"`)}<small>${other.matched_features.map(label).join(', ')} · ${text(Math.round(other.score * 100))}% tương đồng · ${other.outcome?.attribution ? label(other.outcome.attribution) : 'Chưa có kết quả quy kết'}</small></div>`).join('') || '<p>Chưa tìm thấy hồ sơ tương tự.</p>'}`)}${section(4, steps[4], proposalPanel(data))}${section(5, 'Kết quả & cập nhật tri thức', data.outcome ? `${data.outcome.simulated ? `<h4>Kết quả mô phỏng · ${money(data.outcome.amount_vnd)}</h4>${chip('MÔ PHỎNG', 'amber')}<p>Không ghi nhận tiền thu hồi hay chứng từ thật.</p>` : `<h4>${label(data.outcome.attribution)} · ${money(data.outcome.amount_vnd)}</h4><p>Đối chiếu tri thức cập nhật từ chứng từ kết quả.</p>`}${refs(data.outcome.evidence_refs)}<a href="#knowledge">Mở tri thức doanh nghiệp</a>` : '<div class="ac-callout"><b>Chưa có chứng từ kết quả</b><p>Phản hồi của đối tác hoặc bàn giao mô phỏng không phải là tiền về. Chỉ quy kết thu hồi khi có chứng từ mới.</p></div>')}</div></div>`;
  }
  Finora.views.accountantCase = {
    render,
    text,
    money,
    date,
    chip,
    btn,
    label,
    amountLabel,
    tone,
    knowledgeItem,
    refs,
  };
})(window.Finora);
