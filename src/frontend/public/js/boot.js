(function (Finora) {
'use strict';

// Lấy dữ liệu cửa hàng từ backend rồi mới nạp các module giao diện theo đúng thứ tự phụ thuộc.
// Các module đọc window.FINORA_DATA ngay khi nạp, nên dữ liệu phải có trước.
const modules = [
  'data/demo-fixtures', 'data/demo-selectors', 'data/generated',
  'state/store', 'state/scenario',
  'components/ui', 'components/store-picker', 'components/chrome', 'components/cash-flow', 'components/case-controls',
  'components/scenario-charts', 'components/scenario-chat',
  'views/overview', 'views/recovery', 'views/optimize', 'views/profile',
  'components/drawer', 'components/overlays',
  'views/accountant-case', 'views/accountant', 'state/router', 'core/events', 'main',
];

function loadScript(name) {
  return new Promise((resolve, reject) => {
    const script = document.createElement('script');
    script.src = `js/${name}.js`;
    script.async = false;
    script.onload = resolve;
    script.onerror = () => reject(new Error(`Không nạp được js/${name}.js`));
    document.head.append(script);
  });
}

function showError(error) {
  const content = document.getElementById('content');
  content.innerHTML = `<section class="card panel-pad" role="alert"><h2>Không tải được dữ liệu</h2><p class="result-text">${String(error.message).replace(/[<>&]/g, '')}</p><p class="callout">Kiểm tra backend và database đang chạy: <code>python -B scripts/run_services.py</code>, rồi tải lại trang.</p></section>`;
}

async function boot() {
  if (/^#owner(?:-(?:approvals|channels|consent))?$/.test(location.hash)) {
    return (await import('./views/owner.js')).mountOwner();
  }
  const { principals } = await Finora.accountantApi.request('/api/principals');
  Finora.demoPrincipals = principals;
  const { stores } = await Finora.api.account();
  if (!stores.length) throw new Error('Tài khoản chưa có cửa hàng nào.');
  const requested = new URLSearchParams(location.search).get('shop');
  const shop = stores.some(s => s.id === requested) ? requested : stores[0].id;
  window.FINORA_DATA = await Finora.api.merchantView(shop);
  for (const name of modules) await loadScript(name);
}

Finora.boot = { modules, ready: boot().catch(error => { showError(error); throw error; }) };
})(window.Finora);
