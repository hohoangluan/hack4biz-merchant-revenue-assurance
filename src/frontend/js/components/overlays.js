(function (Finora) {
'use strict';

const { demoCashOrders, priority } = Finora.data.demo;
const { getCase, ownsCase, state } = Finora.state.store;
const { caseAmount, money } = Finora.lib.format;
const { stepIcon, types } = Finora.config;
const { flows } = Finora.data.fixtures;
const { flowBlock } = Finora.components.caseControls;
const { $, canHover, ic, iconBox } = Finora.components.ui;

const cashRowsById = {};
function cashPanel(id) {
  const orders = demoCashOrders(state.store, id, state.cases);
  orders.forEach(o => { cashRowsById[o.id] = o; });
  const list = orders.map(o => `<li data-order="${o.id}"${ownsCase(o.id) ? ` class="has-case" data-action="case:${o.id}"` : ''}><span class="cash-pop-main"><b>${o.summary}</b><small>${[[o.date, o.time].filter(Boolean).join(' · '), o.method, o.id, o.note].filter(Boolean).map(part => `<span>${part}</span>`).join(' · ')}</small></span><span class="cash-pop-amount num">${money(o.amount)}</span></li>`).join('');
  return `<div class="cash-pop-head"><span>${types[id][0]}</span><span>${orders.length} đơn</span></div>
    <ul class="cash-pop-list" tabindex="0" aria-label="Các đơn ${types[id][0].toLowerCase()}">${list || '<li class="cash-pop-empty">Không có đơn nào.</li>'}</ul>`;
}

/* Bảng tóm tắt khi rê chuột vào một vấn đề: chỉ tóm tắt và chỉ ra đơn kẹt ở bước nào. Xử lý sâu (AI) nằm trong panel chi tiết. */
const peekEl = document.createElement('div');
peekEl.id = 'peek';
peekEl.className = 'peek';
peekEl.setAttribute('aria-hidden', 'true');
const veilEl = document.createElement('div');
veilEl.id = 'peek-veil';
veilEl.setAttribute('aria-hidden', 'true');
document.body.append(veilEl, peekEl);

let peekRow = null, peekShowTimer, peekHideTimer;

function peekHtml(c) {
  const [typeName, tone] = types[c.type];
  const trail = flows[c.id] ? `<section class="peek-sec"><h4>Trạng thái đơn</h4>${flowBlock(c)}</section>` : '';
  return `<div class="peek-head">${iconBox(c.icon, tone)}<div><strong>${c.title}</strong><small>${c.party} · ${c.id}</small></div></div>
    <div class="peek-amount"><span>${typeName}</span><strong class="num">${caseAmount(c)}</strong></div>
    <section class="peek-sec"><h4>Tóm tắt</h4><p class="peek-text">${c.description}</p></section>
    ${trail}
    <button type="button" class="btn dark" tabindex="-1" data-action="case:${c.id}">${priority(c) ? 'Xem chi tiết và để AI đề xuất' : 'Xem chi tiết'}${ic('arrow')}</button>`;
}

function roundedRect({ left: x, top: y, width: w, height: h }, r = 22) {
  return `M${x + r} ${y}H${x + w - r}A${r} ${r} 0 0 1 ${x + w} ${y + r}V${y + h - r}A${r} ${r} 0 0 1 ${x + w - r} ${y + h}H${x + r}A${r} ${r} 0 0 1 ${x} ${y + h - r}V${y + r}A${r} ${r} 0 0 1 ${x + r} ${y}Z`;
}

function placePeek(row, card) {
  const rect = row.getBoundingClientRect();
  const width = peekEl.offsetWidth, height = peekEl.offsetHeight, gap = 16, edge = 12;
  let left = card.right + gap;
  if (left + width > innerWidth - edge) left = card.left - gap - width;
  if (left < edge) left = Math.min(Math.max(edge, rect.left + 24), innerWidth - width - edge);
  const top = Math.min(Math.max(edge + 72, rect.top + rect.height / 2 - height / 2), innerHeight - height - edge);
  peekEl.style.left = `${left}px`;
  peekEl.style.top = `${Math.max(edge, top)}px`;
}

function showPeek(row) {
  const id = row.dataset.action.split(':')[1];
  if (!ownsCase(id) || $('#drawer').open) return;
  peekRow?.classList.remove('peek-active');
  for (const card of document.querySelectorAll('.card.peek-focus')) card.classList.remove('peek-focus');
  peekRow = row;
  const cardEl = row.closest('.card');
  const card = (cardEl || row).getBoundingClientRect();
  peekEl.innerHTML = peekHtml(getCase(id));
  peekEl.classList.add('on');
  placePeek(row, card);
  row.classList.add('peek-active');
  cardEl?.classList.add('peek-focus');
  // Một lớp phủ duy nhất có khoét lỗ quanh thẻ đang xem: chỉ làm mờ nền một lần, không đụng tới từng thẻ.
  veilEl.style.clipPath = `path(evenodd, 'M0 0H${innerWidth}V${innerHeight}H0Z ${roundedRect(card)}')`;
  veilEl.classList.add('on');
  document.body.classList.add('peek-on');
}

function hidePeek() {
  clearTimeout(peekShowTimer);
  peekEl.classList.remove('on');
  if (!cashActive) veilEl.classList.remove('on');
  document.body.classList.remove('peek-on');
  peekRow?.classList.remove('peek-active');
  for (const card of document.querySelectorAll('.card.peek-focus')) card.classList.remove('peek-focus');
  peekRow = null;
}

const peekTarget = target => { const el = target?.closest?.('.content [data-action^="case:"]'); return el && !el.closest('.rv-main, .rv-side-foot') ? el : null; };

const closeFilter = () => { const box = $('.rv-filter.open'); if (box) { box.classList.remove('open'); $('.rv-filter-btn', box).setAttribute('aria-expanded', 'false'); } };

function bindPeek() {
  document.addEventListener('pointerover', event => {
    if (!canHover.matches) return;
    if (peekEl.contains(event.target)) { clearTimeout(peekHideTimer); return; }
    const row = peekTarget(event.target);
    if (!row || row === peekRow) { if (row) clearTimeout(peekHideTimer); return; }
    clearTimeout(peekHideTimer);
    clearTimeout(peekShowTimer);
    peekShowTimer = setTimeout(() => requestAnimationFrame(() => showPeek(row)), peekRow ? 0 : 140);
  });
  document.addEventListener('pointerout', event => {
    if (!canHover.matches) return;
    const leaving = peekTarget(event.target) || (peekEl.contains(event.target) ? peekEl : null);
    if (!leaving || leaving.contains(event.relatedTarget) || peekEl.contains(event.relatedTarget) || peekTarget(event.relatedTarget) === leaving) return;
    clearTimeout(peekShowTimer);
    clearTimeout(peekHideTimer);
    peekHideTimer = setTimeout(hidePeek, 120);
  });

  document.addEventListener('click', event => { if (!event.target.closest('.rv-filter')) closeFilter(); });
  document.addEventListener('keydown', event => { if (event.key === 'Escape') { hidePeek(); closeFilter(); } });
  document.addEventListener('click', event => { if (event.target.closest('[data-action]')) hidePeek(); }, true);
  window.addEventListener('scroll', hidePeek, { passive: true });
  window.addEventListener('hashchange', hidePeek);
}

// Bảng danh sách đơn của thẻ tiền: bật ngay cạnh thẻ đang rê chuột, dùng chung lớp mờ khoét lỗ với bảng xem nhanh.
const cashPopEl = document.createElement('div');
cashPopEl.id = 'cash-pop';
cashPopEl.className = 'cash-pop';
cashPopEl.setAttribute('role', 'region');
cashPopEl.setAttribute('aria-label', 'Danh sách đơn trong nhóm');
document.body.append(cashPopEl);
let cashTimer, cashActive = null;
function placeCash(rect) {
  const width = cashPopEl.offsetWidth, height = cashPopEl.offsetHeight, gap = 16, edge = 12;
  let left = rect.right + gap;
  let top = Math.min(Math.max(edge + 72, rect.top + rect.height / 2 - height / 2), innerHeight - height - edge);
  if (left + width > innerWidth - edge) left = rect.left - gap - width;
  if (left < edge) {
    left = Math.min(Math.max(edge, rect.left), innerWidth - width - edge);
    top = Math.min(rect.bottom + gap, innerHeight - height - edge);
  }
  cashPopEl.style.left = `${left}px`;
  cashPopEl.style.top = `${Math.max(edge, top)}px`;
}
function openCash(item) {
  clearTimeout(cashTimer);
  if (cashActive === item) return;
  hidePeek();
  cashActive?.classList.remove('is-open');
  cashActive = item;
  const id = item.dataset.cash;
  cashPopEl.className = `cash-pop ${id}`;
  cashPopEl.innerHTML = cashPanel(id);
  const rect = item.getBoundingClientRect();
  placeCash(rect);
  cashPopEl.classList.add('on');
  item.classList.add('is-open');
  veilEl.style.clipPath = `path(evenodd, 'M0 0H${innerWidth}V${innerHeight}H0Z ${roundedRect(rect, 16)}')`;
  veilEl.classList.add('on');
}
function closeCash(delay = 220) {
  clearTimeout(cashTimer);
  cashTimer = setTimeout(() => {
    if (!cashActive) return;
    hideCashPeek();
    cashPopEl.classList.remove('on');
    veilEl.classList.remove('on');
    cashActive.classList.remove('is-open');
    cashActive = null;
  }, delay);
}
const inCash = node => node?.closest?.('.cash-item[data-cash], #cash-pop, #peek.on');

// Rê chuột vào một đơn có vấn đề trong bảng: bật bảng trạng thái đơn (cùng bảng xem nhanh) ngay cạnh bảng danh sách.
// Đơn bình thường không có gì để xem thêm nên không bật.
let cashPeekTimer;
function hideCashPeek() {
  clearTimeout(cashPeekTimer);
  if (!peekRow || !cashPopEl.contains(peekRow)) return;
  peekEl.classList.remove('on');
  peekRow.classList.remove('peek-active');
  peekRow = null;
}
// Bảng trạng thái cho đơn bình thường (không có vấn đề): các bước đều xong, không có nút xử lý.
const methodIcons = { 'Thu hộ COD': 'truck', 'Thẻ': 'card', 'QR cổng': 'card', 'Ví điện tử': 'wallet', 'Tiền mặt': 'wallet', 'Chuyển khoản': 'bank' };
const normalSteps = {
  'Thu hộ COD': ['Giao hàng và thu tiền', 'Đơn vị vận chuyển nộp lại tiền', 'Tiền về tài khoản'],
  'Tiền mặt': ['Thu tiền tại quầy', 'Kiểm đếm cuối ngày', 'Ghi vào sổ'],
  'Chuyển khoản': ['Khách chuyển khoản', 'Khớp nội dung với đơn', 'Tiền về tài khoản'],
};
function normalPeekHtml(o) {
  const steps = normalSteps[o.method] || ['Khách thanh toán', 'Cổng, sàn quyết toán cho cửa hàng', 'Tiền về tài khoản'];
  const notes = [`${o.date} · ${o.time} · ${o.method}`, 'Đã đối soát đủ, không chênh lệch', 'Đã khớp dữ liệu chốt 02/12'];
  const trail = steps.map((label, i) => `<li class="ok"><span class="step-dot">${ic(stepIcon.ok)}</span><span><b>${label}</b><small>${notes[i]}</small></span></li>`).join('');
  return `<div class="peek-head">${iconBox(methodIcons[o.method] || 'orders', 'good')}<div><strong>${o.summary}</strong><small>${o.method} · ${o.id}</small></div></div>
    <div class="peek-amount"><span>Đã nhận</span><strong class="num">${money(o.amount)}</strong></div>
    <section class="peek-sec"><h4>Tóm tắt</h4><p class="peek-text">Khách thanh toán ngày ${o.date} lúc ${o.time} qua ${o.method.toLowerCase()}. Tiền đã về tài khoản theo dữ liệu chốt.</p></section>
    <section class="peek-sec"><h4>Trạng thái đơn</h4><p class="peek-order">Đã thanh toán, tiền đã về đủ</p><ol class="peek-trail">${trail}</ol>
    <p class="peek-stuck calm">${ic('check')}<span>Không có vấn đề. Tiền đã về đủ.</span></p></section>`;
}
function showCashPeek(li) {
  const id = li.dataset.order;
  const isCase = ownsCase(id);
  if ((!isCase && !cashRowsById[id]) || $('#drawer').open) return;
  peekRow?.classList.remove('peek-active');
  peekRow = li;
  peekEl.innerHTML = isCase ? peekHtml(getCase(id)) : normalPeekHtml(cashRowsById[id]);
  peekEl.classList.add('on');
  li.classList.add('peek-active');
  const pop = cashPopEl.getBoundingClientRect(), row = li.getBoundingClientRect();
  const width = peekEl.offsetWidth, height = peekEl.offsetHeight, gap = 12, edge = 12;
  let left = pop.right + gap;
  if (left + width > innerWidth - edge) left = pop.left - gap - width;
  left = Math.max(edge, left);
  const top = Math.min(Math.max(edge + 72, row.top + row.height / 2 - height / 2), innerHeight - height - edge);
  peekEl.style.left = `${left}px`;
  peekEl.style.top = `${Math.max(edge, top)}px`;
}
const caseRow = node => node?.closest?.('#cash-pop li[data-order]');

function bindCash() {
  document.addEventListener('pointerover', event => {
    if (!canHover.matches) return;
    const item = event.target.closest?.('.cash-item[data-cash]');
    if (item) { hideCashPeek(); openCash(item); return; }
    if (!inCash(event.target)) return;
    clearTimeout(cashTimer);
    const row = caseRow(event.target);
    if (row && row !== peekRow) { clearTimeout(cashPeekTimer); cashPeekTimer = setTimeout(() => showCashPeek(row), peekRow ? 0 : 120); }
    else if (!row && !event.target.closest('#peek')) { clearTimeout(cashPeekTimer); cashPeekTimer = setTimeout(hideCashPeek, 120); }
  });
  document.addEventListener('pointerout', event => {
    if (!canHover.matches || !inCash(event.target) || inCash(event.relatedTarget)) return;
    closeCash();
  });
  document.addEventListener('focusin', event => {
    const item = event.target.closest?.('.cash-item[data-cash]');
    if (item && canHover.matches) openCash(item);
    else if (inCash(event.target)) clearTimeout(cashTimer);
  });
  document.addEventListener('focusout', event => { if (inCash(event.target) && !inCash(event.relatedTarget)) closeCash(0); });
  document.addEventListener('keydown', event => { if (event.key === 'Escape') closeCash(0); });
  document.addEventListener('click', event => { if (event.target.closest('.cash-item[data-cash], #cash-pop [data-action], #peek [data-action]')) closeCash(0); }, true);
  window.addEventListener('scroll', () => closeCash(0), { passive: true });
  window.addEventListener('hashchange', () => closeCash(0));
}

Finora.components.overlays = { bindPeek, bindCash };
})(window.Finora);
