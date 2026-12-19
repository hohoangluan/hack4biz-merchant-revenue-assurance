import { esc, money, icon, badge, paymentLabel } from './owner-ui.js';

const fmt = value => value.toLocaleString('vi-VN', { maximumFractionDigits: 2 });

export function segmentName(item) {
  const focus = item.focus_segment;
  if (!focus) return '';
  const partner = focus.partner !== focus.method && focus.partner !== item.channel && focus.partner !== 'unknown' && focus.partner;
  return [focus.method && focus.method !== 'unknown' && paymentLabel(focus.method),
    partner && paymentLabel(partner, 'partner')].filter(Boolean).join(' · ');
}

export function evidence(item) {
  const m = item.metrics || {};
  const data = [];
  const match = m.match_rate;
  if (match?.denominator > 0 && Number.isFinite(match.numerator))
    data.push(['Đơn đã khớp', `${match.numerator}/${match.denominator}`]);
  if (m.partial_receipt_orders?.value > 0)
    data.push(['Nhận một phần', `${m.partial_receipt_orders.value} đơn`]);
  if (m.open_shortfall_vnd?.value > 0) data.push(['Còn thiếu', money(m.open_shortfall_vnd.value)]);
  if (m.open_excess_vnd?.value > 0) data.push(['Thu thừa sau phí', money(m.open_excess_vnd.value)]);
  if (data.length < 3 && Number.isFinite(m.effective_fee_bps?.value))
    data.push(['Phí thực tế', fmt(m.effective_fee_bps.value / 100) + '%']);
  if (data.length < 3 && Number.isFinite(m.sales_revenue_vnd?.value))
    data.push(['Doanh thu', money(m.sales_revenue_vnd.value)]);
  return !data.length ? '' : `<div class="oi-stats">${data.map(([label,value]) =>
    `<div><small>${label}</small><strong>${esc(value)}</strong></div>`).join('')}</div>`;
}

function assumption(value, positive, negative, unit) {
  if (!Number.isFinite(value)) return '';
  return `${value === 0 ? 'Không đổi' : (value > 0 ? positive : negative) + ' ' + fmt(Math.abs(value)) + ' ' + unit}`;
}
const scenarioNames = { low: 'Bất lợi', base: 'Cơ sở', high: 'Thuận lợi' };
const effects = [
  ['annual_fee_savings_vnd', 'Phí giảm mỗi năm', 'Phí tăng mỗi năm'],
  ['annual_capital_cost_benefit_vnd', 'Chi phí vốn giảm mỗi năm', 'Chi phí vốn tăng mỗi năm'],
  ['working_capital_released_vnd', 'Vốn dùng sớm hơn một lần', 'Vốn cần thêm một lần'],
];

function scenarioContent(scenario) {
  const m = scenario.metrics;
  const fee = assumption(m.fee_delta_bps?.value / 100, 'giảm', 'tăng', 'điểm %');
  const time = assumption(m.days_faster?.value, 'sớm hơn', 'trễ hơn', 'ngày');
  const assumptions = [fee && 'Phí ' + fee.toLowerCase(), time && 'Tiền về ' + time.toLowerCase()].filter(Boolean);
  const result = effects.map(([key, plus, minus]) => {
    const value = m[key]?.value;
    return !Number.isFinite(value) ? '' : `<div class="${key === 'working_capital_released_vnd' ? 'oi-capital' : ''}"><span>${value < 0 ? minus : plus}</span><b class="${value < 0 ? 'oi-cost' : ''}">${money(Math.abs(value))}</b></div>`;
  }).join('');
  const cost = m.capital_rate?.value;
  return `<p class="oi-assumption">${assumptions.join(' · ')}</p><div class="oi-results">${result}</div>
    <details class="oc-more"><summary>Cách tính và giới hạn ${icon('chevron')}</summary>
      ${Number.isFinite(cost) ? `<p>Chi phí vốn giả định ${fmt(100 * cost)}%/năm. Khoản vốn giải phóng chỉ phát sinh một lần.</p>` : ''}
      ${(scenario.conditions || []).map(line => `<p>${esc(line.replaceAll(';', ','))}</p>`).join('')}
    </details>`;
}

// Use the number of orders contributing to sales, not every attempted payment.
export function targetFor(sales, percent) {
  if (!(Number.isSafeInteger(sales?.value) && sales.value > 0 && Number.isSafeInteger(sales.sample_size) &&
      sales.sample_size > 0 && Number.isInteger(percent) && percent > 0 && percent <= 100)) return null;
  const extra = Math.ceil(sales.value * percent / 100);
  return { extra, target: sales.value + extra, orders: Math.ceil(extra * sales.sample_size / sales.value) };
}

function choiceGroup(name, options, current, body, label) {
  return `<div class="oi-segments" role="group" aria-label="${label}">${options.map(([key, text]) =>
    `<button type="button" data-choice="${key}" aria-pressed="${key === current}" aria-controls="${name}-${key}">${text}</button>`).join('')}</div>
    ${options.map(([key]) => `<div id="${name}-${key}" class="oi-panel" ${key === current ? '' : 'hidden'}>${body(key)}</div>`).join('')}`;
}

export function impact(item, label, view = 'plan') {
  const scope = [label, segmentName(item)].filter(Boolean).join(' · ');
  const scenarios = (item.scenarios || []).filter(sc => Object.hasOwn(scenarioNames, sc.name) &&
    sc.status === 'conditional' && effects.some(([key]) => Number.isFinite(sc.metrics?.[key]?.value)));
  const sales = item.metrics?.sales_revenue_vnd;
  const enoughSales = targetFor(sales, 10);
  if (!scenarios.length && !enoughSales) return '';
  const forecast = !scenarios.length ? '<p>Chưa có đủ dữ liệu để mô phỏng khoản này. Nhờ kế toán xác nhận biểu phí và thời gian nhận tiền.</p>'
    : choiceGroup('oi-case', scenarios.map(sc => [sc.name,scenarioNames[sc.name]]),
      scenarios.find(sc => sc.name === 'base')?.name || scenarios[0].name,
      key => scenarioContent(scenarios.find(sc => sc.name === key)), 'Kịch bản phí và thời gian');
  const target = !enoughSales ? '<p>Cần doanh thu và số đơn tạo ra doanh thu của cùng một nhóm giao dịch.</p>'
    : choiceGroup('oi-target', [5,10,20].map(value => [value,'+' + value + '%']), 10, key => {
      const result = targetFor(sales, key);
      return `<p class="oi-assumption">Nếu giữ giá trị trung bình ${money(Math.round(sales.value/sales.sample_size))}/đơn</p>
        <div class="oi-target-meter" aria-hidden="true" style="--share:${sales.value / result.target}">
          <i></i><span>Đã ghi nhận</span><span>Cần bán thêm</span>
        </div>
        <div class="oi-results"><div><span>Doanh thu mục tiêu</span><b>${money(result.target)}</b></div>
          <div><span>Cần bán thêm</span><b>${money(result.extra)}</b></div>
          <div><span>Số đơn cần thêm</span><b>${result.orders} đơn</b></div></div>`;
    }, 'Mức tăng doanh thu mong muốn');
  const fees = `<section class="ow-card">
      <div class="ow-section"><h2>Thử mức phí và tốc độ mới</h2>${badge('Giả định','amber')}</div>
      <p class="ow-sub">${esc(scope)} · Giả định của Finora, chưa có báo giá từ VPBank.</p>${forecast}
    </section>`;
  const growth = `<section class="ow-card">
      <div class="ow-section"><h2>Thử mục tiêu doanh thu</h2>${badge('Tính thử')}</div>
      <p class="ow-sub">${esc(scope)}${enoughSales ? ` · ${money(sales.value)} từ ${sales.sample_size} đơn` : ''}</p>
      ${target}
      ${enoughSales ? '<p class="ow-foot">So sánh hai kỳ dài bằng nhau. Đây là mục tiêu tự đặt. Chưa đủ dữ liệu để dự báo việc đổi cách thu sẽ làm tăng số đơn.</p>' : ''}
    </section>`;
  if (view === 'growth') return growth;
  if (view === 'fees') return fees;
  return `<div class="oi-impact">${fees}${growth}</div>`;
}

export function bindImpact(root) {
  root.addEventListener('click', event => {
    const choice = event.target.closest('[data-choice]');
    if (!choice) return;
    for (const option of choice.parentElement.querySelectorAll('[data-choice]')) {
      option.setAttribute('aria-pressed', String(option === choice));
      root.querySelector('#' + option.getAttribute('aria-controls')).hidden = option !== choice;
    }
  });
}
