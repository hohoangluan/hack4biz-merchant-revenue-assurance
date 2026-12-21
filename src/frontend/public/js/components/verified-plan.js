import { date, esc, icon, money, paymentLabel } from '../views/owner-ui.js';
import { segmentName } from '../views/owner-impact.js';
import { bankReferences } from '../data/bank-references.js';
import { agentText, mentionsAmount, planText } from './agent-text.js';

const required = ['current_title','current','current_effect','title','owner','impact','comparison','tradeoff','measure'];
const nonempty = value => typeof value === 'string' && value.trim();

// C07 publishes a plan only after review. Never rebuild it from raw narrative fields.
export function verifiedPlan(item) {
  const plan = item?.verified_plan;
  const focus = item?.focus_segment;
  if (!plan || item.source !== 'ai' || item.stale || item.freshness === 'needs_recheck' ||
      !item.channel || plan.channel !== item.channel || !focus?.method || !focus.partner ||
      plan.method !== focus.method || plan.partner !== focus.partner ||
      (item.options?.length && !item.options.includes(item.decision)) ||
      !required.every(k => nonempty(plan[k]))) return null;
  if (item.decision === 'process_change') {
    const trial = item.process_trial;
    if (trial?.recommended !== true || !plan.code || plan.code !== trial.code ||
        trial.method !== plan.method || trial.partner !== plan.partner ||
        (trial.channel && trial.channel !== plan.channel) || item.allow_process_suggestions === false) return null;
  } else if (!['change_provider','add','drop'].includes(item.decision) || plan.code !== null) return null;
  if (plan.vpbank != null && !nonempty(plan.vpbank)) return {...plan, vpbank:null};
  return plan;
}

// The channel's selected strategy and a reviewed issue can refer to the same
// trial. Never borrow narrative or metrics from a different partner or trial.
export function issueRows(item) {
  if (!item || item.stale || item.freshness === 'needs_recheck') return [];
  const rows = [item];
  if (!Array.isArray(item.issue_plans) || item.allow_process_suggestions === false) return rows;
  for (const row of item.issue_plans) {
    if (row?.channel !== item.channel || row.decision !== 'process_change' ||
        ['merchant_id','release_id'].some(k => row[k] && row[k] !== item[k])) continue;
    const plan = verifiedPlan(row);
    if (!plan || rows.some(r => {
      const other = verifiedPlan(r);
      return other && other.method === plan.method && other.partner === plan.partner && other.code === plan.code;
    })) continue;
    const group = item.segments?.find(s => s.method === plan.method && s.partner === plan.partner &&
      (!s.channel || s.channel === item.channel));
    const same = item.focus_segment?.method === plan.method && item.focus_segment?.partner === plan.partner;
    rows.push({...row, channel_summary:item.channel_summary, metrics:group?.metrics || (same ? item.metrics : null)});
  }
  return rows;
}

export function planAttributes(plan) {
  return plan ? ` data-verified-plan data-plan-code="${esc(plan.code)}" data-plan-partner="${esc(plan.partner)}" data-plan-method="${esc(plan.method)}"` : '';
}

const count = n => Number.isSafeInteger(n) && n >= 0;
const amounts = {
  merchant_cash_shortfall:'Thiếu', merchant_cash_excess:'Thu thừa sau phí',
  accounting_adjustment:'Lệch sổ', unapplied:'Chưa phân bổ',
};

// Keep the issue's denominator and kind of amount together. Older reviewed
// titles can already contain either figure, in which case show only the other.
export function trialFigure(trial, title = '') {
  if (!trial || !Object.hasOwn(amounts,trial.dimension) || !count(trial.amount_vnd) ||
      !count(trial.affected) || !count(trial.total) || !trial.affected || trial.affected > trial.total) return null;
  const sum = mentionsAmount(title,trial.amount_vnd) ? '' : amounts[trial.dimension]+' '+money(trial.amount_vnd);
  const orders = trial.affected+'/'+trial.total;
  const inTitle = Array.from(title.matchAll(/(\d+)\s*\/\s*(\d+)\s+đơn(?!\p{L})/giu))
    .some(([,affected,total]) => affected+'/'+total === orders);
  return [sum, !inTitle && orders+' đơn'].filter(Boolean).join(' ở ');
}

export function currentState(plan, figure, extraEvidence = null) {
  if (!plan) return figure ? `<h3>${esc(figure)}</h3>` : '';
  const cause = `<p><b>Vấn đề</b> · ${planText(plan,'current')}</p>`;
  return `<div data-plan-current><h3>${planText(plan,'current_title')}</h3>
    ${figure ? `<p class="rb-figure" data-plan-evidence>${agentText(figure)}</p>` : ''}
    ${extraEvidence ? '' : cause}
    <p><b>Ảnh hưởng</b> · ${planText(plan,'current_effect')}</p>
    ${extraEvidence ? `<details class="od-more"><summary>Vấn đề và số liệu${esc(extraEvidence.label)}</summary>
      ${cause}${extraEvidence.html}</details>` : ''}</div>`;
}

export function planFees(plan) {
  const fee = plan?.fee_comparison;
  if (!fee || fee.pricing_basis !== 'same_orders_contract_replay' || !nonempty(fee.source) ||
      fee.from_partner !== plan.partner || fee.method !== plan.method || !nonempty(fee.to_partner) ||
      fee.from_partner === fee.to_partner || fee.to_partner === 'unknown' || !count(fee.count) || fee.count < 2 ||
      !count(fee.from_fee_vnd) || !count(fee.to_fee_vnd)) return '';
  const price = key => paymentLabel(fee[key+'_partner'],'partner')+' '+money(fee[key+'_fee_vnd']);
  return `Phí cho cùng ${fee.count} đơn · ${price('from')} → ${price('to')} · ${fee.source} · Trước chi phí chuyển đổi`;
}

// Use the catalog URL, never a link parsed out of an agent response.
function bankSource(plan) {
  const ref = plan.vpbank_reference, catalog = bankReferences.MerchantQR;
  if (!catalog || ref?.product !== 'MerchantQR' || ref.fit !== 'different_payment_flow' ||
      ref.alternative_method !== 'VIETQR' || ref.source !== catalog.url || ref.as_of !== catalog.from_date ||
      !catalog.url.startsWith('https://www.vpbank.com.vn/')) return '';
  return `<a data-plan-vpbank-source href="${esc(catalog.url)}" target="_blank" rel="noopener noreferrer">Nguồn VPBank · ${esc(ref.product)} · ${date(ref.as_of)} ↗</a>`;
}

export function proposal(plan, accountant = false, compact = false) {
  const fees = planFees(plan);
  const task = accountant && nonempty(plan.accountant);
  const benefits = `<div class="rb-benefits"><b>Lợi ích</b><ul><li data-plan-impact>${planText(plan,'impact')}</li><li data-plan-comparison>${planText(plan,'comparison')}</li></ul></div>`;
  const risk = `<div class="rb-tradeoff"><b>Rủi ro</b><ul><li data-plan-tradeoff>${planText(plan,'tradeoff')}</li></ul></div>`;
  return `<div class="rb-improve">
    <div class="rb-kicker">${icon('spark')} Đề xuất AI${accountant ? ' · Phòng ngừa ở kỳ tới' : ''}</div>
    <h4>${planText(plan,'title')}</h4>
    ${task ? `<p data-accountant-step><b>Việc kế toán cần làm</b> · ${planText(plan,'accountant')}</p>` : ''}
    <p data-owner-rule><b>${task ? 'Giải pháp cho cả nhóm' : 'Giải pháp'}</b> · ${planText(plan,'owner')}</p>
    ${compact ? `<details class="od-more"><summary>Lợi ích so với hiện tại</summary>
      <div class="rb-outcomes">${benefits}</div></details>${risk}` :
      `<div class="rb-outcomes">${benefits}${risk}</div>`}
    ${fees ? `<p class="rb-plan-fees" data-plan-fees>${agentText(fees)}</p>` : ''}
    <p class="rb-measure"><b>Cách đo</b> · ${planText(plan,'measure')}</p>
  </div>${plan.vpbank ? `<aside class="rb-plan-bank" data-plan-vpbank>
    <div class="rb-kicker">${icon('channels')} Phương án VPBank</div><p>${planText(plan,'vpbank')}</p>${bankSource(plan)}</aside>` : ''}`;
}

function totals(row) {
  if (!count(row?.order_count)) return '';
  return [row.order_count+' đơn', count(row.sales_revenue_vnd) && 'Doanh thu '+money(row.sales_revenue_vnd),
    count(row.exception_orders) && row.exception_orders<=row.order_count && row.exception_orders+' đơn có vấn đề']
    .filter(Boolean).join(' · ');
}

export function channelSummary(item) {
  const data = item?.channel_summary, total = totals(data);
  if (!total || (data.channel && data.channel !== item.channel)) return '';
  const groups = (Array.isArray(data.partners) ? data.partners : []).flatMap(row => {
    if (!row?.method || !row.partner || !totals(row)) return [];
    const label = segmentName({channel:item.channel,focus_segment:row});
    return label ? [`<div><b>${esc(label)}</b><br>${esc(totals(row))}</div>`] : [];
  });
  return `<div class="rb-channel-summary"><b>Toàn kênh</b> · ${esc(total)}
    ${groups.length > 1 ? `<details><summary>Xem ${groups.length} nhóm thanh toán</summary>${groups.join('')}</details>` : ''}</div>`;
}

export function approvedRationale(item) {
  if (item?.source !== 'ai' || item.stale || item.freshness === 'needs_recheck' ||
      typeof item.approved_rationale !== 'string' || !item.approved_rationale.trim()) return '';
  return item.decision === 'keep' || verifiedPlan(item) ? item.approved_rationale : '';
}

export function reviewedResponse(row, agent) {
  const receipt = row?.trace?.decision_review;
  return row?.source === 'ai' && receipt?.agent === agent && receipt.mode === 'enforce' &&
    receipt.verdict === 'pass' && receipt.blocking === false && !receipt.error;
}
