(function (Finora) {
'use strict';

const { nav, people } = Finora.config;
const { state } = Finora.state.store;
const { $, ic } = Finora.components.ui;
const { storePicker } = Finora.components.storePicker;

function renderChrome() {
  const [name, role, initials] = people[state.role];
  $('#nav').innerHTML = Object.entries(nav).map(([id, [label, icon]]) => `<a class="nav-link tool" href="#${id}" data-action="go:${id}" aria-label="${label}" title="${label}" ${id === state.view ? 'aria-current="page"' : ''}>${ic(icon)}<span>${label}</span></a>`).join('');
  const tool = (label, action, icon, current = false) => `<button type="button" class="tool" data-action="${action}" aria-label="${label}" title="${label}" ${current ? 'aria-current="page"' : ''}>${ic(icon)}</button>`;
  $('#top-actions').innerHTML = `${storePicker()}<div class="top-tools">${tool('Tra cứu đơn', 'panel:orders', 'search')}${tool('Nhật ký kiểm soát', 'panel:audit', 'audit')}${tool('Cài đặt hồ sơ', 'go:profile', 'sliders', state.view === 'profile')}</div><button class="account" type="button" data-action="panel:role" aria-label="Vai trò hiện tại: ${role}. Đổi danh tính demo"><span class="avatar">${initials}</span><span class="account-copy"><strong>${name}</strong><small>${role}</small></span>${ic('down')}</button>`;
}

Finora.components.chrome = { renderChrome };
})(window.Finora);
