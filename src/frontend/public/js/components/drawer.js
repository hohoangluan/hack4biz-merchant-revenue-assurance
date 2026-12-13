(function (Finora) {
'use strict';

const { $, btn, compactCase, ic, linkBtn, pill } = Finora.components.ui;
const { countPriority, log, reportState, shop, shopCases, state, storeName } = Finora.state.store;
const { branchCopy, flow } = Finora.components.cashFlow;
const { esc, fraction, money } = Finora.lib.format;
const { people, types } = Finora.config;
const { outcomeSamples, release } = Finora.data.fixtures;
const { eligibleExample, planStatus } = Finora.state.scenario;

function drawerFrame(title, subtitle, body, actions = '', label = '') {
  return `<header class="drawer-head"><div>${label}<h2 id="drawer-title">${title}</h2><p class="muted small">${subtitle}</p></div><button type="button" class="icon-btn" data-action="close" aria-label="Đóng">${ic('close')}</button></header><div class="drawer-body">${body}</div>${actions ? `<footer class="drawer-actions">${actions}</footer>` : ''}`;
}

function timeline(entries) {
  return `<ol class="timeline">${entries.map(([time, label, note, icon = 'check']) => `<li><span class="step">${ic(icon)}</span><div><b>${label}</b><small>${note}</small></div><span class="stamp">${time}</span></li>`).join('')}</ol>`;
}


function basicPanel(title, subtitle, body, actions = '') {
  return drawerFrame(title, subtitle, body, actions);
}


function renderPanel(type, key) {
  const s = shop();
  switch (type) {
    case 'flow': return basicPanel('Dòng tiền theo trạng thái', storeName(), flow(s));
    case 'channel': {
      const [name, sales, fees] = s.channels[key];
      return basicPanel(name, 'Ảnh dữ liệu chốt 02/12/2026', `<div class="drawer-box"><div class="metric-line"><span>Giá trị giao dịch</span><b class="num">${money(sales)}</b></div><div class="metric-line"><span>Phí ghi nhận</span><b class="num">${money(fees)}</b></div><div class="metric-line"><span>Phí hiệu dụng</span><b class="num">${fraction(fees / sales * 100, 2)}%</b></div></div>`, linkBtn('Xem phí theo kênh', 'go:optimize'));
    }
    case 'metric': {
      const [label, tone] = types[key];
      const entries = shopCases().filter(c => c.type === key);
      const descriptions = { loss: 'Các khoản đã xác nhận mất được hiển thị riêng với khoản đang thiếu.', unknown: 'Các khoản thiếu dữ liệu được giữ riêng cho đến khi có đủ căn cứ.', books: 'Sai lệch ghi sổ được theo dõi riêng với trạng thái tiền.', refund: 'Khoản thuộc về khách được hiển thị riêng với số tiền phải nhận của cửa hàng.' };
      const total = typeof s[key] === 'number' ? money(s[key]) : key === 'unknown' && entries.length ? 'Chưa rõ số tiền' : entries.length ? `${entries.length} ca` : 'Chưa có ca trong mẫu';
      return basicPanel(label, storeName(), `<div class="drawer-box"><div class="inline">${pill(label, tone)}<strong class="num">${total}</strong></div><p class="result-text">${branchCopy[key] || descriptions[key]}</p></div>
        ${entries.length ? `<section class="drawer-box"><h3>Các ca liên quan</h3>${entries.map(c => compactCase(c, true)).join('')}</section>` : `<p class="callout">${key === 'received' ? 'Tổng tiền đã về và gắn được vào đơn theo ảnh dữ liệu chốt.' : 'Ảnh chốt demo không có ca thuộc nhóm này.'}</p>`}`, linkBtn('Tra cứu đơn', 'panel:orders'));
    }
    case 'orders': {
      const filter = Object.entries(moneyStates).map(([id, [label]]) => `<option value="${id}" ${id === orderQuery.state ? 'selected' : ''}>${label}</option>`).join('');
      return basicPanel('Tra cứu đơn', storeName(), `<div class="drawer-box"><label for="order-query">Mã đơn, sản phẩm, phương thức hoặc mã ca</label><label class="searchbox" aria-label="Tìm trong toàn bộ đơn">${ic('search')}<input type="search" id="order-query" value="${esc(orderQuery.q)}" placeholder="Ví dụ ORD-02186"></label><label for="order-state">Trạng thái tiền</label><select id="order-state"><option value="">Tất cả đơn</option><option value="case" ${orderQuery.state === 'case' ? 'selected' : ''}>Có ca cần xử lý</option>${filter}</select><p class="result-text" id="order-total">Toàn bộ ${shop().orderCount ?? ''} đơn trong dữ liệu đã đối soát.</p></div><div class="drawer-box" id="order-rows" aria-live="polite"><p class="empty">Đang tải…</p></div><div class="inline" id="order-pager"></div>`);
    }
    case 'data': return basicPanel('Nguồn dữ liệu', storeName(), `<div class="drawer-box"><h3>Ảnh dữ liệu đã đối soát</h3><div class="metric-line"><span>Kỳ giao dịch</span><b>01/09 – 02/12/2026</b></div><div class="metric-line"><span>Chốt đối soát</span><b>${release.asOf ? release.asOf.split('-').reverse().join('/') : '02/12/2026'}</b></div><div class="metric-line"><span>Phiên bản engine</span><b>${release.engineVersion || 'Chưa có'}</b></div><div class="metric-line"><span>Mã release</span><b class="num">${s.releaseId || 'Chưa có'}</b></div></div><section class="drawer-box"><h3>Các nguồn đã đối chiếu</h3>${['Đơn hàng', 'Giao dịch thanh toán', 'Bảng kê quyết toán', 'Sao kê ngân hàng', 'Sổ kế toán'].map(value => `<div class="metric-line"><span>${value}</span>${pill('Bộ dữ liệu BTC', 'info')}</div>`).join('')}</section><p class="callout">Số tiền, mã ca và ngày đến hạn lấy từ engine đối soát. Các ca chưa đủ dữ liệu hiện trạng thái Chưa xác định. Ca theo dõi sau ảnh chốt vẫn dùng chứng từ kết quả demo.</p>`, btn('Chạy đối soát demo', 'panel:run', 'spark', 'primary') + btn('Mô phỏng AI gián đoạn', 'degraded', 'warning'));
    case 'audit': {
      const entries = state.audit.filter(entry => entry.shop === state.store);
      return basicPanel('Nhật ký kiểm soát', storeName(), entries.length ? `<section class="drawer-box">${timeline(entries.map(entry => [entry.at, entry.message, `${entry.actor}${entry.reference ? ` · ${entry.reference}` : ''}`, 'audit']))}</section>` : '<p class="empty">Thao tác xác minh, duyệt và theo dõi sẽ xuất hiện ở đây.</p>');
    }
    case 'role': return basicPanel('Danh tính demo', storeName(), `<div class="drawer-box"><h3>Chọn người đang thao tác</h3>${Object.entries(people).filter(([id]) => Finora.demoPrincipals.some(person => person.account_id === Finora.identity.ids[id])).map(([id, [name, role, initials]]) => `<button type="button" class="row" data-action="role:${id}"><span class="avatar">${initials}</span><span class="row-copy"><strong>${name}</strong><small>${role}</small></span>${id === state.role ? pill('Đang dùng', 'info') : ic('chev')}</button>`).join('')}</div><div class="callout">Mỗi lượt duyệt trong bản mẫu được ghi theo danh tính được giao. Kế toán duyệt hồ sơ liên quan đến sổ trước, chủ cửa hàng duyệt tiếp.</div>`);
    case 'run': return runPanel();
    case 'assumptions': return basicPanel('Giả định mô phỏng', storeName(), `<section class="drawer-box"><h3>Phạm vi mô phỏng</h3><p class="small muted">Chuyển một phần giao dịch đủ điều kiện từ ${s.expensive} sang QR. Doanh số giữ nguyên. Phí lấy theo tỷ lệ trên mẫu hiện tại. Thời gian tiền về, phụ phí trong phương án nhận sớm và trần tỷ trọng là giả định demo.</p></section><div class="callout">Kết quả mô phỏng sẽ được so lại với dữ liệu triển khai khi có ảnh chốt mới.</div>`);
    case 'vpbank': {
      const [current, sales, fees, days] = s.channels[0];
      return basicPanel(s.provider, 'Phương án đối chiếu dịch vụ', `<section class="drawer-box"><h3>So với kênh hiện tại</h3><table class="comparison"><thead><tr><th>Tiêu chí</th><th>${current}</th><th>VPBank</th></tr></thead><tbody><tr><td>Phí hiệu dụng</td><td>${fraction(fees / sales * 100, 2)}%</td><td>Chưa có báo giá</td></tr><tr><td>Tiền về</td><td>${days} ngày (demo)</td><td>Chưa có SLA</td></tr></tbody></table></section><p class="callout">Kiểm tra liệu báo giá thấp hơn phí hiện tại, thời gian tiền về phù hợp và dịch vụ hỗ trợ gắn thanh toán theo mã đơn.</p>`);
    }
    case 'plan': {
      const plan = state.goals[state.store];
      if (!plan) return basicPanel('Kế hoạch cải thiện', storeName(), '<p class="empty">Chưa có kế hoạch đã lưu.</p>');
      const evaluated = plan.status === 'evaluated';
      const sample = outcomeSamples[state.store];
      const next = plan.status === 'saved' ? btn('Đánh dấu đã triển khai demo', 'start-tracking', 'check', 'primary') : !evaluated && eligibleExample(plan) ? btn('Nạp ảnh kết quả demo', 'evaluate-plan', 'data', 'primary') : '';
      const observation = evaluated ? `<section class="drawer-box"><h3>Ảnh kết quả mô phỏng</h3><div class="metric-line"><span>Phí theo mốc đã lưu</span><b class="num">${money(plan.baselineFee)}</b></div><div class="metric-line"><span>Phí trong ảnh kết quả</span><b class="num">${money(sample.fees)}</b></div><div class="metric-line"><span>Thời gian nhận trong ảnh kết quả</span><b>${sample.days} ngày</b></div></section>` : `<p class="callout">${eligibleExample(plan) ? 'Có ảnh kết quả demo cho kịch bản giảm phí và chuyển 20%.' : 'Khi có dữ liệu phù hợp sau triển khai, Finora sẽ so với mốc đã lưu.'}</p>`;
      return basicPanel('Kế hoạch cải thiện', storeName(), `<section class="drawer-box"><div class="metric-line"><span>Mục tiêu</span><b>${plan.goal === 'fees' ? 'Giảm phí' : 'Nhận tiền sớm'}</b></div><div class="metric-line"><span>Tỷ trọng chuyển</span><b>${plan.share}%</b></div><div class="metric-line"><span>Chi phí có thể giảm</span><b class="num">${money(plan.saving)}</b></div><div class="metric-line"><span>Trạng thái</span>${pill(planStatus(plan), 'info')}</div><div class="metric-line"><span>Hiệu quả quan sát</span>${pill(evaluated ? 'Có ảnh kết quả demo' : 'Chưa đo được', evaluated ? 'good' : 'neutral')}</div></section>${observation}`, next);
    }
    case 'consent': {
      const active = state.consent[state.store];
      return basicPanel('Quản lý đồng ý', storeName(), `<section class="drawer-box"><h3>Mục đích sử dụng</h3><p class="result-text">Ghi nhận lựa chọn dùng doanh thu đã xác minh để xem phương án dịch vụ tài chính phù hợp.</p><div class="metric-line"><span>Trạng thái</span>${pill(active ? 'Đã đồng ý trong demo' : 'Chưa đồng ý', active ? 'good' : 'neutral')}</div></section><p class="callout">Bản mẫu ghi nhận và cho phép thu hồi lựa chọn theo mục đích. Thao tác lưu vào nhật ký demo.</p>`, btn(active ? 'Thu hồi đồng ý' : 'Đồng ý cho mục đích này', 'toggle-consent', 'shield', active ? '' : 'primary'));
    }
  }
}

const runSteps = ['Nạp ảnh dữ liệu demo', 'Đối chiếu tiền theo chứng từ', 'Kiểm tra khoản còn mơ hồ', 'Tổng hợp việc cần xem'];
// Tra cứu toàn bộ đơn qua backend API (phân trang ở server).
const moneyStates = {
  received: ['Đã nhận', 'good'], in_transit: ['Đang về', 'info'], short: ['Đang thiếu', 'warn'],
  excess: ['Thừa tiền của khách', 'danger'], realized_loss: ['Đã mất', 'danger'], misallocated: ['Gắn nhầm đơn', 'warn'],
  unapplied: ['Chưa gắn vào đơn', 'warn'], no_capture: ['Chưa thu tiền', 'neutral'], unknown: ['Chưa xác định', 'neutral'],
};
const orderQuery = { q: '', state: '', page: 1 };
let orderRequest = 0;

function orderRow(o) {
  const [label, tone] = moneyStates[o.moneyState] || [o.moneyState, 'neutral'];
  const copy = `<span class="row-copy"><strong>${esc(o.id)} · ${esc(o.summary)}</strong><small>${esc(o.date)} ${esc(o.time)} · ${esc(o.method)}</small><small>Phải nhận sau phí: ${Number.isSafeInteger(o.contractual_net_vnd) ? money(o.contractual_net_vnd) : 'Chưa có số liệu'} · Dự kiến: ${o.expected_payout_date ? esc(o.expected_payout_date.slice(0,10).split('-').reverse().join('/')) : 'Chưa có ngày'}</small></span><span class="row-meta"><span class="row-amount num">${money(o.payable)}</span>${pill(label, tone)}</span>`;
  return o.caseId ? `<button type="button" class="row" data-action="case:${esc(o.caseId)}">${copy}${ic('chev')}</button>` : `<div class="row static">${copy}</div>`;
}

async function loadOrders(patch = {}) {
  Object.assign(orderQuery, patch);
  const ticket = ++orderRequest;
  const rows = $('#order-rows');
  if (!rows) return;
  try {
    const page = await Finora.api.orders(state.store, { ...orderQuery, size: 20 });
    if (ticket !== orderRequest || !$('#order-rows')) return;
    orderQuery.page = page.page;
    $('#order-total').textContent = `${page.total} đơn phù hợp · trang ${page.page}/${page.pages}`;
    $('#order-rows').innerHTML = page.rows.map(orderRow).join('') || '<p class="empty">Không có đơn phù hợp với tìm kiếm.</p>';
    $('#order-pager').innerHTML = page.pages > 1 ? `${page.page > 1 ? btn('Trang trước', `orders-page:${page.page - 1}`, 'chev') : ''}${page.page < page.pages ? btn('Trang sau', `orders-page:${page.page + 1}`, 'chev') : ''}` : '';
  } catch (error) {
    if (ticket === orderRequest && $('#order-rows')) $('#order-rows').innerHTML = `<p class="callout" role="alert">Không tải được danh sách đơn: ${esc(error.message)}</p>`;
  }
}

function runPanel() {
  const step = state.progress;
  const complete = step === runSteps.length;
  const body = `<div class="drawer-box"><h3>${complete ? 'Đã đối soát ảnh dữ liệu demo' : 'Tiến trình đối soát'}</h3><div class="progress" role="progressbar" aria-label="Tiến độ đối soát" aria-valuenow="${step || 0}" aria-valuemax="${runSteps.length}"><i style="width:${(step || 0) / runSteps.length * 100}%"></i></div>
    ${runSteps.map((label, index) => `<div class="metric-line"><span>${label}</span>${index === 2 && state.degraded && step > index ? pill('Chờ xác minh thủ công', 'warn') : pill(index < step ? 'Hoàn tất' : index === step ? 'Đang chạy' : 'Đang chờ', index < step ? 'good' : 'neutral')}</div>`).join('')}</div>${complete ? `<p class="callout">${state.degraded ? 'AI tạm gián đoạn trong demo. Kết quả đã có chứng từ vẫn hiển thị. Khoản mơ hồ chờ người dùng xác minh.' : `${countPriority()} việc cần xem. Bạn có thể mở từng ca từ màn Xử lý.`}</p>` : ''}`;
  return basicPanel('Chạy đối soát', storeName(), body, complete ? btn('Xem việc cần xử lý', 'go:recovery', 'arrow', 'primary') : btn('Hủy đối soát', 'close'));
}

let initiator = null;
let runTimer;
function openPanel(type, key = '', refresh = false) {
  const drawer = $('#drawer');
  const wasOpen = drawer.open;
  if (!wasOpen) initiator = document.activeElement;
  state.dialog = { type, key };
  reportState(refresh ? 'panel-refresh' : 'panel-open');
  const selectedControl = drawer.contains(document.activeElement) ? document.activeElement.dataset.action : '';
  drawer.innerHTML = renderPanel(type, key);
  if (!wasOpen) drawer.showModal();
  if (type === 'orders') loadOrders();
  const matchingControl = refresh && type === 'run' && selectedControl ? [...drawer.querySelectorAll('[data-action]')].find(control => control.dataset.action === selectedControl) : null;
  (matchingControl || $('[data-action="close"]', drawer)).focus();
}

function closePanel() {
  const drawer = $('#drawer');
  if (drawer.open) drawer.close();
}

function beginRun(degraded = false) {
  if (state.progress !== null) clearInterval(runTimer);
  state.progress = 0;
  state.degraded = degraded;
  openPanel('run');
  const delay = matchMedia('(prefers-reduced-motion: reduce)').matches ? 130 : 420;
  runTimer = setInterval(() => {
    state.progress++;
    if (state.progress === runSteps.length) {
      clearInterval(runTimer);
      log(degraded ? 'Đã đối soát với xác minh thủ công (demo)' : 'Đã đối soát ảnh dữ liệu demo', '', 'Finora');
    }
    openPanel('run', '', true);
  }, delay);
}


function bindDrawer() {
  $('#drawer').addEventListener('close', () => {
    if ($('#drawer').open) return;
    if (state.dialog?.type === 'run') clearInterval(runTimer);
    state.progress = null;
    state.dialog = null;
    reportState('panel-close');
    if (!initiator) return;
    const key = initiator.dataset.action;
    const fallback = key ? [...document.querySelectorAll('.shell [data-action]')].find(button => button.dataset.action === key) : null;
    const target = initiator.isConnected ? initiator : fallback || $('#content');
    target.focus({ preventScroll: true });
    initiator = null;
  });
}

Finora.components.drawer = { loadOrders, moneyStates, openPanel, closePanel, beginRun, bindDrawer };
})(window.Finora);
