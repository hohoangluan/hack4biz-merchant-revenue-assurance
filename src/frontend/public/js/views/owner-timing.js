import { esc, money } from './owner-ui.js';

const percent = new Intl.NumberFormat('vi-VN', { style: 'percent', maximumFractionDigits: 1 });
const integer = new Intl.NumberFormat('vi-VN');
const valid = value => Number.isSafeInteger(value) && value >= 0;
const bands = [['0-5', '0–5 ngày'], ['6-20', '6–20 ngày'], ['>20', 'Trên 20 ngày']];
const missing = '<span class="oc-unknown">Chưa đủ dữ liệu</span>';

export function onTime(row) {
  const { numerator, denominator } = row.on_time ?? {};
  if (!valid(numerator) || !valid(denominator) || numerator > denominator) return missing;
  if (!denominator) return 'Chưa có đơn đến hạn';
  return `${percent.format(numerator / denominator)}<small>${integer.format(numerator)}/${integer.format(denominator)} đơn</small>`;
}

function amount(row, key) {
  const matches = Array.isArray(row.ageing) ? row.ageing.filter(item => item?.band === key) : [];
  const item = matches[0];
  if (matches.length !== 1 || item.unit !== 'business_days_after_grace' ||
      !valid(item.count) || !valid(item.amount_vnd)) return missing;
  return `${money(item.amount_vnd)}<small>${integer.format(item.count)} đơn</small>`;
}

export function timingSummary(rows) {
  if (!rows.length) return '';
  const basis = rows.map(row => row.on_time?.basis?.trim() || 'Chưa có định nghĩa từ dữ liệu chốt.');
  const shared = new Set(basis).size === 1;
  return `<section class="oc-timing" aria-label="Đúng hạn và tuổi khoản thiếu theo kênh">
    <div class="oc-timing-head" aria-hidden="true">
      <span>Kênh bán</span><span>Về đúng hạn</span>${bands.map(([,label]) => `<span>${label}</span>`).join('')}
    </div>
    ${rows.map((row, i) => `<a class="oc-timing-row${row.label?.length > 20 || row.ageing?.some?.(item => item?.amount_vnd >= 1e9) ? ' oc-long' : ''}" href="#owner-prevention/${encodeURIComponent(row.channel)}/plan">
      <strong>${esc(row.label || row.channel)}</strong>
      <span><span class="oc-timing-key">Đúng hạn </span>${onTime(row)}</span>
      ${bands.map(([key,label]) => `<span><span class="oc-timing-key">${label}</span>${amount(row,key)}</span>`).join('')}
      ${shared ? '' : `<small class="oc-definition">${esc(basis[i])}</small>`}
    </a>`).join('')}
    <p>${shared ? esc(basis[0]) + ' ' : ''}Tuổi khoản thiếu tính theo ngày làm việc sau ân hạn, loại trừ tiền đang về.</p>
  </section>`;
}
