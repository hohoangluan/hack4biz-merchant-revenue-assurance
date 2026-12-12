(function (Finora) {
'use strict';

const { state } = Finora.state.store;
const { ic } = Finora.components.ui;
const { directory } = Finora.data.fixtures;
const { esc } = Finora.lib.format;
const { accessNames, groupStores, initials } = Finora.lib.stores;

const storeUrl = id => {
  const url = new URL(location.href);
  url.searchParams.set('shop', id);
  url.hash = state.view;
  return `${url.pathname}${url.search}${url.hash}`;
};

const badge = name => `<span class="store-badge" aria-hidden="true">${esc(initials(name))}</span>`;

const option = s => `<a class="store-option" href="${esc(storeUrl(s.id))}" ${s.id === state.store ? 'aria-current="true"' : ''}>${badge(s.name)}<span class="store-copy"><strong>${esc(s.name)}</strong><small>${esc(s.location)}</small></span>${s.id === state.store ? ic('check') : ''}</a>`;

const options = query => groupStores(directory, query)
  .map(g => `<div class="store-group" role="group" aria-label="${g.label}"><p>${g.label}</p>${g.stores.map(option).join('')}</div>`)
  .join('') || '<p class="empty">Không tìm thấy cửa hàng.</p>';

function storePicker() {
  const current = directory.find(s => s.id === state.store);
  if (!current) return '';
  const role = accessNames[current.access || 'owner'];
  return `<div class="store-picker">
    <button type="button" class="store-trigger" aria-expanded="false" aria-controls="store-menu" aria-label="Cửa hàng đang xem: ${esc(current.name)}. Đổi cửa hàng">${badge(current.name)}<span class="store-copy"><strong>${esc(current.name)}</strong><small>${role}</small></span>${ic('down')}</button>
    <div class="store-menu" id="store-menu" hidden>
      <label class="store-search">${ic('search')}<span class="sr-only">Tìm cửa hàng</span><input id="store-query" type="search" placeholder="Tìm cửa hàng" autocomplete="off"></label>
      <div class="store-options">${options('')}</div>
      <a class="store-manage" href="#profile" data-action="go:profile">${ic('sliders')}Hồ sơ &amp; cửa hàng</a>
    </div>
  </div>`;
}

function setOpen(open) {
  const menu = document.getElementById('store-menu');
  if (!menu) return;
  menu.hidden = !open;
  menu.previousElementSibling.setAttribute('aria-expanded', String(open));
  if (!open) return;
  const search = document.getElementById('store-query');
  search.value = '';
  menu.querySelector('.store-options').innerHTML = options('');
  search.focus();
}

function bindStorePicker() {
  document.addEventListener('click', event => {
    const menu = document.getElementById('store-menu');
    if (!menu) return;
    if (event.target.closest('.store-trigger')) return setOpen(menu.hidden);
    const inside = event.target.closest('.store-menu');
    // Bấm vào khoảng trống trong bảng chọn thì giữ bảng mở.
    if (inside && !event.target.closest('a')) return;
    // Chọn lại cửa hàng đang xem chỉ đóng bảng chọn.
    if (inside && event.target.closest('a[aria-current]')) event.preventDefault();
    setOpen(false);
  });

  document.addEventListener('input', event => {
    if (event.target.id === 'store-query') document.querySelector('.store-options').innerHTML = options(event.target.value);
  });

  document.addEventListener('keydown', event => {
    const menu = document.getElementById('store-menu');
    if (!menu || menu.hidden || !event.target.closest('.store-picker')) return;
    if (event.key === 'Escape') {
      event.preventDefault();
      setOpen(false);
      menu.previousElementSibling.focus();
      return;
    }
    const items = [...menu.querySelectorAll('.store-option, .store-manage')];
    if (event.key === 'Enter' && event.target.id === 'store-query') {
      event.preventDefault();
      if (items[0]?.classList.contains('store-option')) items[0].click();
      return;
    }
    if (event.key !== 'ArrowDown' && event.key !== 'ArrowUp') return;
    event.preventDefault();
    const at = items.indexOf(event.target);
    const next = event.key === 'ArrowDown' ? at + 1 : (at < 0 ? items.length : at) - 1;
    (items[next] || document.getElementById('store-query')).focus();
  });

  document.addEventListener('focusout', event => {
    const picker = event.target.closest?.('.store-picker');
    if (picker && event.relatedTarget && !picker.contains(event.relatedTarget)) setOpen(false);
  });
}

Finora.components.storePicker = { bindStorePicker, storePicker };
})(window.Finora);
