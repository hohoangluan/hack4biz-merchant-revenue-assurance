// Agent choices can only reorder local fields and select phrases.
import { esc, icon, money, rate } from '../views/owner-ui.js';
import { segmentName } from '../views/owner-impact.js';

const cases = {
  claim:['claim','Đề nghị tra soát với','Xác minh khoản thu với','Giá trị tra soát'],
  refund:['refund','Đề nghị hoàn khách','Xác minh trước khi hoàn khách','Hoàn theo giao dịch gốc'],
  wait_and_recheck:['wait','Chờ đến','Chưa cần xử lý · Kiểm lại','Đang về sau phí'],
  request_data:['evidence','Đề nghị','Hỏi','Cần xác minh'],
  book_correction:['books','Đề nghị điều chỉnh sổ','Đối chiếu trước khi sửa sổ','Giá trị điều chỉnh'],
  chargeback_response:['response','Chuẩn bị phản hồi','Xác minh hạn phản hồi','Giá trị tra soát'],
  no_action:['monitor','Chưa cần xử lý','Theo dõi chứng từ mới','Đang theo dõi'],
};
const channels = {
  keep:['keep','Giữ kênh','Giữ kênh kỳ tới'],
  process_change:['trial','Thử quy trình mới','Rà soát quy trình'],
  change_provider:['compare','So sánh nhà cung cấp','Xác minh trước khi đổi đối tác'],
  add:['add','Thêm cách thu','Đánh giá cách thu bổ sung'],
  drop:['drop','Đề xuất dừng kênh','Kiểm tra kênh thay thế trước khi dừng'],
};
const valid = v => Number.isSafeInteger(v) && v >= 0;
const day = v => /^\d{4}-\d\d-\d\d$/.test(v) && Number.isFinite(Date.parse(v)) &&
  new Date(v).toISOString().startsWith(v) ? v.split('-').reverse().join('/') : '';
const has = (obj,k) => typeof k === 'string' && Object.hasOwn(obj,k);
const source = item => item.source === 'ai' ? 'Đề xuất AI' :
  ['fallback','rules'].includes(item.source) ? 'Theo quy tắc · Không dùng AI' : 'Chưa rõ nguồn';
const teams = {carrier_ops:'Đối soát vận chuyển', payment_ops:'Bộ phận thanh toán',
  merchant_finance:'Kế toán cửa hàng', bank_recon:'Đối soát ngân hàng', marketplace_ops:'Đối soát sàn'};

function layout(item, template, keys) {
  const b = item.source === 'ai' && item.board;
  if (!b || b.template !== template || !Array.isArray(b.blocks) || b.blocks.length > keys.length ||
      !Array.isArray(b.refs) || b.refs.length > 2 || !b.refs.every(ref => typeof ref === 'string') ||
      !b.blocks.every(k => keys.includes(k)) || !keys.includes(b.emphasis) ||
      !['direct','cautious'].includes(b.wording)) return {blocks:keys, refs:[]};
  return {blocks:[...new Set([...b.blocks,...keys])], refs:b.refs, emphasis:b.emphasis, cautious:b.wording === 'cautious'};
}
function cells(style, values) {
  return `<dl class="rb-facts">${style.blocks.map(key => {
    const [label,value] = values[key];
    return `<div class="${style.emphasis === key ? 'rb-focus' : ''}"><dt>${label}</dt><dd>${value}</dd></div>`;
  }).join('')}</dl>`;
}
const reasons = {
  COD_NOT_REMITTED:'Đã quá hạn chuyển tiền thu hộ. Chưa khớp khoản ghi có.',
  FALSE_PAYMENT_SUCCESS:'Đơn báo đã thu nhưng cổng chưa xác nhận. Xin biên nhận và đối chiếu sao kê.',
  DUPLICATE_CAPTURE:'Có lần thu trùng. Kiểm tra yêu cầu hoàn đang chờ để tránh hoàn hai lần.',
  CANCEL_NOT_REFUNDED:'Đơn đã hủy. Đối chiếu giao dịch gốc và các lần hoàn trước.',
  PAYOUT_NETTING:'Bảng kê có khoản khấu trừ. Kiểm tra căn cứ tính phạt trong hợp đồng.',
};
const defaults = {
  claim:'Có chênh lệch cần đối chiếu với bảng kê và sao kê.',
  refund:'Kiểm tra giao dịch gốc và các lần hoàn trước khi lập yêu cầu.',
  request_data:'Chưa đủ chứng từ để kết luận. Đối chiếu giao dịch gốc với sao kê.',
  book_correction:'Bút toán lệch chứng từ gốc. Chưa thể kết luận thiếu tiền.',
  chargeback_response:'Đối chiếu thông báo ghi nợ và chứng từ giao hàng.',
  no_action:'Chưa có căn cứ để can thiệp.',
};
// A batch can contain unrelated sale, fee and commission lines. Only link the
// penalty identified by Investigation and the order used in its comparison.
function penaltyProof({report, case:c}, records) {
  if (c.primary_code !== 'PAYOUT_NETTING') return null;
  if (!report?.trace || ['merchant_id','release_id','case_key'].some(k => report[k] && report[k] !== c[k])) {
    return {refs:[]};
  }
  const rows = value => Array.isArray(value) ? value : [];
  const local = (row, prefix) => rows(row?.source_refs).filter(ref => records.includes(ref) && ref.startsWith(prefix));
  const lines = rows(report.trace.counterevidence).filter(row => row?.kind === 'penalty')
    .flatMap(row => local(row, 'settlement_lines:'));
  const tests = rows(report.trace.hypothesis_tests).filter(row => row?.code === c.primary_code);
  const deliveries = tests.filter(row => row.hypothesis === 'late_delivery');
  const delivery = deliveries.length === 1 ? deliveries[0] : null;
  const orders = local(delivery, 'sales_orders:');
  const refs = [...lines,...orders];
  const {actual,promised} = delivery?.comparison || {};
  const minutes = (Date.parse(promised) - Date.parse(actual)) / 60000;
  if (lines.length !== 1 || orders.length !== 1 || delivery?.observed !== 'on_time' ||
      !Number.isFinite(minutes) || minutes < 0) return {refs};
  const early = minutes >= 1 ? 'sớm hơn cam kết ' + Math.floor(minutes) + ' phút' : 'đúng hạn';
  const missing = tests.some(row => row.hypothesis === 'late_handover' && row.observed === 'unknown' &&
    row.applicability !== 'not_applicable' && rows(row.missing_evidence).includes(row.required_evidence?.[0]));
  return {refs, why:'Khách nhận hàng ' + early + '. ' + (missing
    ? 'Chưa có giờ bàn giao cho hãng.'
    : 'Cần đối chiếu căn cứ tính phạt.')};
}

export function caseBoard(data, people = [], actor, refLinks) {
  const c = data.case, p = data.proposal, kind = p?.action_kind;
  if (!has(cases,kind) || p.policy_stale || c.cod_cleared || c.evidence_hold ||
      ['open','rejected','reopened','resolved','handed_off','awaiting_response','sent_simulated','approved'].includes(data.status) ||
      (p.case_key && p.case_key !== c.case_key) || (p.release_id && p.release_id !== c.release_id) ||
      (p.merchant_id && p.merchant_id !== c.merchant_id)) return '';
  const [template,direct,cautious,label] = cases[kind];
  const style = layout(p,template,['owner','timing','approval','evidence']);
  const wait = template === 'wait', ask = template === 'evidence', refund = template === 'refund';
  const review = day(p.recheck_on || c.recheck_on), due = day(p.deadline || c.deadline);
  const party = c.partner_name || c.partner || 'bộ phận thanh toán';
  const amount = p.amount_basis === 'none' || wait || ask ? c.amount_at_stake_vnd : p.recoverable_vnd;
  const count = p.approval_requirement?.approvers_required;
  // The demo directory gives names and roles only. Permissions are checked on the server.
  const members = role => people.filter(person =>
    (person.roles ? person.roles[c.merchant_id] : person.role) === role);
  const first = members('accountant').find(person => person.account_id === (data.approvals?.[0]?.actor || actor));
  const owners = members('owner');
  const accountant = first?.name || 'Kế toán cửa hàng';
  const owner = owners.length === 1 ? owners[0].name : 'Chủ cửa hàng';
  const sign = count === 0 ? 'Không cần ký' : count === 1 ? accountant :
    count === 2 ? accountant + ' → ' + owner : 'Xác minh quyền duyệt';
  const records = Object.keys(data.evidence || {});
  const preferred = refund ? 'payments:' : c.primary_code === 'PAYOUT_NETTING' ? 'settlement_lines:' : template === 'books' ? 'ar_subledger:' : 'cod_shipments:';
  const matches = records.filter(key => key.startsWith(preferred));
  const chosen = style.refs.filter(key => records.includes(key));
  const penalty = ask || template === 'claim' ? penaltyProof(data, records) : null;
  const refs = [...new Set(penalty ? penalty.refs : [...(refund ? matches : chosen),...matches,...chosen,...records])].slice(0,2);
  const proof = refs.length ? (refLinks ? refLinks(refs) : refs.map(esc).join(' · ')) : 'Cần đối chiếu hồ sơ gốc';
  const transit = c.money_state === 'in_transit';
  const why = wait ? transit ? 'Tiền còn trong hạn. Chưa cần liên hệ ' + party + '.' :
    c.refund_balance?.pending_vnd ? 'Đã có yêu cầu hoàn đang chờ. Không lập thêm yêu cầu.' :
      'Kiểm tra lại chứng từ ở mốc theo dõi. Hạn hợp đồng không thay đổi.' :
    template !== 'books' && has(reasons,c.primary_code) ? reasons[c.primary_code] : defaults[kind];
  let title = style.cautious ? cautious : direct;
  if (wait) title = review ? title + ' ' + review.slice(0,5) : 'Chờ chứng từ mới';
  if (ask) title = style.cautious ? 'Hỏi ' + party + ' về giao dịch' : direct + ' ' + party + ' bổ sung chứng từ';
  if (template === 'claim') title += ' ' + party;
  const timing = due || review || (count === 0 ? 'Khi có chứng từ mới' : 'Cần xác minh hạn');
  return `<section class="rb rb-case rb-${template}${p.source === 'ai' ? '' : ' rb-rules'}${p.decision_review?.blocking ? ' rb-blocked' : ''}" aria-label="Đề xuất xử lý">
    <div class="rb-summary">
      <div><div class="rb-kicker">${icon(wait ? 'clock' : refund ? 'warn' : 'doc')} ${source(p)} · ${esc(template === 'books' ? 'Sổ kế toán' : c.case_key)}${refund ? ' · Ưu tiên tiền khách' : wait ? ' · Chờ' : ask && !penalty?.why ? ' · Thiếu chứng từ' : ''}</div>
      <h3>${p.decision_review?.blocking ? 'Tạm dừng ký · ' : ''}${esc(title)}</h3><p>${esc(penalty?.why || why)}</p></div>
      <div class="rb-money"><span>${wait && !transit ? 'Đang theo dõi' : label}</span><strong>${valid(amount) ? money(amount) : 'Chưa rõ'}</strong></div>
    </div>
    ${cells(style,{
      owner:['Phụ trách',esc(has(teams,p.workflow_owner) ? teams[p.workflow_owner] : accountant)],
      timing:[due ? 'Hạn phản hồi' : review ? 'Kiểm tra lại' : 'Thời hạn',timing],
      approval:[count === 2 && p.approval_requirement.reason === 'books_change' ? 'Duyệt · Có sửa sổ' : 'Duyệt',esc(sign)],
      evidence:['Căn cứ',proof],
    })}
  </section>`;
}

export function approvalBoard(item) {
  if (!item.owner_name || !has(cases,item.next_action)) return '';
  const refs = (item.evidence_refs || []).flatMap(group => group.refs).filter(Boolean);
  return caseBoard({case:{...item,amount_at_stake_vnd:item.amount_vnd},
    proposal:{...item,action_kind:item.next_action,recoverable_vnd:item.amount_vnd,
      approval_requirement:{approvers_required:2,reason:item.reason}},evidence:Object.fromEntries(refs.map(key => [key,true]))},
    [{roles:{[item.merchant_id]:'accountant'},name:item.first.name,account_id:item.first.actor},
     {roles:{[item.merchant_id]:'owner'},name:item.owner_name}],item.first.actor);
}

const metrics = ['exposure','matching','fees'];
export function heading(item) {
  if (!item || item.stale || !has(channels,item.decision)) return 'Cần kiểm tra lại phương án';
  const [template,direct,cautious] = channels[item.decision];
  const title = layout(item,template,metrics).cautious ? cautious : direct;
  if (item.process_trial?.recommended && template === 'trial') return title + ' · ' + item.process_trial.title;
  if (template !== 'keep') return title;
  const m = item.metrics || {};
  if (m.open_excess_vnd?.value > 0) return title + ' · Rà giao dịch thu thừa';
  if (m.open_shortfall_vnd?.value > 0) return title + ' · Rà khoản còn thiếu';
  return title + (item.focus_segment?.method === 'CASH' ? ' · Kiểm két khi giao ca' : ' · Theo dõi tỷ lệ khớp');
}

function bankPanel(item) {
  const f = item.focus_segment, bank = item.vpbank || item.vpbank_alternative;
  if (!f || !bank || bank.channel !== item.channel || bank.partner !== f.partner || bank.method !== f.method ||
      f.method === 'CASH' || f.partner === 'VPBANK')
    return `<div class="rb-bank"><b>${f?.method === 'CASH' ? 'Tiền mặt tại quầy' : 'So sánh VPBank'}</b>
      <p>${f?.method === 'CASH' ? 'Không có dịch vụ thay thế trực tiếp cho tiền mặt. Xem riêng từng phương thức điện tử.' :
        f?.partner === 'VPBANK' ? 'Nhóm đang dùng VPBank.' : 'Chưa đủ căn cứ để ghép dịch vụ tương đương.'}</p></div>`;
  const days = bank.incumbent_settlement_days?.value, fee = bank.incumbent_fee_bps?.value;
  return `<div class="rb-bank"><div class="rb-kicker">${icon('channels')} So sánh cùng nhóm</div>
    <h4>VPBank · ${esc(bank.product)}</h4><p>${esc(bank.comparison)}</p>
    <div class="rb-versus"><span>Hiện tại</span><b>${Number.isFinite(fee) ? rate(fee) : 'Chưa rõ phí'} · ${Number.isFinite(days) ? 'Trung vị ' + days.toLocaleString('vi-VN') + ' ngày làm việc' : 'Chưa rõ lịch về'}</b>
    <span>VPBank</span><b>Chưa xác minh phí và lịch về</b></div>
    <p>Chỉ ưu tiên nếu tổng phí thấp hơn hoặc tiền về sớm hơn, vẫn khớp từng đơn và khách chấp nhận.</p></div>`;
}

export function channelBoard(item,label) {
  if (!item || item.stale || item.freshness === 'needs_recheck' || !has(channels,item.decision)) return '';
  const m = item.metrics || {}, match = m.match_rate, fee = m.effective_fee_bps?.value;
  const excess = m.open_excess_vnd?.value, short = m.open_shortfall_vnd?.value;
  const style = layout(item,channels[item.decision][0],metrics);
  const scope = [label,segmentName(item)].filter(Boolean).join(' · ');
  const trial = item.process_trial?.recommended && item.process_trial;
  const why = excess > 0 ? 'So từng lần thu với giao dịch hoàn. Thu thừa sau phí khác số cần hoàn khách.' :
    trial ? trial.accountant : short > 0 ? 'Đối chiếu đơn, bảng kê và sao kê trước khi quy chênh lệch cho bên thu.' :
      item.benefit || 'Đối chiếu kết quả với kỳ có cùng cách thu.';
  return `<section class="rb rb-channel"><div class="rb-main">
    <div class="rb-kicker">${icon('growth')} ${source(item)} · ${esc(scope)}</div>
    <h3>${esc(heading(item))}</h3><p>${esc(why)}</p>
    ${cells(style,{
      exposure:[excess > 0 ? 'Thừa sau phí' : 'Còn thiếu',money(excess > 0 ? excess : short)],
      matching:['Đơn khớp',valid(match?.numerator) && valid(match.denominator) && match.denominator > 0 ?
        match.numerator + '/' + match.denominator + ' đơn · ' + Math.round(match.numerator * 100 / match.denominator) + '%' : 'Chưa rõ'],
      fees:['Phí thực tế',Number.isFinite(fee) ? rate(fee) : 'Chưa rõ'],
    })}
    <p class="rb-note">Kế toán rà soát kỳ tới · Chủ cửa hàng duyệt thay đổi.</p>
  </div>${bankPanel(item)}</section>`;
}

const buckets = {'0-5':'0–5 ngày','6-20':'6–20 ngày','>20':'Trên 20 ngày',unknown:'Chưa rõ hạn'};
function ageing(rows) {
  const segments = rows.flatMap(r => r.ageing || r.segments || []);
  const totals = key => Object.keys(buckets).map(b => segments.length && segments.every(s => valid(s[key]?.[b])) ?
    segments.reduce((sum,s) => sum + s[key][b],0) : null);
  return [totals('shortfall_ageing_vnd'),totals('excess_ageing_vnd')];
}

export function channelAge(item,label) {
  if (!item || item.stale || item.freshness === 'needs_recheck' || !has(channels,item.decision)) return '';
  const [short,excess] = ageing([item]);
  if (![...short,...excess].some(v => v > 0)) return '';
  const rows = Object.values(buckets).map((name,i) =>
    `<div><span>${name}</span><b>${money(short[i])}</b><small>Thừa ${money(excess[i])}</small></div>`);
  return `<details class="rb-details rb-breakdown"><summary>Tuổi khoản thiếu và thu thừa · Toàn kênh ${esc(label)}</summary>
    <div class="rb-age">${rows.join('')}</div><p>Tính theo ngày làm việc sau ân hạn. Thu thừa sau phí cần đối chiếu với giao dịch gốc.</p></details>`;
}

export function portfolio(rows, total, timing = '') {
  const current = rows.filter(r => !r.stale && r.freshness !== 'needs_recheck' && has(channels,r.decision));
  if (!current.length) return timing;
  const complete = current.length === total && new Set(current.map(r => r.channel)).size === total;
  const steady = current.every(r => ['keep','process_change'].includes(r.decision));
  const [short,excess] = ageing(current);
  const available = complete && current.every(r => (r.ageing || r.segments)?.length) && [...short,...excess].every(valid);
  const title = !complete ? 'Chưa đủ dữ liệu cho toàn cửa hàng' : steady ?
    'Giữ ' + total + ' kênh' : 'Xem lại ' + current.filter(r => !['keep','process_change'].includes(r.decision)).length + ' kênh';
  const priority = excess.some(n => n > 0) ? 'Kiểm tra tiền khách trước' :
    short[2] > 0 ? 'Ưu tiên nợ trên 20 ngày' : 'Theo dõi đối soát kỳ tới';
  return `<section class="rb rb-store"><div class="rb-kicker">${icon('channels')} Toàn cửa hàng · Tuổi khoản thiếu</div>
    <h3>${title}${available ? ' · ' + priority : ''}</h3>
    ${timing}
    ${timing ? '<details class="rb-totals"><summary>Tổng khoản thiếu và thu thừa</summary>' : ''}
    ${available ? `<div class="rb-age">${Object.values(buckets).map((label,i) =>
      `<div><span>${label}</span><b>${money(short[i])}</b>${excess[i] > 0 ? `<small>Thừa ${money(excess[i])}</small>` : ''}</div>`).join('')}</div>
    <small>Tính theo ngày làm việc từ cuối ân hạn.${excess.some(v => v > 0) ? ' Thu thừa sau phí chưa phải số cần hoàn.' : ''}</small>` :
      '<p>Chưa đủ dữ liệu để chia tuổi khoản thiếu.</p>'}${timing ? '</details>' : ''}</section>`;
}
