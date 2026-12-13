import { esc, money, rate, date, icon, badge, head, card, spark, empty, row, art } from './owner-ui.js';
function trend(weekly) {
  if (!weekly.length) return empty('Chưa có dữ liệu theo tuần trong kỳ này.');
  const max = Math.max(
    1,
    ...weekly.flatMap((item) => [item.sales_vnd, item.received_vnd]).filter(Number.isFinite),
  );
  return `<div class="ow-legend"><span>Doanh thu bán hàng</span><span>Tiền đã về</span></div><div class="ow-trend">${weekly.map((item) => `<div class="ow-week"><div>${['sales_vnd', 'received_vnd'].map((key, idx) => `<i class="ow-bar b${idx}" style="--h:${Math.max(0, (100 * (item[key] || 0)) / max)}%" title="${money(item[key])}"></i>`).join('')}</div><small>${date(item.week).slice(0, 5)}</small></div>`).join('')}</div><details class="ow-details"><summary>Số liệu theo tuần</summary>${weekly.map((item) => row(date(item.week), `${money(item.sales_vnd)} / ${money(item.received_vnd)}`)).join('')}</details>`;
}
export function dashboard(data, mid) {
  const total = data.totals,
    scope = mid
      ? data.directory.find((item) => item.id === mid)?.name
      : `${data.stores.length} cửa hàng`;
  const stats = [
    ['received_vnd', 'Tiền đã về', 'green', 'check'],
    ['within_vnd', 'Đang trong hạn', 'blue', 'clock'],
    ['overdue_vnd', 'Quá hạn cần kiểm tra', 'amber', 'warn'],
  ];
  const peak = Math.max(1, ...data.stores.map((shop) => shop.sales_vnd || 0));
  return (
    head(
      'Tổng quan dòng tiền',
      `${scope} · Từ ${date(data.start)} đến ${date(data.end)}`,
      `<label class="ow-control">${icon('calendar')}<select id="ow-period" aria-label="Kỳ báo cáo"><option value="28d" ${data.period === '28d' ? 'selected' : ''}>28 ngày qua</option><option value="7d" ${data.period === '7d' ? 'selected' : ''}>7 ngày qua</option></select></label>`,
    ) +
    `<div class="ow-hero-grid"><section class="ow-card ow-balance"><div class="ow-section"><h2>Tổng tiền phải nhận</h2>${badge('Theo đối soát')}</div><strong class="ow-big">${money(total.due_vnd)}</strong><div class="ow-meter" aria-hidden="true">${stats.map(([key, , tone]) => `<i class="${tone}" style="flex:${Math.max(0, total[key] || 0)}"></i>`).join('')}</div><div class="ow-stats">${stats.map(([key, label, tone, symbol]) => `<div class="${tone}"><span>${icon(symbol)}${label}</span><strong>${money(total[key])}</strong></div>`).join('')}</div></section>
 <section class="ow-action"><div>${icon('inbox')} Chủ doanh nghiệp</div>${art('check')}<h2>${data.approvals_count ? `${esc(data.approvals_count)} hồ sơ chờ duyệt` : 'Đã hết hồ sơ chờ duyệt'}</h2><p>${data.approvals_count ? 'Kế toán đã duyệt bước 1. Bạn xem bằng chứng trước khi quyết định.' : 'Khi có hồ sơ cần bạn quyết định, Finora sẽ hiển thị tại đây.'}</p><a class="ow-btn dark" href="#owner-approvals">Mở hộp duyệt ${icon('arrow')}</a></section></div>` +
    card(
      'So sánh cửa hàng',
      `<p class="ow-sub">Doanh thu bán hàng: <strong>${money(total.sales_vnd)}</strong>${total.refund_vnd > 0 ? ` · Phải hoàn khách: <strong>${money(total.refund_vnd)}</strong>` : ``}. Chọn cửa hàng để lọc.</p><div class="ow-table-wrap" tabindex="0" aria-label="Bảng so sánh cửa hàng, có thể cuộn ngang"><table class="ow-table"><thead><tr>${['Cửa hàng', 'Doanh thu bán hàng', 'Tiền đã về', 'Trong hạn', 'Quá hạn', 'Phí hiệu dụng', 'Xu hướng tuần'].map((name) => `<th scope="col">${name}</th>`).join('')}</tr></thead><tbody>${data.stores.map((shop) => `<tr><th scope="row"><button class="ow-shop" data-ow="shop" data-key="${esc(shop.id)}"><b>${icon('shop')}</b><span>${esc(shop.name)}<small>${esc(shop.id)}</small></span></button></th><td><strong>${money(shop.sales_vnd)}</strong><i class="ow-mini" style="--w:${(Math.max(0, shop.sales_vnd || 0) / peak) * 100}%"></i></td><td>${money(shop.received_vnd)}</td><td>${money(shop.within_vnd)}</td><td>${money(shop.overdue_vnd)}</td><td>${rate(shop.fee_bps)}</td><td>${spark(shop.weekly_sales_vnd)}</td></tr>${shop.refund_vnd > 0 ? `<tr class="ow-refund"><td colspan="7">${icon('warn')} ${esc(shop.name)} phải hoàn khách <strong>${money(shop.refund_vnd)}</strong></td></tr>` : ''}`).join('')}</tbody></table></div>`,
      mid
        ? '<button class="ow-link" data-ow="all">Xem tất cả cửa hàng</button>'
        : badge(`${data.stores.length} cửa hàng`),
    ) +
    `<div class="ow-pair">${card('Doanh thu và tiền về theo tuần', trend(data.weekly))}${card('Doanh thu theo kênh', data.channels.length ? data.channels.map((item) => `<div class="ow-rail">${row(item.label, money(item.sales_vnd))}<i style="--w:${(100 * (item.sales_vnd || 0)) / (total.sales_vnd || 1)}%"></i></div>`).join('') + row('Tổng doanh thu bán hàng', money(total.sales_vnd)) + row('Ghi có ngoài bán hàng (tách riêng)', money(total.non_sales_vnd)) + row('Phí hiệu dụng toàn kỳ', rate(total.fee_bps)) : empty('Chưa có doanh thu theo kênh.'))}</div>
 <div class="ow-pair">${card('Vấn đề kế toán báo chủ', data.issues.length ? data.issues.map((item) => `<div class="ow-issue"><div><strong>${esc(item.title)}</strong><p>${esc(data.directory.find((shop) => shop.id === item.merchant_id)?.name)} · ${esc(item.assignee)}</p></div><strong>${money(item.amount_vnd)}</strong></div>`).join('') : empty('Không có cảnh báo được báo lên trong kỳ.'))}${card('Tiền về có bằng chứng', row('Tự về, không quy công xử lý', money(data.recovered.self_arrived_vnd)) + row('Về sau xử lý', money(data.recovered.after_intervention_vnd)) + row('MÔ PHỎNG · không cộng vào tiền thật', money(data.recovered.simulated_vnd)))}</div>`
  );
}
