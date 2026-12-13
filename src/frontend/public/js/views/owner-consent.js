import {
  esc,
  icon,
  date,
  badge,
  head,
  card,
  empty,
  art,
  purposeNames,
  purposeCopy,
} from './owner-ui.js';
export function consent(data, shopName) {
  const active = data.purposes.filter((row) => row.record && !row.record.revoked_at);
  return (
    head(
      'Quyền sử dụng dữ liệu',
      `${shopName} · Bạn quyết định mục đích sử dụng doanh thu đã xác minh.`,
    ) +
    `<div class="ow-consent"><section class="ow-action ow-permission"><div>${icon('shield')} Kiểm soát chia sẻ</div>${art('lock')}<h2>${active.length} / ${data.purposes.length} mục đích<br>đang được phép</h2><p>Không cấp quyền vẫn có thể đối soát, xử lý chênh lệch và xem dòng tiền.</p><div class="ow-boundary"><strong>Phạm vi dữ liệu</strong><p>Chỉ doanh thu đã xác minh của cửa hàng đang chọn. Không bao gồm thông tin người mua.</p></div></section><div class="ow-stack">${card(
      'Đồng ý theo từng mục đích',
      data.purposes
        .map((row, idx) => {
          const on = !!row.record && !row.record.revoked_at;
          return `<article class="ow-purpose"><div class="ow-section"><h3>${esc(purposeNames[row.purpose] || row.purpose)}</h3>${badge(on ? 'Đã đồng ý' : row.record ? 'Đã thu hồi' : 'Chưa đồng ý', on ? 'green' : '')}</div><p>${esc(purposeCopy[row.purpose])}</p>${row.record ? `<p class="ow-foot">${on ? 'Cấp quyền' : 'Thu hồi'} ngày ${date(row.record.revoked_at || row.record.granted_at)}</p>` : ''}<button class="ow-btn ${on ? '' : 'primary'}" data-ow="permission" data-index="${idx}">${on ? 'Thu hồi quyền' : 'Xem và cấp quyền'}</button></article>`;
        })
        .join(''),
    )}${card('Lịch sử đồng ý', data.history.length ? data.history.map((event) => `<div class="ow-event">${icon(event.action === 'grant' ? 'check' : 'clock')}<div><strong>${event.action === 'grant' ? 'Đã cấp' : 'Đã thu hồi'} · ${esc(purposeNames[event.purpose])}</strong><p>${esc(event.actor)} · ${date(event.at)} · ${esc(new Date(event.at).toLocaleTimeString('vi-VN', { timeZone: 'Asia/Ho_Chi_Minh', hour: '2-digit', minute: '2-digit' }))}</p></div></div>`).join('') : empty('Chưa có lần cấp hoặc thu hồi quyền nào cho cửa hàng này.'))}</div></div>`
  );
}
