import { readFileSync } from 'node:fs';
import vm from 'node:vm';
import { webcrypto } from 'node:crypto';
const root = new URL('../../src/frontend/public/js/', import.meta.url);
export function accountantFixture({ search = '?mock=1', apiFetch } = {}) {
  const storage = new Map(),
    requests = [];
  const fetch = async (path, options) => {
    requests.push({ path, options });
    if (path.startsWith('/api')) return apiFetch(path, options);
    return { ok: true, json: async () => JSON.parse(readFileSync(new URL(path.slice(3), root), 'utf8')) };
  };
  const context = vm.createContext({
    window: { matchMedia: () => ({ matches: false }) },
    URL,
    URLSearchParams,
    Intl,
    structuredClone,
    crypto: webcrypto,
    fetch,
    location: { search, hash: '#workspace' },
    sessionStorage: { getItem: (key) => storage.get(key), setItem: (key, value) => storage.set(key, value) },
  });
  for (const name of [
    'core/namespace',
    'core/config',
    'lib/format',
    'lib/stores',
    'core/api',
    'data/mock-api/accountant-fixtures',
    'data/mock-api/accountant-transport',
    'data/accountant-api',
    'components/ui',
    'views/accountant-case',
    'views/accountant',
  ])
    vm.runInContext(readFileSync(new URL(name + '.js', root), 'utf8'), context, { filename: name });
  return { finora: context.window.Finora, requests };
}
