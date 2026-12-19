/* So sánh phương án COD từ chứng từ của kỳ chốt. Chỉ lưu các chỉ số tổng hợp trên thiết bị. */
(function (Finora) {
'use strict';

const { esc, money, fraction } = Finora.lib.format;
const { head, pill, btn, ic } = Finora.components.ui;
const valid = n => Number.isSafeInteger(n) && n >= 0;
const amount = n => valid(n) ? money(n) : 'Chưa rõ';
const iso = day => typeof day === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(day) &&
  Number.isFinite(Date.parse(day)) && new Date(day).toISOString().slice(0, 10) === day;
const date = day => iso(day) ? day.split('-').reverse().join('/') : 'chưa có ngày';
const sum = (rows, key) => rows.every(r => valid(r[key])) ? rows.reduce((s, r) => s + r[key], 0) : null;
const change = delta => delta === 0 ? 'Phí không đổi' : `Phí ${delta > 0 ? 'giảm' : 'tăng'} ${money(Math.abs(delta))}`;
const plans = { keep: 'Giữ nguyên', remind: 'Nhắc theo hạn', qr: 'Cho khách chọn QR' };
const reminder = 'Với đơn mới, kế toán đối chiếu bảng kê với sao kê ngay sau ngày hết ân hạn. Chỉ liên hệ hãng khi vẫn thiếu tiền.';
const limits = 'Phí QR lấy từ giao dịch qua cổng của cửa hàng. Cần báo giá riêng cho VPBank. Chưa tính đơn hủy, hoàn hàng hay thay đổi tỷ lệ mua thành công.';

function summarize(shop, day, closed = []) {
  const ended = new Set(closed.map(row => row.case_key));
  const facts = Object.values(shop.orderFacts || {});
  const complete = !!shop.orderFacts && (!valid(shop.orderCount) || shop.orderCount === facts.length);
  const rows = facts.filter(r => r.method_code === 'COD');
  const gross = sum(rows, 'payable'), fees = sum(rows, 'carrier_fee_vnd');
  const fixed = sum(rows, 'fixed_fee_vnd'), net = sum(rows, 'expected_net_vnd');
  const paid = [], waiting = [], overdue = [], unknown = [];
  let matured = 0;
  for (const r of rows) {
    // A shortfall can be a fee dispute. Require the engine's COD finding and the grace cutoff.
    const hasDue = iso(r.due_with_grace) && iso(day), past = hasDue && r.due_with_grace < day;
    if (r.money_state === 'received' && valid(r.received_vnd) && r.received_vnd === r.expected_net_vnd) paid.push(r);
    else if (r.money_state === 'in_transit' && hasDue && !past && valid(r.expected_net_vnd) && !r.received_vnd) waiting.push(r);
    else if (past && r.money_state === 'short' && r.primary_code === 'COD_NOT_REMITTED' && valid(r.amount_at_stake_vnd)
      && r.amount_at_stake_vnd > 0 && r.amount_at_stake_vnd === r.expected_net_vnd && !r.received_vnd) overdue.push(r);
    else { unknown.push(r); continue; }
    if (past) matured++;
  }
  const cod = shop.channels?.find(r => r[0] === 'Thu hộ COD'), qr = shop.channels?.find(r => r[0] === 'QR cổng');
  const reconciled = complete && rows.length > 0 && valid(gross) && gross > 0 && valid(fees) && valid(net) &&
    rows.every(r => r.payable - r.carrier_fee_vnd === r.expected_net_vnd) && cod?.[1] === gross && cod[2] === fees;
  const qrReady = reconciled && valid(qr?.[1]) && qr[1] > 0 && valid(qr[2]);
  return { day, rows, paid, waiting, overdue, unknown, matured, gross, fees, net, fixed, cod, qr, reconciled, qrReady, ended,
    noCOD: complete && !rows.length && !cod?.[1],
    received: sum(paid, 'received_vnd'), pending: sum(waiting, 'expected_net_vnd'), late: sum(overdue, 'amount_at_stake_vnd'),
    measurable: reconciled && !unknown.length && rows.every(r => iso(r.due_with_grace)) && iso(day) };
}

// Share is a fraction of sales. Allocate fixed fees using the same mix and average order value.
function simulate(model, share, cost, custom) {
  if (!model.qrReady || ![10, 20, 30, 40, 50].includes(share)) return null;
  const { moved, currentFee, projected, saving } = Finora.lib.scenario.calculateScenario(
    [model.cod, model.qr], { goal: 'fees', share });
  const orders = model.rows.length * share / 100;
  const fixed = valid(model.fixed) ? Math.round(model.fixed * share / 100) : null;
  const retained = cost === 'fixed' ? fixed : cost === 'waived' ? 0 :
    cost === 'custom' && valid(custom) && valid(Math.round(orders * custom)) ? Math.round(orders * custom) : null;
  return { share, orders, moved, currentFee, projected, fixed, waivedDelta: saving, cost, custom,
    retained, delta: retained === null ? null : saving - retained };
}

function repeats(queue) {
  const groups = new Map(), seen = new Set();
  for (const row of queue) {
    const partner = row.partner || row.partner_name;
    if (!partner || !row.primary_code || !row.case_key || seen.has(row.case_key) || row.money_state === 'in_transit' ||
        ['resolved', 'no_action'].includes(row.status)) continue;
    seen.add(row.case_key);
    const key = JSON.stringify([partner, row.primary_code, !!row.customer_money]);
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(row);
  }
  return Array.from(groups.values()).filter(group => group.length > 1).sort((a, b) => b.length - a.length);
}

function period(model) {
  if (!model.measurable) return null;
  return { day: model.day, overdue: model.overdue.length, matured: model.matured, late: model.late,
    perOrder: Math.round(model.fees / model.rows.length) };
}

function canRecord(history, current) {
  return !!current && history.length < 3 && (!history.length || history[history.length - 1].day < current.day);
}

function historyFor(key) {
  try {
    const saved = JSON.parse(localStorage.getItem(key) || '[]');
    if (Array.isArray(saved) && saved.length <= 3 && saved.every((r, i) => iso(r.day) &&
      (!i || saved[i-1].day < r.day) && [r.overdue, r.matured, r.late, r.perOrder].every(valid) && r.overdue <= r.matured))
      return saved;
  } catch {}
  return [];
}

function evidence(model) {
  if (model.noCOD) return '<section><h2>Không phát sinh COD trong kỳ</h2><p>Chưa có đơn thu hộ để so sánh phí với QR hoặc lưu mốc theo dõi.</p></section>';
  if (!model.rows.length) return `<section><h2>Chưa đủ dữ liệu COD</h2><p>Cần vận đơn, phí hãng và hạn chuyển tiền để so sánh phương án. Bạn vẫn có thể rà nhóm hồ sơ lặp lại bên dưới.</p></section>`;
  const entries = [
    ['paid', 'Đã chuyển', model.paid, model.received],
    ['waiting', 'Trong hạn', model.waiting, model.pending],
    ['late', 'Quá hạn', model.overdue, model.late],
  ];
  const lines = (items, label) => items.map(r => {
    const title = esc(r.id) + ' · ' + esc(r.partner_name || r.carrier || 'Chưa rõ hãng');
    const note = label === 'Trong hạn' && r.recheck_on ? 'Kiểm tra lại ' + date(r.recheck_on) :
      label === 'Đã chuyển' ? 'Ghi có ' + date(r.bank_date) : 'Hết ân hạn ' + date(r.due_with_grace);
    const ended = model.ended.has(r.case_key);
    const copy = `<span>${title}<small>${label} · ${note}${ended ? ' · Hồ sơ đã kết thúc' : ''}</small></span><b>${amount(r.expected_net_vnd)}</b>`;
    const action = r.case_key && !ended ? 'case:' + esc(r.case_key) : 'order-info:' + esc(r.id);
    return `<button type="button" class="ip-line" data-action="${action}">${copy}${ic('chev')}</button>`;
  }).join('');
  const review = model.overdue.length + model.waiting.length + model.unknown.length;
  return `<section>
    <h2>Tiền sau phí của ${model.rows.length} đơn COD</h2>
    ${model.reconciled ? `<div class="ip-net"><strong>${money(model.net)}</strong> phải nhận</div>
      <p>Thu hộ ${money(model.gross)} − phí hãng ${money(model.fees)}</p>` :
      '<p>Chưa khớp giá trị thu hộ và phí hãng giữa vận đơn và tổng theo kênh. Cần đối chiếu bảng kê.</p>'}
    ${model.reconciled && !model.unknown.length && model.net ? `<div class="ip-bar" aria-hidden="true">${entries.map(([key,,, value]) =>
      value ? `<i class="ip-${key}" style="flex:${value}"></i>` : '').join('')}</div>` : ''}
    <div class="ip-metrics">${entries.map(([key, label, list, value]) =>
      `<div class="ip-${key}"><small><i></i>${label} · ${list.length}</small><strong>${money(value)}</strong></div>`).join('')}</div>
    ${model.unknown.length ? `<p>${model.unknown.length} đơn cần xác minh riêng, chưa cộng vào ba nhóm trên.</p>` : ''}
    <details><summary>Xem chứng từ từng đơn${review ? ' · ' + review + ' đơn chưa xác nhận đủ tiền' : ''}</summary>
      ${lines(model.overdue, 'Quá hạn') + lines(model.waiting, 'Trong hạn') + lines(model.unknown, 'Cần xác minh') + lines(model.paid, 'Đã chuyển')}</details>
  </section>`;
}

function repeatPanel(groups) {
  const review = {
    SHIPPING_OMITTED: 'Đối chiếu phí giao hàng khách đã trả với từng dòng trên bảng kê. Ghi riêng mã đơn và khoản thiếu cho đối tác kiểm tra.',
    COD_NOT_REMITTED: 'Đối chiếu từng vận đơn với lịch chuyển tiền và mã giao dịch ngân hàng trước khi gom yêu cầu cho cùng hãng.',
    SETTLEMENT_LATE: 'Kiểm tra mã lô và ngày ghi có để phát hiện khoản đối tác đã chuyển gộp.',
    FEE_OVERCHARGE: 'So sánh dòng phí với biểu phí có hiệu lực tại ngày giao dịch.',
  };
  return `<section><h2>Vấn đề lặp lại theo đối tác</h2>
    ${groups.map(group => {
      const row = group[0], total = sum(group, 'amount_at_stake_vnd');
      return `<details><summary><span>${esc(row.partner_name || row.partner)} · ${esc(row.title || row.primary_code)}
        <small>${group.length} hồ sơ cùng loại · ${row.customer_money ? 'Tiền khách' : 'Giá trị liên quan'} ${amount(total)}</small></span></summary>
        ${Object.hasOwn(review, row.primary_code) ? `<p>${review[row.primary_code]}</p>` : ''}
        ${group.map(r => `<button type="button" class="ip-line" data-action="case:${esc(r.case_key)}"><span>${esc(r.case_key)}</span><b>${amount(r.amount_at_stake_vnd)}</b>${ic('chev')}</button>`).join('')}</details>`;
    }).join('') || '<p>Chưa thấy từ hai hồ sơ đang mở cùng loại ở một đối tác.</p>'}
    ${groups.length ? '<p>Rà chứng từ từng hồ sơ để xác nhận nguyên nhân chung. Đã loại hồ sơ kết thúc và khoản trong hạn.</p>' : ''}
  </section>`;
}

function options(model) {
  return `<section><h2>Ba lựa chọn cho đơn mới</h2>
    <div class="ip-options">
      <div><span>Phương án</span><span>Lợi ích</span><span>Đánh đổi</span></div>
      <div><b>Giữ nguyên</b><span>Khách giữ cách trả quen thuộc</span><span>Có thể sót hạn</span></div>
      <div><b class="ip-accent">Nhắc theo hạn</b><span>Biết khi nào cần rà từng đơn</span><span>Kiểm tra mỗi ca</span></div>
      <div><b>Cho chọn QR</b><span>Giảm phụ thuộc thu hộ</span><span>${model.qrReady ? 'Cần báo giá giao hàng trả trước' : 'Thiếu căn cứ tính phí'}</span></div>
    </div>
  </section>`;
}

function scenarioPanel(model) {
  const ready = model.qrReady, fixed = valid(model.fixed);
  return `<section>
    <div class="ip-title"><h2>Nếu khách chọn QR thì sao?</h2>${pill('Mô phỏng', 'warn')}</div>
    ${ready ? `<p>Giả sử doanh số giữ nguyên và khách tự chọn QR.</p>
      <label class="ip-share">Giá trị COD chuyển sang QR
        <select id="ip-share">${[10, 20, 30, 40, 50].map(n => `<option value="${n}" ${n === 20 ? 'selected' : ''}>${n}%</option>`).join('')}</select>
      </label>
      <label>Hãng còn thu bao nhiêu khi khách trả trước?
        <select id="ip-cost"><option value="unknown">Chưa có báo giá</option>
          ${fixed ? '<option value="fixed">Giả sử vẫn trả phần phí cố định</option>' : ''}
          <option value="waived">Giả sử hãng miễn toàn bộ phí</option>
          <option value="custom">Nhập cước bình quân theo báo giá</option>
        </select>
      </label>
      <label hidden id="ip-custom-box">Cước giao hàng bình quân mỗi đơn (₫)
        <input type="number" inputmode="numeric" id="ip-custom" min="0" step="1" placeholder="Nhập số tiền theo báo giá">
      </label>
      <div id="ip-result" aria-live="polite"></div>
      <details><summary>Kiểm tra cách tính và giới hạn</summary><div id="ip-formula"></div><p>${limits}</p></details>` :
      `<p>${model.reconciled ? 'Chưa đủ doanh số và phí giao dịch qua cổng QR để tính mức tham chiếu.' : 'Cần khớp lại thông tin thu hộ và phí hãng.'} Hãy xin giá QR và cước giao hàng khi khách trả trước.</p>`}
  </section>`;
}

function resultText(s) {
  if (s.delta !== null) {
    const basis = s.cost === 'custom' ? money(s.custom) + '/đơn theo số nhập' :
      s.cost === 'fixed' ? 'giữ phần phí cố định' : 'miễn toàn bộ phí hãng';
    return [change(s.delta) + ' theo giả định', `Cước giao hàng còn trả ${money(s.retained)} (${basis}).`];
  }
  const fixed = s.fixed === null ? 'Chưa rõ phần phí cố định.' : 'Nếu giữ phí cố định, ' + change(s.waivedDelta - s.fixed).toLowerCase() + '.';
  return ['Chưa thể chốt mức giảm phí', fixed + ' Nếu hãng miễn toàn bộ, ' + change(s.waivedDelta).toLowerCase() + '.'];
}

function threshold(s) {
  return s.waivedDelta > 0 ? `Chỉ giảm phí nếu tổng cước giao hàng cho phần chuyển sang QR dưới ${money(s.waivedDelta)}.`
    : 'Ngay cả khi miễn cước giao hàng, phương án này cũng không giảm phí.';
}

function calculation(s, model) {
  return `Phần doanh số chuyển đổi tương đương ${fraction(s.orders)} đơn giá trị trung bình. Phí COD phân bổ ${money(s.currentFee)} trừ phí QR ${money(s.projected)} (${fraction(100 * model.qr[2] / model.qr[1], 2)}% doanh số QR) và cước giao hàng còn trả. ${s.fixed === null ? 'Thiếu phí cố định theo hợp đồng.' : `Phí cố định phân bổ theo cùng tỷ trọng là ${money(s.fixed)}.`}`;
}

// Compare the two costs only after a carrier fee has been chosen.
function feeChart(s) {
  if (!valid(s.retained)) return '';
  const after = s.projected + s.retained;
  const max = Math.max(s.currentFee, after);
  if (!max || !valid(after) || !valid(s.currentFee)) return '';
  return `<div class="ip-fees">
    <span>Phí COD</span><div aria-hidden="true"><i style="width:${100*s.currentFee/max}%"></i></div><b>${money(s.currentFee)}</b>
    <span>QR và giao hàng</span><div aria-hidden="true"><i style="width:${100*after/max}%"></i></div><b>${money(after)}</b>
  </div>`;
}

function planPanel(model) {
  return `<section>
    <label>Phương án trình chủ cửa hàng
      <select id="ip-plan">${Object.entries(plans).map(([key, label]) =>
        `<option value="${key}" ${key === (model.overdue.length ? 'remind' : 'keep') ? 'selected' : ''} ${key === 'qr' && !model.qrReady ? 'disabled' : ''}>${label}</option>`).join('')}</select>
    </label>
    <p>Xem lại rồi tải bản nháp để chuyển cho chủ cửa hàng. Finora chưa gửi hay áp dụng thay đổi.</p>
    <div class="ip-buttons">${model.qrReady ? '<button class="btn" type="button" data-ip="reset">Đặt lại giả định</button>' : ''}
      <button type="button" class="btn primary" data-ip="preview">Xem tờ trình ${ic('arrow')}</button></div>
  </section>`;
}

function tracking(history, current) {
  const ratio = r => r.matured ? fraction(100 * r.overdue / r.matured) + '%' : 'Chưa đến hạn';
  const names = ['Mốc gốc', 'Kỳ 1', 'Kỳ 2'];
  const first = history[0], last = history[2];
  const trend = first?.matured && last?.matured ? 100 * (last.overdue / last.matured - first.overdue / first.matured) : null;
  return `<h2>Đánh giá sau hai kỳ đối soát</h2>
    <p>So sánh tỷ lệ đơn còn quá hạn trên số đơn đã hết ân hạn, tiền còn thiếu và phí COD bình quân. Chọn các kỳ có quy mô và cơ cấu tương đương.</p>
    ${history.map((r, i) => `<div class="ip-line"><span><b>${names[i]} · ${date(r.day)}</b>
      <small>${r.overdue}/${r.matured} đơn quá hạn · ${money(r.perOrder)}/đơn</small></span>
      <span class="ip-number"><b>${ratio(r)}</b><small>Còn thiếu ${money(r.late)}</small></span></div>`).join('')}
    ${last ? `<p>${trend === null ? 'Chưa đủ đơn hết ân hạn để so sánh.' :
      `Tỷ lệ kỳ 2 ${trend === 0 ? 'bằng mốc gốc' : `${trend > 0 ? 'tăng' : 'giảm'} ${fraction(Math.abs(trend), 2)} điểm phần trăm so với mốc gốc`}.`}
      Cần kiểm tra thay đổi về hãng, giá trị đơn và tỷ lệ mua thành công trước khi kết luận.</p>` :
      canRecord(history, current) ? `<button class="btn" type="button" data-ip="record">${ic('calendar')}${history.length ? 'Ghi nhận kỳ ' + history.length : 'Lưu mốc so sánh'}</button>` :
      `<p>${current ? 'Chờ ngày chốt mới để ghi nhận kỳ ' + history.length + '.' : 'Cần đủ hạn, số tiền và chứng từ đã đối chiếu để lưu mốc.'}</p>`}
    <small>Chỉ lưu số tổng hợp trên trình duyệt này, theo từng tài khoản và cửa hàng.</small>
    ${history.length ? '<button type="button" class="text-btn" data-ip="clear">Xóa mốc đã lưu</button>' : ''}
    <span role="status"></span>`;
}

function draft(shop, model, plan, s, history) {
  const action = {
    keep: 'Giữ cách thu hộ hiện tại. Rà soát lại ở kỳ kế tiếp.',
    remind: reminder + ' Thử trong hai kỳ sau khi được duyệt.',
    qr: s?.delta > 0 ?
      `Thử mời khách tự chọn QR cho khoảng ${s.share}% giá trị COD trong hai kỳ. Chỉ triển khai sau khi xác minh cả hai loại phí và được duyệt.` :
      'Xin báo giá và rà soát điều kiện áp dụng QR. Chưa có căn cứ để triển khai nhằm giảm phí.',
  };
  return [
    'TỜ TRÌNH CẢI THIỆN THU HỘ COD',
    `${shop.name} · Chốt ${date(model.day)}`,
    'Bản nháp của kế toán · Chưa gửi, chờ chủ cửa hàng xem xét.',
    '', 'Phương án đề nghị · ' + plans[plan], action[plan],
    '', 'Căn cứ đối soát',
    `${model.rows.length} đơn COD · Đã chuyển ${money(model.received)} · Trong hạn ${money(model.pending)} · Còn quá hạn ${money(model.late)}.`,
    ...model.overdue.map(r => `• ${r.id} · ${r.partner_name || r.carrier || 'Chưa rõ hãng'} · Hết ân hạn ${date(r.due_with_grace)} · ${money(r.amount_at_stake_vnd)}${model.ended.has(r.case_key) ? ' · Hồ sơ đã kết thúc' : ''}`),
    ...(model.unknown.length ? [`Còn ${model.unknown.length} đơn cần xác minh riêng.`] : []),
    ...(s ? ['', `Mô phỏng khi chuyển ${s.share}% giá trị COD (${money(s.moved)}) sang QR`,
      ...resultText(s), calculation(s, model), threshold(s), limits] : ['', 'Thiếu dữ liệu để so sánh phí COD và QR.']),
    '', 'Cần xác nhận với đối tác',
    'Hãng còn thu bao nhiêu tiền giao hàng mỗi đơn trả trước? Phí QR áp dụng cho cửa hàng, thời gian chuyển tiền và phí hoàn là bao nhiêu?',
    '', 'Kiểm tra sau hai kỳ',
    'Kế toán so sánh tỷ lệ đơn còn quá hạn trên số đã hết ân hạn, tiền còn thiếu, phí mỗi đơn và tỷ lệ khách hoàn tất mua hàng. Chỉ đối chiếu các nhóm tương đương.',
    ...history.map(r => `• ${date(r.day)} · ${r.overdue}/${r.matured} đơn quá hạn · ${money(r.late)} còn thiếu · ${money(r.perOrder)}/đơn COD`),
  ].join('\n');
}

function content(model, groups) {
  const late = model.overdue.length;
  const first = model.overdue.filter(r => r.case_key && !model.ended.has(r.case_key))
    .sort((a, b) => a.due_with_grace.localeCompare(b.due_with_grace))[0];
  const title = model.noCOD ? 'Không phát sinh thu hộ COD' : late ? 'Tiền thu hộ quá hạn' : 'Tình trạng tiền thu hộ';
  const note = model.noCOD ? 'Chưa có dữ liệu thu hộ trong kỳ này.' :
    late ? `Tại ngày chốt, ${late} đơn đã hết ân hạn còn thiếu ${money(model.late)}.` :
    model.measurable ? 'Chưa ghi nhận khoản COD còn quá hạn.' :
      'Chưa đủ dữ liệu bảng kê, cước hợp đồng hoặc sao kê tiền về để tính chênh lệch.';
  return `<div class="ip-grid">
    <div class="card ip-source">${evidence(model)}${model.rows.length ? options(model) : ''}
      ${repeatPanel(groups)}${model.rows.length ? '<section id="ip-tracking"></section>' : ''}</div>
    <div class="card ip-plan">
      <section class="ip-advice"><span>${ic('target')}${first ? 'Việc cần làm' : 'Số liệu đối soát'}</span>
        <h2>${first ? 'Đối chiếu khoản thu hộ quá hạn' : title}</h2><p>${note}</p>
        ${first ? `<button type="button" class="ip-line" data-action="case:${esc(first.case_key)}">
          <span>${esc(first.id)} · ${esc(first.carrier || first.partner_name || 'Thu hộ COD')}
          <small>Hết ân hạn ${date(first.due_with_grace)}</small></span>
          <b>${money(first.amount_at_stake_vnd)}</b>${ic('chev')}</button>` : ''}
        ${model.rows.length ? `<button type="button" class="btn primary" data-ip="prepare">Soạn tờ trình cho chủ ${ic('arrow')}</button>` : ''}
      </section>
      ${model.rows.length ? scenarioPanel(model) + planPanel(model) : '<section>' + btn('Mở Đối soát', 'go:workspace', 'inbox') + '</section>'}
    </div>
  </div>
  <dialog aria-labelledby="ip-dialog-title">
    <div class="drawer-head"><h2 id="ip-dialog-title">Tờ trình cho chủ cửa hàng</h2>
      <button class="icon-btn" type="button" aria-label="Đóng" data-ip="close">${ic('close')}</button></div>
    <div class="drawer-body"><pre></pre></div>
    <div class="drawer-actions"><button type="button" class="btn primary" data-ip="download">Tải bản nháp (.txt)</button></div>
  </dialog>`;
}

function channels(data, current) {
  const channelNames = {WEB:'Website', POS:'Tại quầy', SHOPEE:'Shopee', TIKTOK:'TikTok Shop', GRAB:'GrabFood', SFOOD:'ShopeeFood', LAZADA:'Lazada'};
  const methods = {CARD:'Thẻ', ESCROW:'Sàn giữ tiền', CASH:'Tiền mặt', COD:'Thu hộ COD', VIETQR:'VietQR', QR_GATEWAY:'QR qua cổng', TRANSFER:'Chuyển khoản'};
  const rows = (data.recommendations || []).filter(r => r.merchant_id === data.merchant_id &&
    r.release_id === current && r.freshness !== 'needs_recheck');
  if (!rows.length) return `<section class="card ip-empty"><h2>Chưa có đề xuất theo kênh trong kỳ này</h2>
    <p>Kiểm tra tiền thu hộ và các vấn đề lặp lại theo đối tác trong phần COD.</p>
    <button type="button" class="btn primary" data-ip="show-cod">Xem đối soát COD ${ic('arrow')}</button></section>`;
  const boards = Finora.components.boards;
  const excess = row => row.metrics?.open_excess_vnd?.value || 0;
  const html = rows.sort((a,b) => excess(b) - excess(a) || Number(a.decision === 'keep') - Number(b.decision === 'keep')).map(row => {
    const m = row.metrics || {}, rate = m.exception_rate;
    const { method, partner } = row.focus_segment || {};
    const segment = [methods[method] || method, partner !== method && partner].filter(s => s && s !== 'unknown').join(' · ');
    const trace = row.trace?.narrative || {};
    const ai = row.source === 'ai';
    const comparable = valid(rate?.numerator) && valid(rate.denominator) && rate.denominator > 0 && rate.numerator <= rate.denominator;
    const ratio = comparable ?
      `${rate.numerator}/${rate.denominator} đơn có vấn đề` : 'Chưa có tỷ lệ';
    const plan = Object.fromEntries(Object.entries(row.plan_vi || {}).filter(([key,value]) =>
      ai && trace['plan_vi.' + key]?.source === 'ai' && typeof value === 'string'));
    const narrative = ai && trace.rationale_vi?.source === 'ai' ? row.rationale : null;
    const checked = (items,key) => (items || []).filter((_,idx) => ai && trace[key+'.'+idx]?.source === 'ai');
    const tradeoffs = checked(row.tradeoffs_vi, 'tradeoffs_vi');
    const questions = checked(row.unknowns_for_owner, 'questions_for_owner_vi');
    const entries = (title, items) => items?.length ? `<div><b>${title}</b>${items.map(s => `<p>${esc(s)}</p>`).join('')}</div>` : '';
    const board = boards?.channelBoard(row, channelNames[row.channel] || row.channel);
    const detail = `<article class="card ip-channel">
      <section><div class="ip-title"><h2>${esc(channelNames[row.channel] || row.channel)}</h2>
        ${pill(ai ? 'Đề xuất AI' : 'Theo quy tắc', ai ? 'good' : 'neutral')}</div>
        <small>${date(row.window?.start)} – ${date(row.window?.end)} ${segment ? '· ' + esc(segment) : ''}</small>
        <p>${ratio}</p>
        ${comparable ? `<div class="ip-ratio" aria-hidden="true"><i style="width:${100*rate.numerator/rate.denominator}%"></i></div>` : ''}
        <div class="ip-line"><span>Còn thiếu</span><b>${amount(m.open_shortfall_vnd?.value)}</b></div>
        <div class="ip-line"><span>Thu thừa sau phí</span><b>${amount(m.open_excess_vnd?.value)}</b></div>
        ${m.open_excess_vnd?.value > 0 ? '<small>Đối chiếu số khách đã trả trước khi tính tiền hoàn.</small>' : ''}</section>
      <section><h3>${esc(plan.title || (narrative ? 'Căn cứ đề xuất' : 'Chưa có đề xuất AI đã kiểm chứng'))}</h3>
        ${narrative ? `<p class="os-pre">${esc(narrative)}</p>` : ''}
        ${entries('Kế toán', plan.accountant && [plan.accountant])}
        ${entries('Chủ cửa hàng', plan.owner && [plan.owner])}
        ${entries('Cách đánh giá', plan.measure && [plan.measure])}
        <details><summary>Điều kiện và cách đánh giá</summary>${entries('Điều kiện', row.conditions)}
          ${entries('Trao đổi với chủ cửa hàng', questions)}
          ${entries('Đánh đổi', tradeoffs)}
          ${ai && trace.vpbank_note_vi?.source === 'ai' && row.vpbank_note_vi ? entries('Cần xác minh với VPBank', [row.vpbank_note_vi]) : ''}</details>
      </section></article>`;
    return board ? board + boards.channelAge(row,channelNames[row.channel] || row.channel) + `<details class="rb-details"><summary>Kế hoạch, chứng từ và điều kiện áp dụng</summary>${detail}</details>` : detail;
  }).join('');
  return `${boards?.portfolio(rows, data.recommendations.length) || ''}${html}`;
}

function render() {
  return head('Đề xuất cải thiện', 'Đối chiếu số liệu, so sánh phí và soạn tờ trình cho chủ cửa hàng.') +
    '<div class="ip-page"><p role="status">Đang kiểm tra vận đơn và hồ sơ…</p></div>';
}

async function mount(root) {
  const page = root.querySelector('.ip-page'), { state, shop } = Finora.state.store;
  const mid = state.store, store = shop(), user = Finora.identity.id;
  const active = () => page.isConnected && mid === state.store && user === Finora.identity.id;
  const find = selector => page.querySelector(selector);
  let snapshot;
  try {
    snapshot = await Finora.accountantApi.request(`/api/merchants/${encodeURIComponent(mid)}/workspace`);
    const release = Finora.data.fixtures.release;
    const expected = release.releases[mid] || store.releaseId;
    if (!expected || snapshot.merchant_id !== mid || snapshot.release_id !== expected ||
        (store.releaseId && store.releaseId !== expected) || !Array.isArray(snapshot.queue) ||
        !Array.isArray(snapshot.closed ?? []) ||
        [...snapshot.queue, ...(snapshot.closed || [])].some(r => !r?.case_key ||
          (r.merchant_id && r.merchant_id !== mid) || (r.release_id && r.release_id !== expected)) ||
        !iso(snapshot.as_of) || (release.asOf && snapshot.as_of !== release.asOf.slice(0, 10))) throw new Error('release_changed');
  } catch (error) {
    if (active()) page.innerHTML = `<p role="alert">${error.message === 'release_changed' ?
      'Dữ liệu đơn và hồ sơ chưa cùng kỳ chốt. Tải lại để đồng bộ.' : 'Chưa tải được hồ sơ đối soát. Kiểm tra kết nối và thử lại.'}</p>
      ${btn('Tải lại', 'reload-overview', 'reset')}`;
    return;
  }
  if (!active()) return;
  const closed = [...(snapshot.closed || []), ...snapshot.queue.filter(r => ['resolved', 'no_action'].includes(r.status))];
  const model = summarize(store, snapshot.as_of, closed);
  page.innerHTML = `<div class="ip-context">
    <div role="group" class="ip-switch" aria-label="Loại đề xuất">
      <button type="button" aria-pressed="true" data-ip-view="channels">${ic('channels')} Theo kênh bán</button>
      <button type="button" aria-pressed="false" data-ip-view="cod">${ic('truck')} Thu hộ COD</button>
      ${!Finora.config.extendedTools || Finora.accountantApi.explicit ? '' : '<button type="button" aria-pressed="false" data-ip-view="trials">Kết quả thực tế</button>'}
    </div><span>${ic('calendar')} Chốt ${date(model.day)}</span></div><div id="ip-cod" hidden>${content(model, repeats(snapshot.queue))}</div><div id="ip-channels"></div><div id="ip-trials" hidden></div>`;
  const panel = find('#ip-channels');
  let loading = false, selected = false;
  function select(view) {
    for (const button of page.querySelectorAll('[data-ip-view]')) button.setAttribute('aria-pressed', String(button.dataset.ipView === view));
    panel.hidden = view !== 'channels';
    find('#ip-cod').hidden = view !== 'cod';
    find('#ip-trials').hidden = view !== 'trials';
  }
  page.addEventListener('click', async event => {
    const openCod = event.target.closest('[data-ip="show-cod"]');
    const choice = openCod ? find('[data-ip-view="cod"]') : event.target.closest('[data-ip-view]');
    if (!choice || !active()) return;
    selected = true;
    select(choice.dataset.ipView);
    if (openCod) choice.focus();
    if (Finora.config.extendedTools && choice.dataset.ipView === 'trials') {
      const host = find('#ip-trials');
      try {
        const { mountTracking } = await import('./strategy-tracking.js');
        if (active()) mountTracking(host, mid, snapshot.release_id, false);
      } catch {
        if (active()) host.innerHTML = '<p role="alert">Chưa tải được kết quả. Chọn lại để thử lại.</p>';
      }
    }
    if (!panel.hidden) await loadChannels();
  });
  async function loadChannels() {
    if (loading) return;
    loading = true;
    panel.innerHTML = '<p role="status">Đang đối chiếu đề xuất theo kênh…</p>';
    try {
      const response = await Finora.accountantApi.request(`/api/merchants/${encodeURIComponent(mid)}/recommendations`);
      if (!active()) return;
      if (response.merchant_id !== mid || response.release_id !== snapshot.release_id)
        throw new Error('release_changed');
      panel.innerHTML = channels(response, snapshot.release_id);
      if (!selected && model.rows.length && panel.querySelector('.ip-empty')) select('cod');
    } catch {
      if (active()) panel.innerHTML = '<p role="alert">Chưa có đề xuất đồng bộ với kỳ này. Chọn lại Theo kênh bán để thử lại.</p>';
    } finally {
      loading = false;
    }
  }
  loadChannels();
  if (!model.rows.length) return;

  const key = 'finora.cod.v1.' + JSON.stringify([user, mid, !!Finora.accountantApi.explicit]);
  const current = period(model), dialog = find('dialog');
  let history = historyFor(key), result;
  const refresh = () => { find('#ip-tracking').innerHTML = tracking(history, current); };
  function update() {
    if (!model.qrReady) return;
    const mode = find('#ip-cost').value, custom = find('#ip-custom');
    find('#ip-custom-box').hidden = mode !== 'custom';
    result = simulate(model, Number(find('#ip-share').value), mode, custom.valueAsNumber);
    const invalid = mode === 'custom' && result.retained === null;
    custom.setAttribute('aria-invalid', String(invalid));
    find('[data-ip="preview"]').disabled = invalid;
    const [title, detail] = invalid ? ['Cần nhập cước giao hàng', 'Nhập số đồng nguyên, từ 0 trở lên.'] : resultText(result);
    find('#ip-result').innerHTML = `<div class="ip-estimate ${result.delta > 0 ? 'ip-positive' : result.delta < 0 ? 'ip-negative' : ''}">
      <small>${money(result.moved)} chuyển sang QR · Khoảng ${fraction(result.orders)} đơn</small>
      <strong>${title}</strong>${feeChart(result)}<p>${detail}</p>
      ${mode === 'unknown' ? `<p class="ip-basis">Phí COD ${money(result.currentFee)} · Phí QR tham chiếu ${money(result.projected)}.
        ${threshold(result)}</p>` : ''}</div>`;
    find('#ip-formula').textContent = calculation(result, model);
  }
  refresh();
  update();
  page.addEventListener('input', update);
  page.addEventListener('click', e => {
    const op = e.target.closest('[data-ip]')?.dataset.ip;
    if (!op || !active()) return;
    if (op === 'prepare') {
      find('#ip-plan').scrollIntoView({ block: 'center' });
      find('#ip-plan').focus({ preventScroll: true });
    }
    if (op === 'reset') {
      find('#ip-share').value = '20';
      find('#ip-cost').value = 'unknown';
      find('#ip-custom').value = '';
      update();
    }
    if (op === 'record' || op === 'clear') {
      const latest = historyFor(key);
      if (op === 'clear' && !window.confirm('Xóa các mốc của cửa hàng này trên trình duyệt?')) return;
      if (op === 'record' && !canRecord(latest, current)) { history = latest; refresh(); return; }
      const next = op === 'record' ? [...latest, current] : [];
      try {
        localStorage.setItem(key, JSON.stringify(next));
        history = next;
        refresh();
        find('#ip-tracking [role="status"]').textContent = next.length ? 'Đã lưu ngày chốt ' + date(current.day) + '.' : 'Đã xóa mốc.';
      } catch {
        find('#ip-tracking [role="status"]').textContent = 'Không lưu được. Kiểm tra quyền lưu trữ của trình duyệt.';
      }
    }
    if (op === 'close') dialog.close();
    if (op === 'preview') {
      find('pre').textContent = draft(store, model, find('#ip-plan').value, result, history);
      dialog.showModal();
    }
    if (op === 'download') {
      const a = document.createElement('a');
      a.download = `Finora-COD-${mid}-${model.day}.txt`;
      a.href = URL.createObjectURL(new Blob(['\uFEFF', find('pre').textContent], { type: 'text/plain;charset=utf-8' }));
      a.click();
      setTimeout(() => URL.revokeObjectURL(a.href), 1000);
    }
  });
}

Finora.views.improvements = { render, mount, summarize, simulate, repeats, period, canRecord, draft, channels };
})(window.Finora);
