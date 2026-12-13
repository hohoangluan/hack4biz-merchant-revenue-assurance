import { projectMetrics, projectRecommendations } from './owner-projections.js';
const segment = encodeURIComponent;
export function createOwnerApi({
  mock = false,
  principal = 'ACC-LEHA',
  transport = fetch,
  storage,
} = {}) {
  const previews = new Set();
  let fixture,
    state = {};
  const key = `finora:owner:fixture:v1:${principal}`;
  async function sample(path, body) {
    if (!fixture) {
      try {
        state = JSON.parse(storage?.getItem(key) || '{}') || {};
      } catch {}
      fixture = (await import('../data/mock-api/owner.js')).createOwnerFixture(state);
    }
    const result = fixture(path, body, principal);
    if (body) {
      try {
        storage?.setItem(key, JSON.stringify(state));
      } catch {}
    }
    return structuredClone(result);
  }
  async function request(path, body, group) {
    if (mock || previews.has(group)) return sample(path, body);
    const response = await transport(path, {
      method: body ? 'POST' : 'GET',
      credentials: 'same-origin',
      cache: 'no-store',
      headers: {
        Accept: 'application/json',
        'X-Finora-Principal': principal,
        ...(body && { 'Content-Type': 'application/json' }),
      },
      body: body && JSON.stringify(body),
    });
    const data = await response.json().catch(() => null);
    if (
      response.status === 404 &&
      ['not found', 'route_not_found', 'endpoint_not_found', 'endpoint_not_implemented'].includes(
        data?.error,
      )
    ) {
      previews.add(group);
      if (body) throw Object.assign(new Error('preview_changed'), { status: 409 });
      return sample(path);
    }
    if (!response.ok || !data)
      throw Object.assign(new Error(data?.error || 'unavailable'), { status: response.status });
    return data;
  }
  const shop = (mid) => `/api/merchants/${segment(mid)}`;
  return {
    previewFor: (group, mid) =>
      mock || previews.has(group + (['channels', 'consent'].includes(group) ? ':' + mid : '')),
    directory: async () => {
      if (mock) return (await sample('/api/owner/dashboard?period=28d')).directory;
      const data = await request('/api/account', null, 'directory');
      const stores = data.stores.filter((shop) => shop.access === 'owner');
      if (!stores.length && data.stores.length)
        throw Object.assign(new Error('forbidden'), { status: 403 });
      return stores.map(({ id, name }) => ({ id, name }));
    },
    dashboard: (period, mid) =>
      request(
        `/api/owner/dashboard?period=${segment(period)}${mid ? '&merchant_id=' + segment(mid) : ''}`,
        null,
        'dashboard',
      ),
    inbox: (mid) =>
      request(`/api/owner/approvals${mid ? '?merchant_id=' + segment(mid) : ''}`, null, 'approvals'),
    approve: (mid, caseKey, body) =>
      request(`${shop(mid)}/cases/${segment(caseKey)}/approvals/step-2`, body, 'approvals'),
    channels: (mid) =>
      request(`${shop(mid)}/channels?view=owner`, null, 'channels:' + mid).then(projectMetrics),
    recommendations: (mid) =>
      request(`${shop(mid)}/recommendations?view=owner`, null, 'channels:' + mid).then(
        projectRecommendations,
      ),
    context: (mid, body) => request(`${shop(mid)}/context`, body, 'channels:' + mid),
    select: (mid, body) => request(`${shop(mid)}/strategy/select`, body, 'channels:' + mid),
    consent: (mid) => request(`${shop(mid)}/consent`, null, 'consent:' + mid),
    setConsent: (mid, body) => request(`${shop(mid)}/consent`, body, 'consent:' + mid),
  };
}
