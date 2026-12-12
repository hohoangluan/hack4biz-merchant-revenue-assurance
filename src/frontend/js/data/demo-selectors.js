(function (Finora) {
'use strict';

const { bills, cases, productPools, stores } = Finora.data.fixtures;
const { sortKey } = Finora.lib.format;

const demoMerchant = id => stores[id];
const demoMerchants = () => Object.keys(stores);
const demoCase = (id, overrides = {}) => ({ id, ...cases[id], actors: [], draft: 0, version: 1, ...overrides[id] });
const belongsToDemoMerchant = (merchantId, caseId) => cases[caseId]?.shop === merchantId;
const demoCases = (merchantId, overrides) => Object.keys(cases).filter(id => belongsToDemoMerchant(merchantId, id)).map(id => demoCase(id, overrides));

const priority = c => !['watch', 'handed', 'monitoring', 'resolved'].includes(c.stage);

const totalDue = s => s.received + s.transit + s.short;

const billRow = (id, bill, amount) => ({ id, date: bill[0], time: bill[1], summary: bill[2], method: bill[3], note: bill[4] || '', amount, key: sortKey(bill[0], bill[1]) });
const receivedCache = {};
function receivedOrders(storeId, s) {
  if (receivedCache[storeId]) return receivedCache[storeId];
  let seed = [...storeId].reduce((h, ch) => (h * 31 + ch.charCodeAt(0)) >>> 0, 7);
  const rand = () => (seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296;
  const pick = list => list[Math.floor(rand() * list.length)];
  const pool = productPools[storeId] || ['Đơn hàng'];
  const count = Math.max(12, Math.round(s.received / 280000));
  const weights = Array.from({ length: count }, () => .35 + rand() * 1.7);
  const weightSum = weights.reduce((a, b) => a + b, 0);
  const amounts = weights.map(w => Math.max(1000, Math.round(s.received * w / weightSum / 1000) * 1000));
  amounts[0] += s.received - amounts.reduce((a, b) => a + b, 0);
  const taken = new Set(Object.keys(cases));
  const channelNames = s.channels.map(c => c[0]);
  const rows = amounts.map(amount => {
    let id;
    do id = `ORD-${String(1 + Math.floor(rand() * 2400)).padStart(5, '0')}`; while (taken.has(id));
    taken.add(id);
    const day = new Date(Date.UTC(2026, 8, 1 + Math.floor(rand() * 91)));
    const date = `${String(day.getUTCDate()).padStart(2, '0')}/${String(day.getUTCMonth() + 1).padStart(2, '0')}`;
    const time = `${String(8 + Math.floor(rand() * 14)).padStart(2, '0')}:${String(Math.floor(rand() * 60)).padStart(2, '0')}`;
    const first = pick(pool);
    let second = pick(pool);
    if (second === first) second = pool[(pool.indexOf(first) + 1) % pool.length];
    const extra = Math.floor(rand() * 3);
    const summary = rand() < .35 ? first : `${first}, ${second}${extra ? ` +${extra} món` : ''}`;
    return billRow(id, [date, time, summary, pick(channelNames)], amount);
  });
  return (receivedCache[storeId] = rows.sort((a, b) => b.key - a.key));
}
function demoCashOrders(storeId, id, overrides) {
  const s = demoMerchant(storeId);
  if (id === 'received') return receivedOrders(storeId, s);
  const rows = id === 'transit'
    ? s.waits.map(([orderId, label, amount]) => billRow(orderId, bills[orderId] || ['', '', label, ''], amount))
    : demoCases(storeId, overrides).filter(c => c.type === 'short').map(c => billRow(c.id, bills[c.id] || ['', '', c.title, c.party], c.amount));
  return rows.sort((a, b) => b.key - a.key);
}

Finora.data.demo = { demoMerchant, demoMerchants, demoCase, belongsToDemoMerchant, demoCases, priority, totalDue, demoCashOrders };
})(window.Finora);
