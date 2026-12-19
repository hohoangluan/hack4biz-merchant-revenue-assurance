(function (Finora) {
'use strict';

// Client cho backend API. Frontend server proxy /api/* sang backend nên chỉ cần đường dẫn tương đối.
const base = window.FINORA_API_BASE || '';

async function request(path) {
  const response = await fetch(base + path, { headers: { Accept: 'application/json' } });
  let body = null;
  try { body = await response.json(); } catch { /* body không phải JSON */ }
  if (!response.ok) throw new Error(body?.error ? `${body.error}${body.detail ? ` (${body.detail})` : ''}` : `HTTP ${response.status}`);
  return body;
}

const id = value => encodeURIComponent(value);
const merchants = () => request('/api/merchants');
const merchantView = merchantId => request(`/api/merchants/${id(merchantId)}/view`);
function orders(merchantId, { q = '', state = '', page = 1, size = 20 } = {}) {
  const query = new URLSearchParams({ q, state, page: String(page), size: String(size) });
  return request(`/api/merchants/${id(merchantId)}/orders?${query}`);
}

Finora.api = { request, merchants, merchantView, orders };
})(window.Finora);
