(function (Finora) {
'use strict';

const { nav, people } = Finora.config;
const { state } = Finora.state.store;
const { $, ic } = Finora.components.ui;

function renderChrome() {
  const [name, role, initials] = people[state.role];
  $('#nav').innerHTML = Object.entries(nav).map(([id, [label, icon]]) => `<a class="nav-link tool" href="#${id}" data-action="go:${id}" aria-label="${label}" title="${label}" ${id === state.view ? 'aria-current="page"' : ''}>${ic(icon)}<span>${label}</span></a>`).join('');
  const tool = (label, action, icon) => `<button type="button" class="tool" data-action="${action}" aria-label="${label}" title="${label}">${ic(icon)}</button>`;
  $('#top-actions').innerHTML = `<div class="top-tools">${tool('Tra cứu đơn', 'panel:orders', 'search')}${tool('Nhật ký kiểm soát', 'panel:audit', 'audit')}</div><button class="account" type="button" data-action="panel:role" aria-label="Vai trò hiện tại: ${role}. Đổi danh tính demo"><span class="avatar">${initials}</span><span class="account-copy"><strong>${name}</strong><small>${role}</small></span>${ic('down')}</button>`;
}

Finora.components.chrome = { renderChrome };
})(window.Finora);
