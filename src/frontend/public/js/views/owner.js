import { createOwnerApi } from './owner-api.js';
import { dashboard } from './owner-dashboard.js';
import { approvals } from './owner-approvals.js';
import { channels } from './owner-channels.js';
import { consent } from './owner-consent.js';
import { esc, icon, head, card, empty, button, money, purposeNames, purposeCopy } from './owner-ui.js';
const routes = {
  owner: ['Dòng tiền', 'home'],
  'owner-approvals': ['Hộp duyệt', 'inbox'],
  'owner-channels': ['Kênh thu tiền', 'channels'],
  'owner-consent': ['Quyền dữ liệu', 'shield'],
};
const actors = { 'ACC-LEHA': 'Lê Hà', 'ACC-MAI': 'Nguyễn Thu Mai', 'ACC-KHOA': 'Phạm Minh Khoa' };
export const errorCopy = (error) =>
  error.message === 'preview_changed'
    ? 'Chức năng này chưa kết nối. Chưa ghi thay đổi; tải lại để xem bản minh họa.'
    : {
        400: 'Dữ liệu chưa hợp lệ. Kiểm tra lựa chọn và thử lại.',
        403: 'Danh tính này không có quyền thực hiện thao tác trong phạm vi đã chọn.',
        404: 'Không tìm thấy hồ sơ trong phạm vi cửa hàng.',
        409: 'Hồ sơ hoặc đề xuất đã thay đổi. Tải lại để xem phiên bản mới trước khi quyết định.',
      }[error.status] || 'Không kết nối được dữ liệu. Kiểm tra dịch vụ rồi thử tải lại.';
export function mountOwner() {
  const query = new URLSearchParams(location.search),
    actor = query.get('principal') || window.Finora?.identity?.id || 'ACC-LEHA';
  let storage;
  try {
    storage = sessionStorage;
  } catch {}
  const api = createOwnerApi({ mock: query.get('mock') === '1', principal: actor, storage });
  const main = document.getElementById('content'),
    nav = document.getElementById('nav'),
    tools = document.getElementById('top-actions');
  let period = '28d',
    scope = query.get('shop') || '',
    caseIndex = 0,
    channelKey = '',
    seq = 0,
    route = '',
    directory = [],
    model = null,
    locked = false,
    notice = '';
  const merchant = () => scope || directory[0]?.id;
  const preview = () => api.previewFor(route === 'owner' ? 'dashboard' : route.slice(6), merchant());
  const single = () => ['owner-consent', 'owner-channels'].includes(route);
  const currentChannel = () =>
    model.metrics.channels.find((row) => row.channel === channelKey) || model.metrics.channels[0];
  let sheet = document.createElement('link');
  sheet.rel = 'stylesheet';
  sheet.href = 'css/views/owner.css';
  document.head.append(sheet);
  const dialog = document.createElement('dialog');
  dialog.className = 'ow-dialog';
  dialog.setAttribute('aria-labelledby', 'ow-dialog-title');
  document.body.append(dialog);
  const announce = document.createElement('div');
  announce.className = 'sr-only';
  announce.setAttribute('role', 'status');
  document.body.append(announce);
  function renderChrome() {
    nav.innerHTML = Object.entries(routes)
      .map(
        ([key, [label, symbol]]) =>
          `<a class="nav-link tool" href="#${key}" aria-label="${label}" ${route === key ? 'aria-current="page"' : ''}>${icon(symbol)}<span>${label}</span></a>`,
      )
      .join('');
    tools.innerHTML = `${directory.length ? `<label class="ow-control">${icon('shop')}<select id="ow-shop" aria-label="Phạm vi cửa hàng">${single() ? '' : '<option value="">Tất cả cửa hàng</option>'}${directory.map((shop) => `<option value="${esc(shop.id)}" ${shop.id === (single() ? merchant() : scope) ? 'selected' : ''}>${esc(shop.name)}</option>`).join('')}</select></label>` : ''}<label class="ow-control ow-actor"><b class="avatar">${esc(
      (actors[actor] || '?')
        .split(' ')
        .map((word) => word[0])
        .slice(-2)
        .join(''),
    )}</b><select id="ow-actor" aria-label="Danh tính demo">${Object.entries(actors)
      .map(([id, name]) => `<option value="${id}" ${id === actor ? 'selected' : ''}>${name}</option>`)
      .join('')}</select></label>`;
  }
  function paint(body) {
    renderChrome();
    main.innerHTML = `<div class="ow-page"><div class="ow-crumb"><a href="#overview">Finora</a>${icon('chevron')}<span>Không gian chủ doanh nghiệp</span>${preview() ? '<small>Dữ liệu minh họa</small>' : ''}</div>${notice ? `<p class="ow-feedback" role="status">${esc(notice)}</p>` : ''}${body}</div>`;
  }
  function display() {
    const shop = directory.find((row) => row.id === merchant())?.name || '';
    let html;
    if (route === 'owner') html = dashboard(model, scope);
    else if (route === 'owner-approvals') html = approvals(model, caseIndex);
    else if (route === 'owner-channels') html = channels(model.metrics, model.recs, channelKey, shop);
    else html = consent(model, shop);
    paint(html);
  }
  async function load(focus) {
    const token = ++seq;
    locked = false;
    model = null;
    renderChrome();
    main.setAttribute('aria-busy', 'true');
    paint(empty('Đang tải dữ liệu…'));
    try {
      const wasPreview = preview();
      const overview = route === 'owner' ? await api.dashboard(period, scope) : null;
      const shops = overview ? overview.directory : await api.directory();
      if (token !== seq) return;
      directory = shops;
      if (scope && !directory.some((shop) => shop.id === scope))
        throw Object.assign(new Error('forbidden'), { status: 403 });
      if (route === 'owner') model = overview;
      else if (route === 'owner-approvals') {
        const data = await api.inbox(scope);
        if (token !== seq) return;
        model = data;
        caseIndex = Math.min(caseIndex, Math.max(0, data.items.length - 1));
      } else if (!directory.length) {
        paint(card('Chưa có cửa hàng', empty('Chưa có cửa hàng nào trong phạm vi của bạn.')));
        return;
      } else if (route === 'owner-channels') {
        const mid = merchant(),
          metrics = await api.channels(mid),
          recs = await api.recommendations(mid);
        if (token !== seq) return;
        model = { metrics, recs };
      } else {
        const data = await api.consent(merchant());
        if (token !== seq) return;
        model = data;
      }
      if (!wasPreview && preview()) return load(focus);
      display();
      if (focus) (document.getElementById(focus) || main).focus({ preventScroll: true });
    } catch (error) {
      if (token === seq) {
        model = null;
        paint(
          head(routes[route][0], '') +
            `<div role="alert">${card('Chưa thể hiển thị dữ liệu', empty(errorCopy(error)) + button('Tải lại', 'reload'))}</div>`,
        );
      }
    } finally {
      if (token === seq) main.removeAttribute('aria-busy');
    }
  }
  function navigate() {
    const next = location.hash.slice(1);
    if (next === 'content') return;
    if (!Object.hasOwn(routes, next)) {
      location.reload();
      return;
    }
    if (dialog.open) dialog.close();
    route = next;
    notice = '';
    document.title = `${routes[next][0]} · Finora`;
    window.scrollTo(0, 0);
    load('content');
  }
  async function write(operation, success) {
    if (locked) return;
    locked = true;
    const token = seq;
    main.inert = true;
    try {
      await operation();
      if (token !== seq) return;
      notice = success + (preview() ? ' Chỉ lưu trong bản minh họa.' : '');
      announce.textContent = notice;
      main.inert = false;
      await load('content');
    } catch (error) {
      if (token === seq) {
        notice = '';
        model = null;
        main.inert = false;
        const uncertain = !error.status || error.status >= 500;
        paint(
          `<div role="alert">${card(uncertain ? 'Chưa xác minh được kết quả' : 'Chưa ghi nhận thay đổi', empty(uncertain ? 'Tải lại để kiểm tra trạng thái trước khi thao tác tiếp. Finora không tự gửi lại yêu cầu.' : errorCopy(error)) + button('Tải lại', 'reload'))}</div>`,
        );
        main.focus();
      }
    } finally {
      main.inert = false;
      locked = false;
    }
  }
  let confirmAction;
  function confirm(title, copy, action, label, reason = false) {
    confirmAction = action;
    dialog.innerHTML = `<form><h2 id="ow-dialog-title">${esc(title)}</h2><p>${esc(copy)}</p>${reason ? '<label class="ow-field">Lý do trả lại<textarea required maxlength="400" name="note" rows="3"></textarea></label>' : ''}<div class="ow-actions">${button('Quay lại', 'cancel')}<button class="ow-btn primary">${esc(label)}</button></div></form>`;
    dialog.showModal();
    dialog.querySelector('[data-ow="cancel"]').focus();
  }
  dialog.addEventListener('click', (event) => {
    if (event.target.closest('[data-ow="cancel"]')) dialog.close();
  });
  dialog.addEventListener('submit', (event) => {
    event.preventDefault();
    const note = new FormData(event.target).get('note')?.trim() || '';
    if (event.target.elements.note && !note) {
      event.target.elements.note.setCustomValidity('Nhập lý do để kế toán xem lại.');
      event.target.reportValidity();
      return;
    }
    dialog.close();
    confirmAction(note);
  });
  dialog.addEventListener('input', (event) => event.target.setCustomValidity?.(''));
  main.addEventListener('click', (event) => {
    const el = event.target.closest('[data-ow]');
    if (!el || locked) return;
    const action = el.dataset.ow;
    if (action === 'reload') {
      notice = '';
      load('content');
      return;
    }
    if (!model) return;
    if (action === 'shop' || action === 'all') {
      scope = action === 'all' ? '' : el.dataset.key;
      notice = '';
      load('ow-shop');
    }
    if (action === 'case' || action === 'channel') {
      notice = '';
      if (action === 'case') caseIndex = Number(el.dataset.index);
      else channelKey = model.metrics.channels[Number(el.dataset.index)].channel;
      display();
      main.querySelector('.ow-entry.chosen')?.focus({ preventScroll: true });
    }
    if (action === 'approve' || action === 'reject') {
      const item = model.items[caseIndex],
        reject = action === 'reject';
      confirm(
        reject ? 'Trả hồ sơ lại kế toán?' : 'Xác nhận duyệt bước 2?',
        `${item.store_name} · ${item.title} · ${money(item.amount_vnd)}. Quyết định chỉ áp dụng cho phiên bản ${item.proposal_version}, không tự gửi hồ sơ.`,
        (note) =>
          write(
            () =>
              api.approve(item.merchant_id, item.case_key, {
                proposal_id: item.proposal_id,
                proposal_version: item.proposal_version,
                decision: action,
                note,
              }),
            reject ? 'Đã trả hồ sơ cho kế toán.' : 'Đã duyệt bước 2. Hồ sơ chưa được gửi.',
          ),
        reject ? 'Xác nhận trả lại' : 'Xác nhận duyệt',
        reject,
      );
    }
    if (action === 'permission') {
      const item = model.purposes[Number(el.dataset.index)],
        on = item.record && !item.record.revoked_at,
        mid = merchant(),
        shop = directory.find((row) => row.id === mid).name;
      confirm(
        on ? 'Thu hồi quyền sử dụng dữ liệu?' : 'Cấp quyền sử dụng dữ liệu?',
        `${shop} · ${purposeNames[item.purpose]}. ${on ? 'Finora sẽ ngừng sử dụng dữ liệu cho mục đích này. Lịch sử vẫn được giữ.' : purposeCopy[item.purpose]}`,
        () =>
          write(
            () =>
              api.setConsent(mid, {
                purpose: item.purpose,
                action: on ? 'revoke' : 'grant',
                expected_version: item.version,
              }),
            on ? 'Đã thu hồi quyền.' : 'Đã ghi nhận đồng ý.',
          ),
        on ? 'Xác nhận thu hồi' : 'Tôi đồng ý cấp quyền',
      );
    }
  });
  document.addEventListener('change', (event) => {
    const el = event.target;
    if (el.id === 'ow-actor') {
      try {
        storage?.setItem('finora.principal', el.value);
      } catch {}
      const url = new URL(location.href);
      url.searchParams.set('principal', el.value);
      location.assign(url);
      return;
    }
    if (!['ow-period', 'ow-shop'].includes(el.id)) return;
    if (el.id === 'ow-period') period = el.value;
    else {
      scope = el.value;
      caseIndex = 0;
      channelKey = '';
    }
    notice = '';
    load(el.id);
  });
  main.addEventListener('submit', (event) => {
    event.preventDefault();
    if (!model || locked || route !== 'owner-channels') return;
    const form = event.target,
      values = new FormData(form),
      mid = merchant(),
      channel = currentChannel().channel,
      item = model.recs.items.find((row) => row.channel === channel),
      expected_version = model.recs.version;
    if (form.id === 'ow-context') {
      const answers = {};
      item.questions.forEach((question, idx) => {
        const value = values.get(`answer-${idx}`);
        if (value !== null && value !== '' && question.choices[value].value !== question.answer)
          answers[question.field] = question.choices[value].value;
      });
      if (!Object.keys(answers).length) {
        const select = form.querySelector('select');
        if (select) {
          select.setCustomValidity('Chọn câu trả lời mới trước khi cập nhật.');
          select.reportValidity();
          select.setCustomValidity('');
        }
        return;
      }
      write(
        () => api.context(mid, { expected_version, answers: { [channel]: answers } }),
        'Đã cập nhật câu trả lời và tải lại đề xuất.',
      );
    }
    if (form.id === 'ow-strategy')
      write(
        () => api.select(mid, { expected_version, channel, decision: values.get('decision') }),
        'Đã lưu chiến lược. Kênh thu thực tế không thay đổi.',
      );
  });
  window.addEventListener('hashchange', navigate);
  navigate();
}
