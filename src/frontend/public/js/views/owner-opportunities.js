import { heading as boardHeading, portfolio, channelBoard } from '../components/recommendation-board.js';
import { agentPlan, esc, date, icon, money, decisions, head, badge, card, empty } from './owner-ui.js';
import { timingSummary } from './owner-timing.js';
import { segmentName, targetFor } from './owner-impact.js';

const pct = value => value.toLocaleString('vi-VN', { maximumFractionDigits: 2 });
const detail = (row, view = 'plan') => `#owner-prevention/${encodeURIComponent(row.channel)}/${view}`;
const scope = (row, item) => [row.label, segmentName(item)].filter(Boolean).join(' · ');

export function trialSummary(trial) {
  const label = { accounting_adjustment:'Lệch sổ', merchant_cash_shortfall:'Chênh lệch', unapplied:'Chờ ghép đơn' };
  return [trial.affected + '/' + trial.total + ' đơn', trial.events + ' ' + trial.event_unit,
    (label[trial.dimension] || 'Cần kiểm tra') + ' ' + money(trial.amount_vnd)].join(' · ');
}

function action(item) {
  if (!item || item.stale) return 'Cập nhật phân tích';
  if (item.process_trial?.recommended) return 'Giữ kênh · ' + item.process_trial.title;
  if (item.channel_decision) return boardHeading(item);
  return agentPlan(item).title || (item.source === 'ai' || item.demo ? decisions[item.decision] : null) || 'Chưa có đề xuất AI';
}

function caption(item) {
  if (!item || item.stale) return empty('Chưa có đề xuất phù hợp với dữ liệu hiện tại.');
  if (item.process_trial?.recommended) return `<div class="oo-fact">${esc(trialSummary(item.process_trial))}</div>
    <p>${esc(item.process_trial.accountant)}</p>`;
  const short = item.metrics?.open_shortfall_vnd?.value;
  const excess = item.metrics?.open_excess_vnd?.value;
  const facts = [short > 0 && 'Còn thiếu ' + money(short), excess > 0 && 'Thu thừa sau phí ' + money(excess)]
    .filter(Boolean).join(' · ');
  const verified = item.source === 'ai' && item.narrative?.rationale_vi?.source === 'ai';
  return (facts ? `<div class="oo-fact">${facts}</div>` : '') +
    `<p>${esc(verified || item.channel_decision ? item.rationale : 'Chưa có giải thích AI đã kiểm chứng cho kênh này.')}</p>`;
}

function proof(row, item) {
  const trial = item.process_trial?.recommended && item.process_trial;
  const m = trial ? {numerator:trial.affected, denominator:trial.total} : item.metrics?.match_rate;
  const matched = m?.denominator > 0 && Number.isInteger(m.numerator);
  const noIssues = Number.isInteger(row.order_count) && row.order_count > 0 && Number.isInteger(row.exception_orders);
  const whole = matched ? m.denominator : noIssues ? row.order_count : row.on_time_samples;
  const count = matched ? m.numerator : noIssues ? whole - row.exception_orders : row.on_time_count;
  if (!(Number.isInteger(whole) && whole > 0 && Number.isInteger(count) && count >= 0 && count <= whole)) return '';
  const ratio = Math.round(count * 1000 / whole) / 10;
  const title = trial ? 'Đơn cần kiểm tra' : matched ? 'Tỷ lệ khớp' : noIssues ? 'Đơn không có vấn đề' : 'Tiền về đúng hạn';
  const sample = matched ? segmentName(item) || row.label : noIssues ? 'Toàn kênh ' + row.label :
    `${row.label} · Đã nhận đủ tiền và có ngày dự kiến`;
  return `<div class="oo-proof">
    <div class="oo-ring"><svg aria-hidden="true" viewBox="0 0 160 139" fill="none">
      <g transform="rotate(135 80 80)">
        <path d="M152 80 A72 72 0 1 1 80 8" stroke="var(--mint)" stroke-width="9" stroke-dasharray=".4 1.6" pathLength="76"/>
        <circle cx="80" cy="80" r="58" stroke="var(--pine)" stroke-width="14" pathLength="100" stroke-dasharray="75 100"/>
        <circle cx="80" cy="80" r="58" stroke="var(--apricot)" stroke-width="14" pathLength="100" stroke-dasharray="${75*count/whole} 100"/>
      </g>
    </svg><b>${pct(ratio)}%</b></div>
    <div><span>${title}</span><strong>${count}/${whole} đơn</strong><small>${esc(sample)}</small></div>
  </div>`;
}

function suggestion(row, item) {
  const alert = item && !item.stale && (item.metrics?.open_shortfall_vnd?.value > 0 || item.metrics?.open_excess_vnd?.value > 0);
  const sales = !item?.stale && item?.metrics?.sales_revenue_vnd;
  const symbol = alert ? 'warn' : row.channel === 'store' ? 'shop' : 'channels';
  return `<a class="ow-card oo-tile" href="${detail(row)}">
    <div class="oo-kicker"><span>${icon(symbol)}</span>${esc(row.label)}${item?.selected ? badge('Đã lưu','green') : ''}</div>
    <h3>${esc(action(item))}</h3>
    ${!alert && sales?.value > 0 && sales.sample_size > 0 ? `<p>${money(sales.value)} từ ${sales.sample_size} đơn · ${esc(segmentName(item) || row.label)}</p>` : ''}
    ${caption(item)}
    <span class="oo-tile-link">Xem phương án ${icon('arrow')}</span>
  </a>`;
}

function models(items) {
  const fees = items.map(({row, item}) => {
    const base = item.scenarios?.find(sc => sc.name === 'base' && sc.status === 'conditional');
    return { row, item, amount: base?.metrics.annual_fee_savings_vnd?.value, delta: base?.metrics.fee_delta_bps?.value };
  }).filter(p => p.amount > 0 && p.delta > 0).sort((a,b) => b.amount - a.amount)[0];
  const sales = items.map(({row,item}) => ({row, item, sales: item.metrics?.sales_revenue_vnd}))
    .filter(p => targetFor(p.sales, 10)).sort((a,b) => b.sales.value - a.sales.value)[0];
  const feeCard = !fees ? '' : `<a class="ow-card oo-tile oo-fees" href="${detail(fees.row, 'fees')}">
    <div class="oo-kicker"><span>${icon('coins')}</span>Giả định về phí</div>
    <h3>Nếu phí thanh toán giảm</h3>
    <p>${esc(scope(fees.row, fees.item))}</p>
    <strong><small>Có thể tiết kiệm </small>${money(fees.amount)} <small>/ năm</small></strong>
    <p>Nếu phí giảm ${pct(fees.delta/100)} điểm %. Chưa có báo giá.</p>
    <span class="oo-tile-link">Thử các kịch bản ${icon('arrow')}</span>
  </a>`;
  const goalCard = !sales ? '' : `<a class="ow-card oo-tile oo-growth" href="${detail(sales.row, 'growth')}">
    <div class="oo-kicker"><span>${icon('growth')}</span>Mục tiêu thử</div>
    <h3>Giả định doanh thu tăng 10%</h3>
    <p>${esc(scope(sales.row, sales.item))}</p>
    <strong>Cần thêm ${targetFor(sales.sales, 10).orders} đơn</strong>
    <p>Trong kỳ dài tương đương, nếu mỗi đơn trung bình vẫn là ${money(Math.round(sales.sales.value / sales.sales.sample_size))}.</p>
    <span class="oo-tile-link">Thử mục tiêu khác ${icon('arrow')}</span>
  </a>`;
  return feeCard + goalCard;
}

export function overview(metrics, recs, preferred, shopName, compare) {
  const items = metrics.channels.map(row => ({row, item: recs.items.find(r => r.channel === row.channel)}));
  const fresh = items.filter(p => p.item && !p.item.stale);
  const lead = fresh.find(p => p.row === preferred) || fresh[0];
  const saved = fresh.filter(p => p.item.selected);
  const button = `<button type="button" class="ow-btn" data-compare aria-expanded="false" aria-controls="oc-compare">${icon('channels')} So sánh số liệu</button>`;
  const heading = head('Cải tiến vận hành',
    `${shopName} · Dữ liệu ${date(metrics.start)} – ${date(metrics.end)}`, button);
  const extended = globalThis.window?.Finora?.config?.extendedTools;
  const extras = extended ? '<div data-strategy-tracking></div><div data-adviser></div>' : '';
  const top = heading + portfolio(fresh.map(p => p.item),items.length, timingSummary(metrics.channels)) + `<div id="oc-compare" class="oc-view" hidden>${compare}</div><div id="oo-base">`;
  if (!lead) return top + card('Chưa có đề xuất hiện hành', empty('Cần phân tích dữ liệu mới trước khi chọn phương án cho cửa hàng.')) + '</div>' + extras;
  const {row, item} = lead;
  const alternatives = items.filter(p => p !== lead);
  const tools = extended && models(fresh);
  const board = channelBoard(item,row.label);
  const leadCard = board ? `<div class="oo-lead rb-lead">${board}
    <a href="${detail(row)}" class="ow-btn">Xem phương án ${icon('arrow')}</a>
    ${item.metrics?.open_excess_vnd?.value > 0 ? `<button type="button" data-ow="refunds" class="ow-link">Xem khoản cần hoàn ${icon('arrow')}</button>` : ''}</div>` : `<section class="oo-lead">
    <div class="oo-copy">
      <div class="oo-kicker"><span>${icon('growth')} ${item.source === 'ai' ? 'Ưu tiên trước' : 'Số liệu đối soát'}</span>${esc(scope(row, item))}</div>
      <h2>${esc(action(item))}</h2>${caption(item)}
      <a href="${detail(row)}" class="ow-btn">Xem phương án ${icon('arrow')}</a>
      ${item.metrics?.open_excess_vnd?.value > 0 ? `<button type="button" class="oo-refunds" data-ow="refunds">Xem khoản cần hoàn ${icon('arrow')}</button>` : ''}
      <small>${item.source === 'ai' && item.narrative?.rationale_vi?.source === 'ai' ? 'Đề xuất từ AI' : item.channel_decision ? 'Đề xuất theo quy tắc' : 'Cần kiểm tra nguồn'}</small>
    </div>
    ${proof(row,item)}
  </section>`;
  return top + leadCard + `<div class="oo-groups ${alternatives.length === 1 ? 'oo-single' : ''}">
    ${alternatives.length ? `<section class="oo-others"><h2>Phương án khác</h2><div class="oo-grid">${alternatives.map(p => suggestion(p.row,p.item)).join('')}</div></section>` : ''}
    ${tools ? `<details class="oo-others rb-details"><summary>Tính thử trước khi quyết định</summary><div class="oo-grid">${tools}</div></details>` : ''}
  </div>
  ${saved.length ? `<section class="ow-card oo-saved"><h2>Chiến lược đã lưu</h2>
    <p class="ow-sub">Các lựa chọn được lưu tại Finora. Dịch vụ thanh toán vẫn giữ nguyên.</p>
    ${saved.map(p => `<a href="${detail(p.row)}">${icon('check')}${esc(p.row.label)} · ${esc(decisions[p.item.selected])}${icon('chevron')}</a>`).join('')}
  </section>` : ''}</div>` + extras;
}
