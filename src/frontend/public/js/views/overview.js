(function (Finora) {
'use strict';

const { priority, totalDue } = Finora.data.demo;
const { people, types } = Finora.config;
const { fraction, money } = Finora.lib.format;
const { btn, compactCase, ic, iconBox, linkBtn } = Finora.components.ui;
const { cashNotes, channelColors } = Finora.data.fixtures;
const { countPriority, shop, shopCases, state } = Finora.state.store;

function cashSummary(s) {
  const total = totalDue(s);
  const ids = ['received', 'transit', 'short'];
  const summary = ids.map(id => `${types[id][0]} ${fraction(s[id] / total * 100)}%`).join(', ');
  const items = ids.map(id => `<button type="button" class="cash-item ${id}" data-action="metric:${id}" data-cash="${id}"><span class="cash-name"><i aria-hidden="true"></i>${types[id][0]}${ic('chev')}</span><strong class="num">${money(s[id])}</strong><small>${fraction(s[id] / total * 100)}% · ${cashNotes[id]}</small></button>`).join('');
  const refund = s.refund ? `<button type="button" class="refund-alert" data-action="metric:refund">${ic('refund')}<span><strong>Phải hoàn khách ${money(s.refund)}</strong><small>Tiền của khách, nên xử lý trước các khoản khác</small></span>${ic('chev')}</button>` : '';
  return `<section class="card hero-cash" aria-labelledby="balance-label">
    <div class="panel-head"><div><h2 id="balance-label">Tổng tiền phải nhận sau phí</h2><small>Gồm tiền đã về, đang về và đang thiếu</small></div><span class="as-of">Chốt 02/12/2026</span></div>
    <strong class="hero-amount num">${money(total)}</strong>
    <span class="cash-track" role="img" aria-label="${summary}">${ids.map(id => `<span class="${id}" style="--ratio:${s[id] / total}"></span>`).join('')}</span>
    <div class="cash-items">${items}</div>
    ${refund}
    <button type="button" class="text-btn flow-link" data-action="panel:flow">Xem dòng tiền đối soát${ic('arrow')}</button>
  </section>`;
}

function aiSummary() {
  const pending = shopCases().filter(c => c.type === 'short' && priority(c));
  const amount = pending.reduce((total, item) => total + item.amount, 0);
  const top = [...pending].sort((a, b) => b.amount - a.amount)[0];
  return `<section class="card action-card ${pending.length ? '' : 'calm'}" aria-labelledby="action-title"><h2 id="action-title">${pending.length ? 'Cần xử lý ngay' : 'Không có khoản thiếu cần xử lý'}</h2>
    <strong class="action-amount num">${money(amount)}</strong>
    <p>${pending.length ? `${pending.length} khoản tiền đang thiếu cần kiểm tra.` : 'Kỳ này không còn khoản tiền thiếu nào.'}</p>
    ${top ? `<button type="button" class="action-top" data-action="case:${top.id}"><span><small>Lớn nhất</small><strong>${top.title}</strong></span><b class="num">${money(top.amount)}</b>${ic('chev')}</button>` : ''}
    <div class="action-foot"><button type="button" class="btn dark" data-action="go:recovery">${ic('spark')}Xem đề xuất xử lý</button><small>Finora chỉ đề xuất. Bạn duyệt trước khi thực hiện.</small></div>
  </section>`;
}

function channelChart(s) {
  const total = s.channels.reduce((sum, row) => sum + row[1], 0);
  let offset = 0;
  const channels = s.channels.map(([name, sales], index) => ({ name, sales, index })).sort((a, b) => b.sales - a.sales).map((channel, rank) => {
    const percent = channel.sales / total * 100;
    const position = offset;
    offset += percent;
    return { ...channel, percent, position, color: channelColors[rank] };
  });
  const slices = channels.map(({ index, percent, position, color }) => `<circle class="donut-slice" cx="110" cy="110" r="86" pathLength="100" stroke="${color}" stroke-dasharray="${Math.max(0, percent - .65)} 100" stroke-dashoffset="${-position}" data-chart-index="${index}" data-action="channel:${index}"></circle>`).join('');
  const maxShare = Math.max(...channels.map(c => c.percent));
  const legend = channels.map(({ name, sales, index, percent, color }) => `<button type="button" class="channel-legend-row" style="--channel-color:${color}" data-chart-index="${index}" data-action="channel:${index}"><span class="legend-name"><i aria-hidden="true"></i>${name}</span><span class="legend-bar" aria-hidden="true"><b style="width:${percent / maxShare * 100}%"></b></span><strong class="num">${money(sales)}</strong><span class="legend-share num">${fraction(percent)}%</span></button>`).join('');
  return `<section class="card channel-card" aria-labelledby="channel-label"><div class="panel-head"><div><h2 id="channel-label">Giao dịch theo kênh</h2><small>Mỗi kênh chiếm bao nhiêu trong tổng giao dịch của kỳ</small></div>${linkBtn('Xem phí theo kênh', 'go:optimize')}</div>
    <div class="channel-breakdown" data-total="${total}"><div class="donut"><svg viewBox="0 0 220 220" aria-hidden="true"><circle class="donut-track" cx="110" cy="110" r="86"></circle>${slices}</svg><div class="donut-label"><span>Tổng giao dịch</span><strong class="num">${money(total)}</strong></div></div><div class="channel-legend" aria-label="Giá trị và tỷ trọng theo kênh">${legend}</div></div>
  </section>`;
}

function activityList() {
  const entries = shopCases().filter(priority).slice(0, 4);
  return `<section class="card activity-card"><div class="panel-head"><div class="inline"><h2>Việc cần xử lý</h2><span class="count">${countPriority()}</span></div>${linkBtn('Xem tất cả', 'go:recovery')}</div>
    <div class="priority-list">${entries.map(c => compactCase(c, true)).join('') || '<p class="empty">Không có hoạt động cần xử lý.</p>'}</div>
  </section>`;
}

const paymentCopy = { transit: 'Còn trong hạn', short: 'Quá hạn, đang thiếu tiền' };
function paymentStatus(s) {
  const transit = state.paymentStatus === 'transit';
  const shortCases = shopCases().filter(c => c.type === 'short');
  const rows = transit ? s.waits.map(([id, label, amount, iso]) => `<button type="button" class="row payment-row" data-action="case:${id}">${iconBox('calendar', 'good')}<span class="row-copy"><strong>${label}</strong><small>Dự kiến <time datetime="${iso}">${iso.split('-').reverse().join('/')}</time></small></span><span class="row-amount num">${money(amount)}</span>${ic('chev')}</button>`).join('') : shortCases.map(c => compactCase(c, true)).join('');
  return `<div class="payment-rows">${rows || '<p class="empty">Không có khoản nào trong kỳ.</p>'}</div>`;
}

function incomingPayments(s) {
  const toggles = [['transit', 'Đang về', 'clock'], ['short', 'Đang thiếu', 'warning']].map(([id, label, icon]) => `<button type="button" class="payment-tab ${id}" data-action="payment-status:${id}" aria-pressed="${id === state.paymentStatus}" aria-controls="payment-status" aria-label="${label}" data-label="${label}">${ic(icon)}</button>`).join('');
  return `<section class="card panel-pad incoming-card"><div class="panel-head"><div><h2>Theo dõi dòng tiền</h2><small id="payment-sub">${paymentCopy[state.paymentStatus]}</small></div><div class="payment-tabs" role="group" aria-label="Trạng thái dòng tiền">${toggles}</div></div>
    <div id="payment-status" aria-live="polite">${paymentStatus(s)}</div>
  </section>`;
}

function overview() {
  const s = shop();
  const [name] = people[state.role];
  return `<div class="overview-head"><div><h1>Xin chào, ${name}</h1><p>${shop().name} · Dữ liệu chốt ngày 02/12/2026</p></div>${btn('Chạy đối soát', 'panel:run', 'spark', 'run-reconcile')}</div>
    <div class="bento">
      ${cashSummary(s)}
      ${aiSummary()}
      ${activityList()}
      ${incomingPayments(s)}
      ${channelChart(s)}
    </div>`;
}

Finora.views.overview = { paymentCopy, paymentStatus, overview };
})(window.Finora);
