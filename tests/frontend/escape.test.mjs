import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import vm from 'node:vm';

test('Case rows show imported names as text, never as markup', () => {
  const context = vm.createContext({ window: { FINORA_DATA: {}, matchMedia: () => ({ matches: false }) }, document: {} });
  context.window.Finora = { lib: {}, components: {}, config: { stages: {}, types: { partner: ['Đối tác', 'warn'] } } };
  for (const script of ['lib/format', 'components/ui']) {
    vm.runInContext(readFileSync(new URL(`../../src/frontend/public/js/${script}.js`, import.meta.url), 'utf8'), context);
  }
  const html = context.window.Finora.components.ui.compactCase({
    id: 'ORD-1', type: 'partner', icon: 'wallet', amount: 1000, title: '<img src=x onerror=alert(1)>', party: '<b>Hãng</b>',
  });
  assert.doesNotMatch(html, /<img|<b>/);
  assert.match(html, /&lt;img src=x/);
});
