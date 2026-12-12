(function (Finora) {
'use strict';

const { log, state } = Finora.state.store;
const { $, btn, head, ic, pill, toast } = Finora.components.ui;
const { esc, fraction, money } = Finora.lib.format;
const { accessNames, groupStores, initials } = Finora.lib.stores;

const businessTypes = { company: 'Công ty', household: 'Hộ kinh doanh' };
const sizeBands = { micro: 'Siêu nhỏ', small: 'Nhỏ', medium: 'Vừa' };
const channelNames = { POS: 'Tại quầy (POS)', WEB: 'Website', GRAB: 'GrabFood', SFOOD: 'ShopeeFood', SHOPEE: 'Shopee', TIKTOK: 'TikTok Shop', LAZADA: 'Lazada' };
const railNames = { CASH: 'Tiền mặt', VIETQR: 'VietQR', MOMO: 'Ví MoMo', ZALOPAY: 'Ví ZaloPay', VNPAY: 'QR cổng VNPAY', CARD_DOM: 'Thẻ nội địa', CARD_INT: 'Thẻ quốc tế', TRANSFER: 'Chuyển khoản', COD: 'COD', SHOPEE: 'Shopee', TIKTOK: 'TikTok Shop', LAZADA: 'Lazada', GRAB: 'GrabFood', SFOOD: 'ShopeeFood' };

const view = { account: null, record: null, editing: false, ticket: 0 };

const selected = () => state.profileStore || state.store;
const day = iso => iso ? iso.split('-').reverse().join('/') : 'Chưa có';
const percent = bps => `${fraction(bps / 100, 2)}%`;
const value = v => v === null || v === undefined || v === '' ? 'Chưa có' : esc(v);
const badge = (name, size = '') => `<span class="store-badge ${size}" aria-hidden="true">${esc(initials(name))}</span>`;

const fields = rows => `<dl class="profile-fields">${rows.map(([name, text]) => `<div><dt>${name}</dt><dd>${text}</dd></div>`).join('')}</dl>`;
const section = (title, body, action = '', wide = false) => `<section class="card panel-pad profile-section ${wide ? 'wide' : ''}"><div class="panel-head"><h2>${title}</h2>${action}</div>${body}</section>`;

function fee(c) {
  const parts = [];
  if (c.percentBps) parts.push(percent(c.percentBps));
  if (c.fixedFee) parts.push(`${money(c.fixedFee)}/giao dịch`);
  if (c.commissionBps) parts.push(`hoa hồng ${percent(c.commissionBps)}`);
  if (c.paymentFeeBps) parts.push(`phí thanh toán ${percent(c.paymentFeeBps)}`);
  if (c.withholdingBps) parts.push(`khấu trừ mô phỏng ${percent(c.withholdingBps)}`);
  return parts.join(' + ') || 'Miễn phí';
}

function contracts(rows) {
  if (!rows.length) return '<p class="empty">Chưa có hợp đồng đang hiệu lực.</p>';
  const body = rows.map(c => {
    const provider = [c.rail, c.method].includes(c.provider) || c.provider === 'BANK_TRANSFER' ? '' : `<small>${esc(c.provider)}</small>`;
    return `<tr><th scope="row">${esc(railNames[c.rail] || c.rail)}${provider}</th><td>${fee(c)}</td><td>${c.slaDays ? `${c.slaDays} ngày làm việc` : 'Trong ngày'}</td><td>${c.cutoffHour < 24 ? `${c.cutoffHour}:00` : '—'}</td><td>${day(c.from)}</td></tr>`;
  }).join('');
  return `<div class="profile-table"><table class="comparison"><thead><tr><th scope="col">Phương thức</th><th scope="col">Phí</th><th scope="col">Tiền về</th><th scope="col">Giờ chốt</th><th scope="col">Áp dụng từ</th></tr></thead><tbody>${body}</tbody></table></div><p class="profile-note">Biểu phí giả lập trong dữ liệu demo, không phải biểu phí chính thức.</p>`;
}

function contactSection({ profile, contactUpdatedAt }) {
  const canEdit = state.role === 'owner';
  if (view.editing && canEdit) {
    return section('Liên hệ', `<form class="profile-form" id="contact-form" novalidate>
      <label>Email liên hệ<input type="email" name="contactEmail" required maxlength="254" autocomplete="email" value="${esc(profile.contactEmail || '')}"></label>
      <label>Địa chỉ<textarea name="address" required maxlength="200" rows="3">${esc(profile.address || '')}</textarea></label>
      <div class="profile-form-actions">${btn('Hủy', 'contact-cancel')}<button type="submit" class="btn primary">${ic('check')}Lưu thay đổi</button></div>
    </form>`);
  }
  const note = !canEdit ? 'Danh tính kế toán demo chỉ xem được hồ sơ.' : contactUpdatedAt ? 'Đã cập nhật trong Finora. Dữ liệu nguồn giữ nguyên.' : '';
  const rows = [['Email', value(profile.contactEmail)], ['Địa chỉ', value(profile.address)], ['Tham gia Finora', day(profile.onboardedDate)], ['Kênh bán', profile.channels.map(c => esc(channelNames[c] || c)).join(', ') || 'Chưa có']];
  return section('Liên hệ', `${fields(rows)}${note ? `<p class="profile-note">${note}</p>` : ''}`,
    canEdit ? btn('Chỉnh sửa', 'contact-edit', '', '', 'aria-label="Chỉnh sửa thông tin liên hệ"') : '');
}

function details(store, record) {
  const p = record.profile;
  const open = store.id === state.store ? pill('Đang xem', 'good') : `<a class="btn" href="?shop=${encodeURIComponent(store.id)}#overview">Mở cửa hàng này${ic('arrow')}</a>`;
  const legal = [['Tên pháp lý', value(p.legalName)], ['Mã số thuế', value(p.taxId)], ['Loại hình', value(businessTypes[p.businessType] || p.businessType)], ['Ngành', value(p.industry)], ['Quy mô', value(sizeBands[p.sizeBand] || p.sizeBand)], ['Khu vực', value([p.district, p.city].filter(Boolean).join(', '))], ['Xuất hóa đơn GTGT', p.vatRegistered ? 'Có' : 'Không']];
  const bank = [['Ngân hàng', value(p.bank.name)], ['Số tài khoản', p.bank.accountLast4 ? `•••• ${esc(p.bank.accountLast4)}` : 'Chưa có'], ['Chủ tài khoản', value(p.bank.accountName)], ['Số dư đầu kỳ', p.bank.openingBalance === null ? 'Chưa có' : `${money(p.bank.openingBalance)} (${day(p.bank.openingDate)})`]];
  return `<header class="card panel-pad profile-title">${badge(store.name, 'large')}<div><h2>${esc(store.name)}</h2><p class="muted small">${value(p.legalName)} · ${esc(store.id)}</p></div>${pill(accessNames[record.access], 'info')}${open}</header>
    <div class="profile-sections"><div class="profile-column">${contactSection(record)}${section('Tài khoản nhận tiền', fields(bank))}</div><div class="profile-column">${section('Pháp lý', fields(legal))}</div>${section('Hợp đồng phí', contracts(p.contracts), '', true)}</div>`;
}

function paint() {
  const root = $('#profile-root');
  const { account, record } = view;
  if (!root || !account || !record) return;
  const stores = account.stores;
  const current = stores.find(s => s.id === record.merchant_id);
  const count = access => stores.filter(s => s.access === access).length;
  const option = s => `<button type="button" class="store-option" data-action="profile-store:${esc(s.id)}" ${s.id === record.merchant_id ? 'aria-current="true"' : ''}>${badge(s.name)}<span class="store-copy"><strong>${esc(s.name)}</strong><small>${esc(s.location)}</small></span>${ic('chev')}</button>`;
  const list = groupStores(stores).map(g => `<div class="store-group"><p>${g.label}</p>${g.stores.map(option).join('')}</div>`).join('');
  root.innerHTML = `<div class="profile-side">
      <section class="card panel-pad profile-account">${badge(account.account.name, 'large')}<div><h2>${esc(account.account.name)}</h2><p class="muted small">${esc(account.account.email)}</p><p class="muted small">Chủ ${count('owner')} cửa hàng · Quản lý ${count('manager')} cửa hàng</p></div></section>
      <nav class="card profile-stores" aria-label="Cửa hàng của bạn">${list}</nav>
    </div>
    <div class="profile-main">${details(current, record)}</div>`;
  root.removeAttribute('aria-busy');
}

async function initProfile() {
  const ticket = ++view.ticket;
  const mid = selected();
  if (view.record?.merchant_id !== mid) view.editing = false;
  try {
    const [account, record] = await Promise.all([Finora.api.account(), Finora.api.profile(mid)]);
    if (ticket !== view.ticket) return;
    Object.assign(view, { account, record });
    paint();
  } catch (error) {
    const root = $('#profile-root');
    if (ticket === view.ticket && root) root.innerHTML = `<p class="callout" role="alert">Không tải được hồ sơ: ${esc(error.message)}</p>`;
  }
}

async function selectStore(mid) {
  if (!view.account?.stores.some(s => s.id === mid)) return;
  state.profileStore = mid;
  view.editing = false;
  await initProfile();
  $(`[data-action="profile-store:${mid}"]`)?.focus({ preventScroll: true });
}

function editContact(editing) {
  view.editing = editing;
  paint();
  $(editing ? '#contact-form input' : '[data-action="contact-edit"]')?.focus();
}

function showError(form, message) {
  let alert = form.querySelector('[role=alert]');
  if (!alert) {
    alert = Object.assign(document.createElement('p'), { className: 'callout' });
    alert.setAttribute('role', 'alert');
    form.querySelector('.profile-form-actions').before(alert);
  }
  alert.textContent = message;
}

async function saveContact(form) {
  const mid = view.record.merchant_id;
  const contact = { contactEmail: form.elements.contactEmail.value, address: form.elements.address.value };
  const submit = form.querySelector('[type=submit]');
  submit.disabled = true;
  try {
    const record = await Finora.api.saveContact(mid, contact);
    log('Cập nhật thông tin liên hệ cửa hàng', mid);
    if (view.record.merchant_id !== mid) return;
    Object.assign(view, { record, editing: false });
    paint();
    toast('Đã lưu thông tin liên hệ.');
    $('[data-action="contact-edit"]')?.focus();
  } catch (error) {
    // Giữ nội dung đang gõ, chỉ thêm thông báo lỗi.
    submit.disabled = false;
    showError(form, error.message);
  }
}

function profile() {
  return `${head('Hồ sơ &amp; cửa hàng', 'Tài khoản của bạn và thông tin từng cửa hàng bạn phụ trách')}<div class="profile-layout" id="profile-root" aria-busy="true"><p class="empty">Đang tải hồ sơ…</p></div>`;
}

Finora.views.profile = { editContact, initProfile, profile, saveContact, selectStore };
})(window.Finora);
