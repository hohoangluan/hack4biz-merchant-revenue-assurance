import { channelBoard, channelAge } from '../components/recommendation-board.js';
import { overview, trialSummary } from './owner-opportunities.js';
import { evidence, impact, segmentName } from './owner-impact.js';
import { actionSteps, agentPlan, badge, card, date, decisions, empty, esc, head, icon, money, rate } from './owner-ui.js';

import { onTime, timingSummary } from './owner-timing.js';
const unknown = '<span class="oc-unknown">Chưa đủ dữ liệu</span>';

function settlement(row) {
  const { settlement_min_bd: low, settlement_max_bd: high, settlement_samples: samples } = row;
  if (![low, high, samples].every(Number.isFinite) || samples < 1) return unknown;
  return `${low === high ? low : `${low}–${high}`} ngày<small>${samples} đơn</small>`;
}

function channelName(row, selected) {
  const { order_count: total, exception_orders: flagged } = row;
  const known = Number.isInteger(total) && total > 0 && Number.isInteger(flagged);
  return `<span class="oc-name">
    <span class="oc-marker">${selected ? icon('check') : ''}</span>
    <span>${esc(row.label)}${known ? `<small>${flagged}/${total} đơn có vấn đề</small>` : ''}</span>
  </span>`;
}

function comparison(list, current, summary = false) {
  const hasTiming = list.some(row => 'on_time' in row || 'on_time_samples' in row || 'settlement_samples' in row);
  const peak = Math.max(0, ...list.map(row => Number.isFinite(row.sales_vnd) ? row.sales_vnd : 0));
  const columns = [
    ['Doanh thu', row => money(row.sales_vnd) + (peak > 0 && Number.isFinite(row.sales_vnd)
      ? `<span class="oc-bar" aria-hidden="true"><i style="width:${Math.max(0, row.sales_vnd / peak * 100)}%"></i></span>`
      : '')],
    ['Đã về', row => money(row.received_vnd)],
    ['Phí thanh toán', row => Number.isFinite(row.fee_bps)
      ? `${rate(row.fee_bps)}<small>${money(row.fee_vnd)}</small>`
      : unknown],
  ];
  if (hasTiming) columns.push(['Tiền về sau', settlement], ['Đúng hạn', onTime]);

  const rows = list.map((row, index) => `
    <button type="button" class="ow-entry oc-row${!summary && row === current ? ' chosen' : ''}" data-ow="channel"
      data-index="${index}" aria-pressed="${!summary && row === current}">
      ${channelName(row, !summary && row === current)}
      ${columns.map(([title, render]) => `<span class="oc-value"><span class="oc-label">${title}</span>${render(row)}</span>`).join('')}
    </button>`).join('');
  const feeSample = Number.isFinite(current.fee_base_vnd) && current.fee_base_vnd > 0
    ? `${esc(current.label)} · Phí ${money(current.fee_vnd)} trên ${money(current.fee_base_vnd)} từ ${esc(current.fee_samples)} giao dịch.`
    : `${esc(current.label)} · Chưa đủ dữ liệu để tính phí thanh toán.`;
  return `<section class="ow-card oc-comparison${hasTiming ? '' : ' oc-compact'}" aria-labelledby="oc-title">
    <header class="ow-section"><h2 id="oc-title">So sánh các kênh</h2><span class="ow-meta">Chọn kênh để xem đề xuất</span></header>
    <div class="oc-row oc-head" aria-hidden="true"><span>Kênh bán</span>${columns.map(([title]) => `<span>${title}</span>`).join('')}</div>
    ${rows}
    <details class="oc-basis">
      <summary>${icon('info')}${hasTiming ? 'Cách tính thời gian, tỷ lệ đúng hạn và phí' : 'Cách tính và số mẫu'}${icon('chevron')}</summary>
      <p>${feeSample} Phí thanh toán chỉ tính trên các giao dịch có dữ liệu phí.</p>
      <p>Doanh thu tính theo ngày đặt đơn. Tiền đã về tính theo ngày ghi có. Chênh lệch giữa hai số có thể do phí hoặc lịch thanh toán.</p>
      ${hasTiming ? `<p>Thời gian về tính bằng ngày làm việc, theo trung vị của từng nhóm đối tác và phương thức thu. Nếu kênh có nhiều nhóm, khoảng hiển thị là từ trung vị thấp nhất đến cao nhất.</p>
      <p>${esc(current.on_time?.basis || 'Chưa đủ dữ liệu để xác định tỷ lệ đúng hạn.')} Thận trọng khi so sánh kênh có ít đơn.</p>` : ''}
    </details>
  </section>`;
}

function source(item, key) {
  const origin = item.narrative?.[key]?.source ?? item.source;
  return badge(origin === 'ai' ? 'AI' : origin === 'fallback' || origin === 'rules' ? 'Quy tắc' : 'Chưa rõ nguồn');
}

function prose(item, rows, key) {
  return (rows ?? []).map((line, idx) => `<p>${source(item, `${key}.${idx}`)} ${esc(line)}</p>`).join('');
}

export function trialPlan(item, label, shop, metrics, choice) {
  const decision = choice || item.selected || item.decision;
  if (!Object.hasOwn(decisions, decision)) return '';
  const trial = decision === 'process_change' && item.process_trial;
  const scope = [label, segmentName(trial ? {focus_segment:trial} : item)].filter(Boolean).join(' · ');
  const recommended = decision === item.decision;
  const plan = trial || (recommended ? agentPlan(item) : {});
  const steps = actionSteps(plan);
  const note = [shop,scope,date(metrics.start)+' – '+date(metrics.end),decisions[decision],
    plan.title,trial && trialSummary(trial),steps.copy].filter(Boolean).join('\n');
  return `<div class="oc-trial">
    ${trial ? `<h2>Thử ở kỳ sau · ${esc(trial.title)}</h2>
      <p class="ow-sub">${esc(scope)} · ${esc(trialSummary(trial))}</p>
      <p>Đối chiếu thêm ${esc(trial.other_orders)} đơn còn lại trong nhóm. ${trial.dimension === 'accounting_adjustment'
        ? 'Đây là chênh lệch trên sổ.' : trial.dimension === 'unapplied' ? 'Tiền đã ghi có, cần ghép đúng đơn.' :
          'Chưa xác định bên gây chênh lệch hay số tiền có thể thu hồi.'}</p>` :
      steps.html || !recommended ? `<h2>${esc(recommended ? 'Kế hoạch thực hiện' : decisions[decision])}</h2>` : ''}
    ${steps.html || `<p class="ow-sub">${recommended ? 'Chưa có kế hoạch AI đã kiểm chứng.' :
      'Bạn đang xem lựa chọn khác với đề xuất ban đầu. Kế hoạch cũ chỉ áp dụng cho phương án ban đầu.'}</p>`}
    <button type="button" class="ow-link" data-copy-request="${esc(note)}">${icon('doc')} ${steps.html ? 'Sao chép kế hoạch' : 'Sao chép lựa chọn'}</button>
    <div class="oc-copy" role="status"></div>
  </div>`;
}

function proposal(item, label, shop, metrics) {
  const scope = [label, segmentName(item)].filter(Boolean).join(' · ');
  const verified = item.source === 'ai' && item.narrative?.rationale_vi?.source === 'ai';
  const extra = item.tradeoffs_vi?.map((line, index) => line === item.drawback ? '' :
    `<p>${source(item, 'tradeoffs_vi.' + index)} ${esc(line)}</p>`).join('');
  return `<section class="ow-card oc-proposal">
    <div class="ow-section"><h2>${icon('growth')} ${esc(scope)}</h2>${source(item, 'rationale_vi')}</div>
    <h3 class="ow-title">${esc((item.channel_decision ? 'Kế hoạch đối chiếu' : null) || agentPlan(item).title || (verified || item.demo ? decisions[item.decision] : null) || 'Chưa có đề xuất AI')}</h3>
    ${verified || item.channel_decision ? `<p>${esc(item.rationale)}</p>` : '<p>Chưa có giải thích AI đã kiểm chứng.</p>'}
    ${evidence(item)}
    ${item.metrics?.open_excess_vnd?.value > 0 ? `<p class="ow-foot">Thu thừa sau phí là số đối chiếu. Xác minh số tiền khách đã trả trước khi hoàn.</p>
      <button type="button" data-ow="refunds" class="ow-link">Xem khoản cần hoàn của cửa hàng ${icon('arrow')}</button>` : ''}
    ${item.process_trial && !item.process_trial.recommended ? `<details class="oc-more">
      <summary>Thử thêm · ${esc(item.process_trial.title)}${icon('chevron')}</summary>
      ${trialPlan(item, label, shop, metrics, 'process_change')}</details>` : ''}
    <details class="oc-more"><summary>Chi tiết kế hoạch ${icon('chevron')}</summary><div id="oc-trial">${trialPlan(item, label, shop, metrics)}</div></details>
    ${extra ? `<details class="oc-more"><summary>Điều cần cân nhắc${icon('chevron')}</summary>${extra}</details>` : ''}
    ${item.condition ? `<p class="ow-foot">${badge('Điều kiện áp dụng')} ${esc(item.condition)}</p>` : ''}
  </section>`;
}

function alternative(item) {
  const focus = item.focus_segment;
  const primary = item.vpbank;
  const rows = item.vpbank_comparisons ?? (primary ? [primary] : []);
  const same = row => focus && row.method === focus.method && row.partner === focus.partner;
  const cash = focus?.method === 'CASH';
  const details = rows.filter(row => !row.channel || row.channel === item.channel).map((row, index) => {
    const fee = row.incumbent_fee_bps;
    const days = row.incumbent_settlement_days;
    const observed = [Number.isFinite(fee?.value) && Number.isInteger(fee.sample_size) && `Phí ${rate(fee.value)} trên ${fee.sample_size} giao dịch`,
      Number.isFinite(days?.value) && Number.isInteger(days.sample_size) && `tiền về sau ${days.value} ngày làm việc (trung vị ${days.sample_size} đơn)`]
      .filter(Boolean).join(' · ');
    const conditions = Array.isArray(row.when_better) ? row.when_better.join(' ') : row.when_better;
    const sources = (row.sources ?? []).map(s => typeof s === 'string' ? s : `${s.path} (${s.observed_on})`);
    const rail = segmentName({focus_segment:row});
    const count = Number.isInteger(row.order_count) ? ` · ${row.order_count} đơn` : '';
    const title = [rail + count, row.product].filter(Boolean).join(' ↔ ');
    const note = same(row) && item.narrative?.vpbank_note_vi?.source === 'ai' && item.vpbank_note_vi;
    return `<details class="oc-rail" ${same(row) || !index ? 'open' : ''}>
      <summary>${esc(title)}${icon('chevron')}</summary>
      ${observed ? `<p><b>Nhóm hiện tại</b> · ${esc(observed)}</p>` : ''}
      <p>${esc(row.comparison)}</p>
      <p><b>Khi nào phù hợp hơn?</b> ${esc(conditions)}</p>
      ${note ? `<p>${source(item, 'vpbank_note_vi')} ${esc(note)}</p>` : ''}
      <small>${sources.map(esc).join(' · ')}</small>
    </details>`;
  }).join('');
  if (!details && !cash) return card('Phương án VPBank', empty('Chưa có phương án thay thế có thể so sánh cho kênh này.'));
  return `<section class="ow-card ow-bank oc-alt">
    <div class="ow-section"><h2>Phương án VPBank</h2>${badge('Chưa có báo giá')}</div>
    ${cash ? `<p><b>Tiền mặt · ${esc(item.metrics?.order_count?.value)} đơn</b> · Cửa hàng tự thu tiền. Không so với dịch vụ số.</p>` : ''}
    ${details ? '<p class="ow-sub">So riêng từng nhóm thanh toán. Phí và thời gian tiền về của VPBank chưa được xác nhận. Số liệu hiện tại chỉ thuộc dữ liệu giả lập.</p>' : ''}
    ${details}
  </section>`;
}

function preferences(item, label) {
  // Keep the original indices for the owner context command.
  const ordered = item.questions.map((question, index) => ({ question, index }))
    .sort((a, b) => Number(b.question.field === 'goal') - Number(a.question.field === 'goal'));
  const fields = ordered.map(({ question, index }) => `
    <label class="ow-field">${esc(question.label)}
      <select name="answer-${index}">
        ${question.choices.some(choice => choice.value === null) ? '' : `<option value="" ${question.answer != null ? 'disabled' : ''}>Chưa xác nhận</option>`}
        ${question.choices.map((choice, option) => `<option value="${option}" ${choice.value === question.answer ? 'selected' : ''}>${esc(choice.label)}</option>`).join('')}
      </select>
    </label>`);
  return `<section class="ow-card oc-options">
    <div class="ow-section"><h2>Ưu tiên của cửa hàng</h2>${badge(label)}</div>
    <form id="ow-context">
      ${fields[0] || ''}
      ${fields.length > 1 ? `<details class="oc-constraints"><summary>Điều kiện có thể thay đổi${icon('chevron')}</summary>
        <div class="oc-fields">${fields.slice(1).join('')}</div></details>` : ''}
      <button class="ow-btn" ${!item.questions.length ? 'disabled' : ''}>Cập nhật đề xuất</button>
    </form>
    <details class="oc-more">
      <summary>Điều Finora không biết${icon('chevron')}</summary>
      <p class="ow-foot">Chi phí chuyển đổi và khả năng đối chiếu từng giao dịch cần được xác nhận riêng.</p>
      ${prose(item, item.questions_for_owner_vi, 'questions_for_owner_vi')}
    </details>
  </section>`;
}

function strategy(item, label) {
  return `<section class="ow-card oc-strategy">
    <header class="ow-section"><h2>Quyết định của bạn</h2></header>
    <form id="ow-strategy">
      ${item.selected ? badge(`Đã chọn: ${decisions[item.selected]}`, 'green') : ''}
      <label class="ow-field">Chiến lược cho ${esc(label)}
        <select name="decision" required ${item.options.length ? '' : 'disabled'}>
          <option value="">${item.options.length ? 'Chọn một chiến lược' : 'Cần cập nhật đề xuất'}</option>
          ${item.options.map(value => `<option value="${esc(value)}" ${value === item.selected ? 'selected' : ''}>${esc(decisions[value] || value)}</option>`).join('')}
        </select>
      </label>
      <p class="ow-sub">Lựa chọn chỉ được lưu trong Finora. Kênh thu và dịch vụ hiện tại vẫn giữ nguyên.</p>
      <button class="ow-btn primary" ${item.options.length ? '' : 'disabled'}>Lưu chiến lược${icon('check')}</button>
    </form>
  </section>`;
}

// Check potential excess charges before operational improvements and other shortfalls.
export function preferredChannel(metrics, recs, key) {
  const selected = metrics.channels.find(channel => channel.channel === key);
  if (selected) return selected;
  const candidates = recs.items.filter(item => !item.stale && metrics.channels.some(row => row.channel === item.channel));
  const excess = item => item.metrics?.open_excess_vnd?.value || 0;
  const amount = item => item.metrics?.open_shortfall_vnd?.value || 0;
  candidates.sort((a,b) => excess(b) - excess(a) || Number(a.decision === 'keep') - Number(b.decision === 'keep') || amount(b) - amount(a));
  return metrics.channels.find(channel => channel.channel === candidates[0]?.channel) || metrics.channels[0];
}

export function prevention(metrics, recs, key, shopName, view = 'overview') {
  const list = metrics.channels;
  const metric = preferredChannel(metrics, recs, key);
  if (view === 'overview' || !metric || metric.channel !== key)
    return overview(metrics, recs, metric, shopName, metric ? comparison(list, metric, true) : empty('Chưa có dữ liệu kênh.'));
  const back = `<a class="ow-link oo-back" href="#owner-prevention">${icon('arrow')} Tất cả phương án</a>`;
  const title = view === 'fees' ? 'Chi phí và thời gian nhận tiền' : view === 'growth' ? 'Mục tiêu doanh thu' : 'Phương án cho ' + metric.label;
  const heading = back + head(title, `${shopName} · ${date(metrics.start)} – ${date(metrics.end)}`);
  const item = recs.items.find(row => row.channel === metric.channel);
  let plan;
  if (!item || item.stale) {
    plan = card('Chưa có đề xuất hiện hành', empty(item?.stale
      ? 'Dữ liệu đã thay đổi. Cần chạy lại phân tích trước khi chọn chiến lược.'
      : 'Finora chưa có đề xuất đã phát hành cho kênh này.'));
  } else {
    const settings = recs.version == null
      ? card('Thông tin bổ sung', empty('Đây là bản tư vấn chỉ đọc. Chưa có phiên bản cho phép ghi lựa chọn.'))
      : preferences(item, metric.label) + strategy(item, metric.label);
    const choices = `<div class="oc-decision">${proposal(item, metric.label, shopName, metrics)}
        <div class="ow-stack">${settings}</div>
      </div>`;
    const simulation = item.focus_segment?.method === 'CASH' && view === 'plan'
      ? impact(item, metric.label, 'growth') : impact(item, metric.label, view);
    const bank = alternative(item);
    if (view === 'plan') plan = channelBoard(item,metric.label) + timingSummary([metric]) + channelAge(item,metric.label) + choices + bank +
      (simulation ? `<details class="ow-card rb-details"><summary>Kịch bản giả định</summary>${simulation}</details>` : '');
    else {
      const link = `<a class="ow-btn primary" href="#owner-prevention/${encodeURIComponent(key)}/plan">Xem đề xuất cho ${esc(metric.label)} ${icon('arrow')}</a>`;
      const advice = view === 'growth'
        ? '<h2>Cách đọc mục tiêu</h2><p>Số đơn cần thêm dựa trên giá trị trung bình mỗi đơn trong kỳ. Chưa tính giá vốn và chi phí bán hàng.</p>'
        : '<h2>Cách đọc kịch bản</h2><p>Phí là chi phí theo năm. Vốn dùng sớm hơn là khoản một lần, được tính riêng.</p>';
      plan = `<div class="oi-impact">${simulation || card('Chưa đủ dữ liệu', empty('Cần thêm giao dịch để thử phương án này.'))}
        <section class="ow-card oo-advice">${advice}${link}</section></div>${view === 'fees' ? bank : ''}`;
    }
  }
  const reminders = recs.reminders?.length ? `<details class="ow-card wm-box" open>
    <summary>Ghi nhớ khi chọn phương án · ${esc(shopName)}</summary>
    ${recs.reminders.map(row => `<div><p>${esc(row.statement)}</p><small class="wm-help">Đã xác nhận bởi ${esc(row.confirmed_by)}${row.valid_to ? ' · Đến ' + date(row.valid_to.slice(0, 10)) : ''}</small></div>`).join('')}
    <p class="wm-help">Ghi nhớ để bạn tham khảo. Chọn mục tiêu trong Ưu tiên của cửa hàng để thay đổi đề xuất.</p>
  </details>` : '';
  return heading + reminders + `<div class="ow-split oc-view"><div class="ow-stack" id="oc-plan">${plan}</div></div>`;
}
