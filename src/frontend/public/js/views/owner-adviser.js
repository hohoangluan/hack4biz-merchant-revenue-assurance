import { actionSteps, badge, esc, icon, money } from './owner-ui.js';
import { segmentName } from './owner-impact.js';
import { narrative } from './owner-narrative.js';
import { reviewedResponse } from '../components/verified-plan.js';
import { agentText } from '../components/agent-text.js';

const failures = {
  disabled: 'AI đang tắt. Bạn vẫn có thể xem số liệu đã đối chiếu.',
  model_or_tool_unavailable: 'Chưa kết nối được AI. Hãy thử lại sau khi dịch vụ hoạt động.',
  model_unavailable: 'Chưa kết nối được mô hình tư vấn. Các phương án theo số liệu vẫn có sẵn.',
  no_observations: 'Chưa đủ dữ liệu của cửa hàng để phân tích.',
  validation_failed: 'Finora chưa kiểm chứng được nội dung trả về. Hãy bổ sung bối cảnh rồi thử lại.',
  timeout: 'Phân tích mất nhiều thời gian hơn dự kiến. Bạn có thể thử lại.',
  stale: 'Dữ liệu cửa hàng đã thay đổi. Tải lại trước khi yêu cầu đề xuất mới.',
};

function planBody(plan, index) {
  const title = plan.title || `Phương án ${index + 1}`;
  const steps = actionSteps(plan.actions,agentText);
  const copy = [title, plan.summary, plan.body, steps.copy].filter(Boolean).join('\n\n');
  return `<article class="oa-article" id="oa-plan-${index}" tabindex="-1">
    <h2>${agentText(title)}</h2>
    ${plan.summary && plan.summary !== plan.body ? `<p class="oa-summary">${agentText(plan.summary)}</p>` : ''}
    ${narrative(plan.body)}${steps.html}
    <button class="ow-link" type="button" data-copy-request="${esc(copy)}" data-copy-label="Đã sao chép phương án.">${icon('doc')} Sao chép phương án</button>
    <div class="oc-copy" role="status"></div>
  </article>`;
}

export function adviceResult(plans, demo, selected = 0) {
  if (!plans.length) return '';
  const primary = plans[selected] || plans[0];
  return `<section class="oa-response ow-card" aria-label="Phương án cho cửa hàng">
    <div class="oa-result-head">
      ${badge(demo ? 'Nội dung minh họa' : 'Đề xuất của AI', 'green')}
      <span class="ow-meta">Chỉ để tham khảo · Chưa thực hiện thay đổi</span>
    </div>
    <div class="oa-body">
      ${plans.length > 1 ? `<div class="oa-menu" role="group" aria-label="Chọn phương án">
        ${plans.map((plan, i) => `<button type="button" data-plan-index="${i}" aria-pressed="${plan === primary}">
          <span>${i+1}</span>${esc(plan.title || `Phương án ${i+1}`)}
        </button>`).join('')}
      </div>` : ''}
      ${planBody(primary,plans.indexOf(primary))}
    </div>
  </section>`;
}

// Keep a concrete exception visible even while the payment suggestions are collapsed.
export function pendingCheck(recs, metrics) {
  const rows = recs.items.filter(item => !item.stale && metrics.channels.some(row => row.channel === item.channel));
  for (const [field, label] of [['open_excess_vnd', 'Thu thừa sau phí'], ['open_shortfall_vnd', 'Còn thiếu']]) {
    const item = rows.filter(row => row.metrics?.[field]?.value > 0)
      .sort((a, b) => b.metrics[field].value - a.metrics[field].value)[0];
    if (!item) continue;
    const channel = metrics.channels.find(row => row.channel === item.channel);
    const scope = [channel.label, segmentName(item)].filter(Boolean).join(' · ');
    return `<a class="oa-check" href="#owner-prevention/${encodeURIComponent(item.channel)}/plan">
      ${icon('warn')}<span><strong>Cần xác minh</strong> · ${esc(scope)} · ${label} ${money(item.metrics[field].value)}</span>
      <b>Xem ngay ${icon('arrow')}</b>
    </a>`;
  }
  return '';
}

// Keep private briefs scoped to this page and the observed version of each store.
export function mountAdviser(root, api) {
  const stores = new Map();
  function attach(mid, recs, metrics) {
    const host = root.querySelector('[data-adviser]');
    if (!host || !recs.release_id || recs.version == null) return;
    const key = JSON.stringify([recs.release_id,recs.version]);
    if (stores.get(mid)?.key !== key) stores.set(mid, { key, brief:'', selected:0, plans:[] });
    const state = stores.get(mid);
    const demo = api.previewFor();
    function refresh(focus = false) {
      if (!host.isConnected) return;
      const ready = state.plans.length > 0;
      const placeholder = 'Làm sao tránh ghép nhầm mã đơn khi đối soát cuối ca?';
      host.innerHTML = `<div class="oa-intake">
        <form class="oa-form">
          <label for="oa-brief">${icon('spark')}${ready ? 'Bổ sung tình huống' : 'Khâu nào hay bị lệch?'}</label>
          <textarea id="oa-brief" name="brief" rows="1" maxlength="4000" aria-describedby="oa-explain" placeholder="${placeholder}" ${state.busy ? 'readonly' : ''}>${esc(state.brief)}</textarea>
          <button class="ow-btn primary" ${state.busy ? 'disabled' : ''}>${state.busy ? 'Đang phân tích…' : demo ? 'Xem mẫu tư vấn' : 'Nhận đề xuất'} ${icon('arrow')}</button>
        </form>
        <p id="oa-explain">${demo ? 'Bản minh họa dùng phương án có sẵn. Nội dung bạn nhập không gửi tới AI.' :
          'Để trống để AI phân tích toàn cửa hàng. Tránh nhập thông tin cá nhân.'}</p>
        <div role="status" class="oa-status">${state.error ? esc(state.error) : state.busy ? 'Finora đang xem dữ liệu và mục tiêu của cửa hàng. Bạn có thể tiếp tục xem các phương án bên dưới.' : ''}</div>
      </div>
      ${ready ? `<div class="oa-results">
        ${pendingCheck(recs, metrics)}
        ${state.filtered ? '<p class="oa-status">Đã lược bỏ phần chưa qua Owner Advice Quality Gate. Hãy đối chiếu các điều kiện trước khi thực hiện.</p>' : ''}
        ${adviceResult(state.plans,demo,state.selected)}</div>
        <button type="button" class="ow-link oa-more" aria-expanded="${!!state.expanded}" aria-controls="oo-base">Phương án thu tiền và công cụ tính thử ${icon('down')}</button>` : ''}`;
      const area = host.querySelector('textarea');
      const grow = () => {
        area.style.height = 'auto';
        area.style.height = Math.min(area.scrollHeight + 2,180) + 'px';
      };
      grow();
      area.addEventListener('input', () => { state.brief = area.value; grow(); });
      root.querySelector('#oo-base').hidden = ready && !state.expanded;
      if (focus) host.querySelector('.oa-article')?.focus({preventScroll:true});
    }
    host.addEventListener('click', e => {
      const option = e.target.closest('[data-plan-index]');
      const toggle = e.target.closest('.oa-more');
      if (toggle) {
        state.expanded = !state.expanded;
        toggle.setAttribute('aria-expanded',String(state.expanded));
        root.querySelector('#oo-base').hidden = !state.expanded;
        if (state.expanded) root.querySelector('#oo-base').scrollIntoView({block:'start'});
      }
      if (!option) return;
      state.selected = Number(option.dataset.planIndex);
      for (const button of host.querySelectorAll('[data-plan-index]')) button.setAttribute('aria-pressed',String(option === button));
      host.querySelector('.oa-article').outerHTML = planBody(state.plans[state.selected],state.selected);
      const article = host.querySelector('.oa-article');
      article.focus({preventScroll:true});
      if (matchMedia('(max-width: 760px)').matches) article.scrollIntoView({block:'start'});
    });
    state.paint = refresh;
    host.addEventListener('submit', async e => {
      e.preventDefault();
      if (state.busy) return;
      const brief = host.querySelector('textarea').value.trim();
      // A different request must not inherit the answer to the previous brief.
      Object.assign(state, { brief, busy:true, error:'', plans:[], selected:0, expanded:false });
      refresh();
      try {
        const reply = await api.advice(mid, {brief, release_id:recs.release_id, expected_version:recs.version});
        if (reply.release_id !== recs.release_id || reply.version !== recs.version) state.error = failures.stale;
        else if (!reply.plans?.length || (!demo && !reviewedResponse(reply, 'advice')))
          state.error = failures[reply.reason] || 'Chưa nhận được phương án phù hợp. Bạn có thể thử lại.';
        else Object.assign(state, { plans:reply.plans, filtered:reply.filtered, selected:0, expanded:false });
      } catch (error) {
        state.error = error.status === 409 ? failures.stale : 'Không thể tải tư vấn cho cửa hàng này. Thử lại sau.';
      } finally {
        state.busy = false;
        state.paint(!state.error);
      }
    });
    refresh();
  }
  return attach;
}
