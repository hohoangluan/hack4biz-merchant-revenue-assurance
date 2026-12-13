(function (Finora) {
'use strict';

const { $ } = Finora.components.ui;
const { reportState, state } = Finora.state.store;
const { initOptimize } = Finora.views.optimize;
const { renderChrome } = Finora.components.chrome;
const { closePanel } = Finora.components.drawer;

function render() {
  const content = $('#content');
  try {
    content.innerHTML = `<div class="page">${views[state.view]()}</div>`;
    if (['workspace','knowledge'].includes(state.view)) Finora.views.accountant.mount(content.querySelector('[data-accountant]'), state.view);
    if (state.view === 'optimize') initOptimize();
    if (state.view === 'profile') Finora.views.profile.initProfile();
    const search = $('#case-query');
    if (search) search.value = state.query;
  } catch (error) {
    Finora.debug.error('render', state.view, error);
    content.innerHTML = '<div class="page"><section class="card panel-pad" role="alert"><h2>Không thể hiển thị màn hình này</h2><p class="muted">Hãy thử chuyển sang mục khác hoặc tải lại trang.</p></section></div>';
  }
  renderChrome();
  reportState('render');
}

function setView(view) {
  if (!Object.hasOwn(views, view)) return;
  closePanel();
  Finora.debug.log('route', 'navigate', view);
  if (location.hash !== `#${view}`) {
    location.hash = view;
    return;
  }
  state.view = view;
  render();
  window.scrollTo(0, 0);
  $('#content').focus({ preventScroll: true });
}


function route() {
  const view = location.hash.slice(1);
  if (/^owner(?:-(?:approvals|channels|consent))?$/.test(view)) return location.reload();
  Finora.debug.log('route', view);
  if (view === 'content') return;
  setView(Object.hasOwn(views, view) ? view : Finora.identity.roleKey === 'owner' ? 'overview' : 'workspace');
}

const views = {
  workspace: () => '<div data-accountant></div>',
  knowledge: () => '<div data-accountant></div>',
  overview: () => Finora.views.overview.overview(),
  recovery: () => Finora.views.recovery.recovery(),
  optimize: () => Finora.views.optimize.optimization(),
  profile: () => Finora.views.profile.profile(),
};

Finora.state.router = { render, setView, route };
})(window.Finora);
