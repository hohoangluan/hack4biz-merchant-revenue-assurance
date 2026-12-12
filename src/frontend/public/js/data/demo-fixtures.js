(function (Finora) {
'use strict';

// Dữ liệu tiền, ca, luồng và hóa đơn đến từ engine qua js/data.js (scripts/build_ui_data.py).
// File này chỉ giữ hằng số giao diện và các mẫu chưa có nguồn engine (kết quả sau triển khai thuộc C08/C12).
const data = window.FINORA_DATA || { merchants: [], stores: {}, cases: {}, flows: {}, bills: {} };
const { stores, cases, flows, bills } = data;
const merchants = data.merchants?.length ? data.merchants : Object.keys(stores);
// Danh bạ cửa hàng cho bộ chọn: backend gửi kèm; bundle đầy đủ (test) suy ra từ stores.
const directory = data.directory || merchants.filter(id => stores[id]).map(id => ({ id, name: stores[id].name, location: stores[id].location }));

// Ảnh kết quả sau triển khai: chưa có nguồn quan sát thật, chỉ giữ mẫu cho hai cửa hàng demo.
const outcomeSamples = { 'MCH-018': { fees: 4100, days: 2 }, 'MCH-011': { fees: 40200, days: 2 } };

const channelColors = ['#E8531A', '#FF8A4C', '#FFB98A', '#3A2F29', '#7A6C62', '#B3A59A', '#DDD2C8', '#EFE7DF'];

const cashNotes = {
  received: 'Đã vào tài khoản theo dữ liệu chốt',
  transit: 'Còn trong hạn, chưa cần làm gì',
  short: 'Quá hạn hoặc đã có bằng chứng nhận thiếu',
};

const release = { asOf: data.as_of, engineVersion: data.engine_version, releases: data.releases || {} };

Finora.data.fixtures = { directory, merchants, stores, cases, flows, bills, release, outcomeSamples, channelColors, cashNotes };
})(window.Finora);
