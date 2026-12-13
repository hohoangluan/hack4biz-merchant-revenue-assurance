import {
  esc,
  money,
  rate,
  date,
  icon,
  badge,
  head,
  card,
  empty,
  decisions,
} from './owner-ui.js';
export function channels(metrics, recs, key, shopName) {
  const list = metrics.channels,
    metric = list.find((item) => item.channel === key) || list[0],
    item = recs.items.find((row) => row.channel === metric?.channel);
  const viewHead = head(
    'Kênh thu tiền',
    `${shopName} · Quan sát từ ${date(metrics.start)} đến ${date(metrics.end)}`,
  );
  if (!metric)
    return (
      viewHead +
      card('Chưa có kênh để so sánh', empty('Cần dữ liệu giao dịch đã đối soát của cửa hàng.'))
    );
  const rail = `<section class="ow-card ow-list"><header class="ow-section"><h2>Kênh bán hàng</h2>${badge(list.length)}</header>${list.map((entry, idx) => `<button class="ow-entry ${metric === entry ? 'chosen' : ''}" data-ow="channel" data-index="${idx}" aria-pressed="${metric === entry}">${icon('shop')}<span><strong>${esc(entry.label)}</strong><small>${money(entry.sales_vnd)} doanh thu</small></span>${icon('chevron')}</button>`).join('')}</section>`;
  const baseline = `<section class="ow-card"><header class="ow-section"><h2 class="ow-title">${esc(metric.label)}</h2>${badge('Quan sát · đã đối soát', 'green')}</header><div class="ow-numbers">${[
    ['Doanh thu bán hàng', money(metric.sales_vnd)],
    ['Tiền đã về', money(metric.received_vnd)],
    ['Phí hiệu dụng', rate(metric.fee_bps)],
  ]
    .map(([label, num]) => `<div><small>${label}</small><strong>${num}</strong></div>`)
    .join(
      '',
    )}</div><p class="ow-foot">Phí ${money(metric.fee_vnd)} trên cơ sở tính phí ${money(metric.fee_base_vnd)} · ${esc(metric.fee_samples ?? '—')} mẫu.</p></section>`;
  if (!item)
    return (
      viewHead +
      `<div class="ow-split">${rail}<div class="ow-stack">${baseline}${card('Chưa có đề xuất', empty('Finora chưa có đề xuất đã phát hành cho kênh này.'))}</div></div>`
    );
  const decision = decisions[item.decision] || 'Chưa có chiến lược hợp lệ',
    alt = item.vpbank;
  const proseSource = (key) => badge(item.narrative?.[key]?.source === 'ai' ? 'AI' : 'Quy tắc');
  const proseList = (rows, key) => (rows || []).map((value, idx) => `<p>${proseSource(`${key}.${idx}`)} ${esc(value)}</p>`).join('');
  const recommendation = `<section class="ow-card"><div class="ow-section"><h2>Phương án đề xuất</h2>${proseSource('rationale_vi')}</div><h3 class="ow-title">${esc(decision)}</h3><p>${esc(item.rationale)}</p><div class="ow-trade"><div><strong>Lợi ích có thể đạt</strong><p>${esc(item.benefit)}</p></div><div><strong>Điều phải đánh đổi</strong><p>${esc(item.drawback)}</p>${proseList(item.tradeoffs_vi, 'tradeoffs_vi')}</div></div><p class="ow-foot">${badge('Giả định', 'amber')} ${esc(item.condition)}</p></section>`;
  const alternative = alt
    ? `<section class="ow-card ow-bank"><div class="ow-section"><h2>Phương án VPBank</h2>${badge('Chưa có báo giá')}</div><h3>${esc(alt.product || 'Chưa xác định sản phẩm tương đương')}</h3><p>${esc(alt.comparison)}</p><p><strong>Khi nào phù hợp hơn?</strong> ${esc(alt.when_better)}</p>${item.vpbank_note_vi ? `<p>${proseSource('vpbank_note_vi')} ${esc(item.vpbank_note_vi)}</p>` : ''}<small>Nguồn: ${alt.sources.map(esc).join('; ')}. Phí và thời gian tiền về chưa được xác nhận.</small></section>`
    : card('Phương án VPBank', empty('Chưa có phương án thay thế có thể so sánh cho kênh này.'));
  const questions = card(
    'Điều Finora không biết',
    `${proseList(item.questions_for_owner_vi, 'questions_for_owner_vi')}<form id="ow-context"><p class="ow-sub">Câu trả lời của bạn chỉ cập nhật đề xuất cho kênh ${esc(metric.label)}.</p>${item.questions.map((question, idx) => `<label class="ow-field">${esc(question.label)}<select name="answer-${idx}"><option value="">Chưa xác nhận</option>${question.choices.map((choice, index) => `<option value="${index}" ${choice.value === question.answer ? 'selected' : ''}>${esc(choice.label)}</option>`).join('')}</select></label>`).join('')}<button class="ow-btn" ${!item.questions.length || recs.version == null ? 'disabled' : ''}>Cập nhật đề xuất</button></form>`,
  );
  const selection = card(
    'Chiến lược của cửa hàng',
    `<form id="ow-strategy"><p class="ow-sub">Chọn phương án để ghi nhận ý định. Không đổi nhà cung cấp hay đăng ký dịch vụ.</p>${item.selected ? badge(`Đã chọn: ${decisions[item.selected]}`, 'green') : ''}<label class="ow-field">Chiến lược<select name="decision" required><option value="">Chọn một chiến lược</option>${item.options.map((value) => `<option value="${esc(value)}" ${value === item.selected ? 'selected' : ''}>${esc(decisions[value] || value)}</option>`).join('')}</select></label><button class="ow-btn primary" ${!item.options.length || recs.version == null ? 'disabled' : ''}>Lưu chiến lược</button></form>`,
  );
  const actions =
    recs.version == null
      ? card(
          'Thông tin bổ sung',
          empty('Đây là bản tư vấn chỉ đọc. Chưa có phiên bản cho phép ghi lựa chọn.'),
        )
      : questions + selection;
  return (
    viewHead +
    `<div class="ow-split"><div class="ow-stack">${rail}${actions}</div><div class="ow-stack">${baseline}${recommendation}${alternative}</div></div>`
  );
}
