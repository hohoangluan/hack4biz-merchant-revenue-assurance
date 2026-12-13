import { esc, icon, money, date, source, badge, head, card, button, empty } from './owner-ui.js';
export function approvals(data, active) {
  const list = data.items,
    item = list[active] || list[0];
  return (
    head('Hộp duyệt của chủ', 'Xem bằng chứng và quyết định với tư cách người duyệt thứ hai.') +
    (!item
      ? card(
          'Không còn hồ sơ chờ duyệt',
          empty('Các hồ sơ mới sẽ xuất hiện sau khi kế toán hoàn tất bước 1.'),
        )
      : `<div class="ow-split"><section class="ow-card ow-list"><header class="ow-section"><h2>Chờ quyết định</h2>${badge(list.length)}</header>${list.map((entry, idx) => `<button data-ow="case" data-index="${idx}" class="ow-entry ${entry === item ? 'chosen' : ''}" aria-pressed="${entry === item}">${icon('doc')}<span><small>${esc(entry.store_name)}</small><strong>${esc(entry.title)}</strong><em>${money(entry.amount_vnd)}</em></span>${icon('chevron')}</button>`).join('')}</section><div class="ow-stack"><section class="ow-card"><div class="ow-section">${badge('Chờ duyệt bước 2', 'amber')}<span class="ow-meta">${esc(item.proposal_id)} · Phiên bản ${esc(item.proposal_version)}</span></div><h2 class="ow-title">${esc(item.title)}</h2><p class="ow-sub">${esc(item.store_name)}</p><div class="ow-slab"><span>Giá trị cần xem xét ${item.amount_basis === 'net' ? '· sau phí' : ''}</span><strong>${money(item.amount_vnd)}</strong><small>Chưa ghi nhận là tiền thu hồi.</small></div><div class="ow-section"><h3>Vì sao cần bạn duyệt?</h3>${source(item.source)}</div><p>${esc(item.rationale)}</p><p class="ow-note">${esc({ books_change: 'Đề xuất tác động đến sổ kế toán.', amount_above_threshold: 'Giá trị đề xuất vượt ngưỡng duyệt một người.' }[item.reason] || 'Hồ sơ yêu cầu hai người duyệt độc lập.')} ${esc(item.next_action)}</p><h3>Chứng từ đối chiếu</h3>${item.evidence.map((proof) => `<details class="ow-proof"><summary>${icon('doc')} ${esc(proof.label)} <small>${esc(proof.ref)}</small></summary><p>${esc(proof.detail)}</p></details>`).join('') || empty('Chưa có chứng từ tóm tắt.')}<div class="ow-sign"><b>${icon('check')}</b><span><strong>Bước 1 · ${esc(item.first.name)}</strong><small>Đã duyệt ngày ${date(item.first.at)}</small></span></div><div class="ow-actions">${button('Duyệt bước 2', 'approve', 'primary')}${button('Trả lại kế toán', 'reject')}</div><p class="ow-foot">Duyệt không gửi hồ sơ. Bàn giao sau đó chỉ là MÔ PHỎNG.</p></section></div></div>`)
  );
}
