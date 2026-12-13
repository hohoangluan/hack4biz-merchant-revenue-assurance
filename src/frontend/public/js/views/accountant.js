(function (Finora) {
  'use strict';
  const api = Finora.accountantApi,
    pieces = Finora.views.accountantCase,
    { text, money, date, chip, btn, label, tone, amountLabel, knowledgeItem } = pieces,
    { ic, toast } = Finora.components.ui;
  const encode = encodeURIComponent;
  let requested = null;
  const fold = Finora.lib.stores.fold;
  const err = (error) =>
    error.code === 'fixture_transition'
      ? 'API thao tác chưa sẵn sàng. Chưa ghi thay đổi. Tải lại để xem dữ liệu mẫu.'
      : {
          400: 'Nội dung chưa hợp lệ. Kiểm tra các trường rồi thử lại.',
          403: 'Bạn không có quyền thực hiện thao tác này. Kiểm tra cửa hàng và danh tính đang dùng.',
          404: 'Không tìm thấy hồ sơ trong cửa hàng này.',
          409: 'Hồ sơ đã thay đổi. Tải lại dữ liệu và kiểm tra phiên bản trước khi tiếp tục.',
        }[error.status] || 'Không tải được dữ liệu. Kiểm tra kết nối rồi thử lại.';
  function filtered(queue, needle, filter) {
    return queue.filter(
      (row) =>
        (filter === 'all' ||
          (filter === 'customer' && row.customer_money) ||
          (filter === 'pending' && row.money_state === 'in_transit') ||
          (filter === 'review' && row.money_state !== 'in_transit')) &&
        fold([row.case_key, row.title, row.partner, row.primary_code].join(' ')).includes(fold(needle)),
    );
  }
  function mount(root, view) {
    const state = Finora.state.store.state,
      mid = state.store,
      base = `/api/merchants/${encode(mid)}`,
      isKnowledge = view === 'knowledge',
      readPath = `${base}/${isKnowledge ? 'knowledge' : 'workspace'}`;
    let snapshot = null,
      detail = null,
      selected = requested || new URLSearchParams(location.search).get('case'),
      query = '',
      filter = 'all',
      tab = 'active',
      ticket = 0,
      busy = false,
      stepIndex = 0;
    requested = null;
    const find = (selector) => root.querySelector(selector),
      active = () => root.isConnected;
    const casePath = () => `${base}/cases/${encode(selected)}`;
    const showError = (error) =>
      `<div class="ac-error" role="alert">${err(error)} ${btn('reload', 'Tải lại')}</div>`;
    const pageTitle = () =>
      `<header class="ac-heading"><div><div class="ac-context"><i></i>${text(Finora.state.store.shop().name)}<span>/</span>Kế toán</div><h1>${isKnowledge ? 'Tri thức doanh nghiệp' : 'Bàn đối soát'}</h1></div><div class="ac-head-meta">${api.isMock(readPath) ? chip('Dữ liệu mẫu', 'cream') : ''}${snapshot?.as_of ? `<span>${ic('calendar')} Chốt ${date(snapshot.as_of)}</span>` : ''}</div></header>`;
    const reviewAside = () =>
      `<aside class="ac-library-aside"><span class="ac-library-icon">${ic('book')}</span><h2>Cơ sở của tri thức</h2><p>Mỗi mục cho biết vì sao cửa hàng có thể dùng thông tin đó.</p>${[
        ['shield', 'Theo chính sách', 'Điều khoản từ hợp đồng hoặc quy định.'],
        ['orders', 'Có chứng từ', 'Quan sát có bản ghi để đối chiếu.'],
        ['person', 'Người xác nhận', 'Ý kiến nghiệp vụ của người có tên.'],
      ]
        .map(
          ([symbol, title, copy]) =>
            `<div class="ac-basis">${ic(symbol)}<div><b>${title}</b><p>${copy}</p></div></div>`,
        )
        .join('')}<a class="ac-back" href="#workspace">${ic('recovery')} Trở về bàn đối soát</a></aside>`;
    const scopeNote = () => `<small class="ac-muted">Chỉ hiển thị dữ liệu của cửa hàng đang chọn.</small>`;
    function alerts() {
      const rows = snapshot.alerts;
      return rows.length
        ? `<details class="ac-alerts"><summary><span class="ac-alert-icon">${ic('warning')}</span><span><b>Cảnh báo đầu ca</b><small>${text(rows[0].title || 'Có tín hiệu cần rà soát')}</small></span><em>${rows.length}</em>${ic('down')}</summary>${rows.map((row) => `<article><small>${text({ recurring: 'Lặp lại', channel_concentration: 'Tập trung theo kênh', major_incident: 'Sự cố lớn' }[row.type])}</small><b>${text(row.title)}</b><p>${text(row.summary)}</p>${row.escalated_to_owner_by ? chip('Đã báo chủ shop', 'green') : state.role !== 'owner' ? btn('escalate', 'Báo chủ shop', '', `data-id="${text(row.alert_id)}"`) : ''}</article>`).join('')}</details>`
        : '';
    }
    function rows() {
      const matches = filtered(snapshot.queue, query, filter);
      return (
        matches
          .map(
            (row) =>
              `<button class="ac-queue-row" data-cmd="case" data-id="${text(row.case_key)}" aria-pressed="${selected === row.case_key}"><span class="ac-row-top"><b>${text(row.case_key)}</b><strong>${money(row.amount_at_stake_vnd)}</strong></span><span class="ac-row-name">${text(row.title)}</span><span class="ac-row-bottom">${chip(text(amountLabel(row)), tone(row))}<small>${row.deadline ? 'Hạn ' + date(row.deadline) : text(row.partner)}</small></span></button>`,
          )
          .join('') || '<p class="ac-empty">Không có hồ sơ phù hợp. Thử đổi bộ lọc hoặc mã đơn.</p>'
      );
    }
    function mark(index) {
      find('.ac-rail')
        ?.querySelectorAll('button')
        .forEach((button, number) =>
          number === index
            ? button.setAttribute('aria-current', 'step')
            : button.removeAttribute('aria-current'),
        );
      stepIndex = index;
    }
    function gotoStep(index, focus = false) {
      const section = find(`#ac-step-${index}`),
        scroller = find('.ac-scroll');
      if (!section || !scroller) return;
      if (scroller.scrollHeight > scroller.clientHeight + 2)
        scroller.scrollTop += section.getBoundingClientRect().top - scroller.getBoundingClientRect().top - 4;
      else section.scrollIntoView({ block: 'start' });
      mark(index);
      if (focus) section.focus({ preventScroll: true });
    }
    async function loadDetail(key, restore = 0) {
      const seq = ++ticket;
      selected = key;
      detail = null;
      const target = find('.ac-dossier');
      if (!target) return;
      target.innerHTML = '<p class="ac-empty" role="status">Đang mở hồ sơ…</p>';
      find('.ac-rows').innerHTML = rows();
      try {
        const data = await api.request(`${base}/cases/${encode(key)}/workspace`);
        if (!active() || seq !== ticket) return;
        if (api.isMock(casePath() + '/workspace') && !find('.ac-head-meta .ac-cream')) {
          await refresh(restore);
          return;
        }
        detail = data;
        target.innerHTML = pieces.render(detail);
        gotoStep(restore);
        const scroller = find('.ac-scroll');
        scroller.onscroll = () => {
          const top = scroller.getBoundingClientRect().top + 45;
          const sections = [...scroller.querySelectorAll('section')];
          mark(
            scroller.scrollHeight - scroller.clientHeight - scroller.scrollTop < 2
              ? 5
              : Math.max(
                  0,
                  sections.findLastIndex((section) => section.getBoundingClientRect().top <= top),
                ),
          );
        };
      } catch (error) {
        if (active() && seq === ticket) target.innerHTML = showError(error);
      }
    }
    function queueShell() {
      return `${pageTitle()}<div class="ac-grid"><aside class="ac-queue ac-card"><div class="ac-queue-head"><div class="ac-rowhead"><h2>Hàng đợi</h2><span class="ac-count">${snapshot.queue.length} hồ sơ</span></div>${alerts()}<div class="ac-filters"><label class="ac-search">${ic('search')}<input type="search" id="ac-query" aria-label="Tìm hồ sơ" placeholder="Tìm mã đơn, đối tác…" value="${text(query)}"></label><select aria-label="Lọc hàng đợi" id="ac-filter">${[
        ['all', 'Tất cả'],
        ['customer', 'Tiền khách'],
        ['review', 'Cần kiểm tra'],
        ['pending', 'Trong hạn'],
      ]
        .map(
          ([value, name]) =>
            `<option value="${value}" ${value === filter ? 'selected' : ''}>${name}</option>`,
        )
        .join(
          '',
        )}</select></div></div><div class="ac-rows">${rows()}</div></aside><article class="ac-dossier ac-card" aria-label="Hồ sơ đang xem"></article></div>`;
    }
    const groupItems = (key) =>
      snapshot.items.filter((item) =>
        key === 'inactive'
          ? ['expired', 'superseded', 'rejected'].includes(item.status)
          : item.status === key,
      );
    function knowledgePage() {
      const items = groupItems(tab);
      return `${pageTitle()}<div class="ac-library-grid"><div class="ac-library ac-card"><div class="ac-library-head"><div><h2>Sổ tri thức</h2><p>Phân biệt điều đã kiểm chứng với giả thuyết cần đối chiếu.</p></div>${btn('note', '+ Ghi chú nghiệp vụ', 'ac-primary')}</div><div class="ac-tabs" role="group" aria-label="Trạng thái tri thức">${[
        ['active', 'Có hiệu lực'],
        ['pending', 'Chờ xác nhận'],
        ['inactive', 'Hết hiệu lực / đã bác'],
      ]
        .map(
          ([key, name]) =>
            `<button data-cmd="tab" data-id="${key}" aria-pressed="${key === tab}">${name} <span>${groupItems(key).length}</span></button>`,
        )
        .join(
          '',
        )}</div><div class="ac-library-list">${items.map((item) => `<article><div class="ac-meta">${chip(label(item.tier), item.tier === 'hypothesis' ? 'amber' : 'blue')}${chip(label(item.evidence_basis), item.evidence_basis === 'record_backed' ? 'green' : 'gray')}${chip(label(item.status))}</div><h3>${text(item.statement)}</h3><div class="ac-rowhead"><small>${text(Object.values(item.subject).filter(Boolean).join(' / '))} · Từ ${date(item.valid_from)}${item.valid_to ? ' đến ' + date(item.valid_to) : ''} · Bản ${text(item.version)}</small>${item.status === 'pending' ? `<div class="ac-actions">${btn('kreject', 'Bác bỏ', '', `data-id="${text(item.item_id)}"`)}${btn('confirm', 'Xác nhận', 'ac-primary', `data-id="${text(item.item_id)}"`)}</div>` : ''}</div>${pieces.refs(item.source_refs)}</article>`).join('') || '<p class="ac-empty">Không có mục nào ở trạng thái này.</p>'}</div>${scopeNote()}</div>${reviewAside()}</div>`;
    }
    async function refresh(restore = 0) {
      const seq = ++ticket;
      root.innerHTML = '<div class="ac-empty ac-card" role="status">Đang tải dữ liệu cửa hàng…</div>';
      try {
        const data = await api.request(readPath);
        if (!active() || seq !== ticket) return;
        snapshot = data;
        root.innerHTML = isKnowledge ? knowledgePage() : queueShell();
        if (!isKnowledge) {
          const key = selected || snapshot.queue[0]?.case_key;
          if (key) await loadDetail(key, restore);
          else find('.ac-dossier').innerHTML = '<p class="ac-empty">Chưa có hồ sơ cần xử lý.</p>';
        }
      } catch (error) {
        Finora.debug.error('workspace', error);
        if (active() && seq === ticket) root.innerHTML = showError(error);
      }
    }
    const noteInput = (required = true) =>
      `<label>Ghi chú<textarea name="note" rows="3" maxlength="2000" ${required ? 'required' : ''} placeholder="Không nhập tên, số điện thoại hay địa chỉ người mua"></textarea></label>`;
    function modal(title, html, submit, handler) {
      const dialog = document.createElement('dialog');
      dialog.className = 'ac-dialog';
      dialog.setAttribute('aria-labelledby', 'ac-modal-title');
      dialog.innerHTML = `<form><div class="ac-rowhead"><h2 id="ac-modal-title">${title}</h2><button type="button" aria-label="Đóng" class="ac-close">×</button></div>${html}<div class="ac-feedback" role="alert"></div><div class="ac-dialog-actions"><button type="button" class="ac-btn ac-cancel">${submit ? 'Hủy' : 'Đóng'}</button>${submit ? `<button class="ac-btn ac-primary" type="submit">${submit}</button>` : ''}</div></form>`;
      root.append(dialog);
      dialog.onclose = () => dialog.remove();
      dialog
        .querySelectorAll('.ac-close,.ac-cancel')
        .forEach((control) => (control.onclick = () => dialog.close()));
      dialog.querySelector('form').onsubmit = async (event) => {
        event.preventDefault();
        if (!handler) return;
        const submitter = event.submitter;
        submitter.disabled = true;
        try {
          await handler(Object.fromEntries(new FormData(event.target)));
          dialog.close();
        } catch (error) {
          dialog.querySelector('.ac-feedback').innerHTML = showError(error);
          submitter.disabled = error.status === 409;
        }
      };
      dialog.showModal();
    }
    async function write(path, body, message) {
      if (busy) return;
      busy = true;
      root.setAttribute('aria-busy', 'true');
      try {
        await api.request(path, body);
        if (active()) {
          toast(message);
          await refresh(stepIndex);
          if (isKnowledge) find(`[data-cmd="tab"][data-id="${tab}"]`)?.focus({ preventScroll: true });
          else find(`[data-step="${stepIndex}"]`)?.focus({ preventScroll: true });
        }
      } finally {
        busy = false;
        root.removeAttribute('aria-busy');
      }
    }
    root.addEventListener('input', (event) => {
      if (event.target.id === 'ac-query') {
        query = event.target.value;
        find('.ac-rows').innerHTML = rows();
      }
    });
    root.addEventListener('change', (event) => {
      if (event.target.id === 'ac-filter') {
        filter = event.target.value;
        find('.ac-rows').innerHTML = rows();
      }
      if (event.target.name === 'disposition') {
        const field = event.target.form.elements.corrected_code;
        field.disabled = event.target.value !== 'corrected';
        field.required = !field.disabled;
      }
    });
    root.addEventListener('click', async (event) => {
      const button = event.target.closest('button');
      if (!button || busy) return;
      if (button.dataset.step !== undefined) {
        gotoStep(Number(button.dataset.step), true);
        return;
      }
      const cmd = button.dataset.cmd,
        id = button.dataset.id;
      if (!cmd) return;
      try {
        if (cmd === 'reload') {
          await refresh(stepIndex);
          return;
        }
        if (cmd === 'tab') {
          tab = id;
          root.innerHTML = knowledgePage();
          find(`[data-cmd="tab"][data-id="${id}"]`).focus();
          return;
        }
        if (cmd === 'case') {
          await loadDetail(id);
          find('.ac-rail button')?.focus({ preventScroll: true });
          return;
        }
        if (cmd === 'ref') {
          const ref = button.dataset.ref;
          let record = detail?.evidence?.[ref];
          if (!record && isKnowledge && /^sales_orders:ORD-[0-9]+$/.test(ref)) {
            const citedCase = await api.request(`${base}/cases/${encode(ref.split(':')[1])}/workspace`);
            if (!active()) return;
            record = citedCase.evidence?.[ref];
          }
          modal(
            'Tham chiếu chứng từ',
            `<p>${text(ref)}</p><h3>${text(record?.label || 'Bản ghi tham chiếu')}</h3><p>${text(record?.detail || 'Snapshot chỉ cung cấp mã tham chiếu; chưa có bản chiếu chi tiết.')}</p>`,
            null,
          );
          return;
        }
        if (cmd === 'escalate') {
          await write(
            `${base}/alerts/${encode(id)}/escalate`,
            {},
            api.isMock(readPath) ? 'MÔ PHỎNG · Đã báo chủ shop.' : 'Đã báo chủ shop.',
          );
          return;
        }
        if (cmd === 'run') {
          button.disabled = true;
          button.textContent = 'Đang điều tra…';
          await write(casePath() + '/investigation/run', {}, 'Đã cập nhật báo cáo điều tra.');
          return;
        }
        if (cmd === 'disposition') {
          modal(
            'Ghi ý kiến kế toán',
            `<p>Ý kiến của bạn được lưu riêng, không thay đổi kết luận của engine.</p><label>Kết luận<select name="disposition"><option value="confirmed">Xác nhận</option><option value="corrected">Hiệu chỉnh</option><option value="rejected">Bác bỏ</option></select></label><label>Mã nguyên nhân thay thế<input name="corrected_code" disabled pattern="[A-Z0-9_]+"></label>${noteInput()}<label class="ac-check"><input type="checkbox" name="save_as_knowledge">Lưu thành tri thức chờ xác nhận</label>`,
            'Lưu ý kiến',
            (values) =>
              write(
                casePath() + '/disposition',
                {
                  ...values,
                  corrected_code: values.disposition === 'corrected' ? values.corrected_code : null,
                  save_as_knowledge: !!values.save_as_knowledge,
                },
                'Đã lưu ý kiến kế toán.',
              ),
          );
          return;
        }
        if (cmd === 'note') {
          modal(
            'Ghi chú nghiệp vụ',
            `<label>Kênh áp dụng<select name="channel"><option>COD</option><option>QR</option><option>CARD</option><option>ESCROW</option><option>WALLET</option></select></label>${noteInput()}`,
            'Lưu ghi chú',
            (values) =>
              write(
                `${base}/knowledge/notes`,
                { statement: values.note, subject: { channel: values.channel }, source_refs: [] },
                'Đã lưu ghi chú nghiệp vụ.',
              ),
          );
          return;
        }
        if (['confirm', 'kreject'].includes(cmd)) {
          const item = snapshot.items.find((row) => row.item_id === id),
            reject = cmd === 'kreject';
          modal(
            reject ? 'Bác bỏ giả thuyết' : 'Xác nhận tri thức',
            `<p>${text(item.statement)}</p>${reject ? noteInput() : `<p>Xác nhận dưới tên ${text(Finora.config.people[state.role][0])}.</p>`}`,
            reject ? 'Bác bỏ' : 'Xác nhận',
            (values) =>
              write(
                `${base}/knowledge/${encode(id)}/${reject ? 'reject' : 'confirm'}`,
                reject ? { version: item.version, reason: values.note } : { version: item.version },
                'Đã cập nhật tri thức.',
              ),
          );
          return;
        }
        if (cmd === 'propose') {
          await write(casePath() + '/propose', {}, 'Đã cập nhật đề xuất.');
          return;
        }
        if (['approve', 'reject', 'handoff'].includes(cmd)) {
          const proposal = detail.proposal;
          const titles = {
            approve: 'Duyệt đề xuất',
            reject: 'Yêu cầu chỉnh sửa',
            handoff: 'Bàn giao mô phỏng',
          };
          modal(
            titles[cmd],
            `<p>${text(selected)} · Bản ${text(proposal.version)} · ${text(Finora.config.people[state.role][0])}</p>${cmd === 'handoff' ? '<p>MÔ PHỎNG — không gửi cho đối tác, không hoàn tiền hoặc ghi sổ.</p>' : noteInput(cmd === 'reject')}`,
            titles[cmd],
            (values) =>
              write(
                cmd === 'handoff'
                  ? casePath() + '/handoff'
                  : `${base}/proposals/${encode(proposal.proposal_id)}/${cmd}`,
                cmd === 'handoff' ? {} : { version: proposal.version, note: values.note || '' },
                'Đã ghi nhận thao tác.',
              ),
          );
          return;
        }
        if (cmd === 'progress') {
          modal(
            'Ghi tiến độ · MÔ PHỎNG',
            `<label>Phản hồi<select name="status">${['submitted', 'partner_acknowledged', 'partner_requested_evidence', 'partner_declined', 'partner_reported_paid', 'no_response'].map((key) => `<option value="${key}">${label(key)}</option>`).join('')}</select></label>${noteInput(false)}`,
            'Ghi nhận',
            (values) => write(casePath() + '/progress', values, 'Đã ghi tiến độ, chưa ghi nhận tiền về.'),
          );
        }
      } catch (error) {
        find('.ac-inline-error')?.remove();
        const box = document.createElement('div');
        box.className = 'ac-inline-error';
        box.innerHTML = showError(error);
        root.prepend(box);
        button.disabled = false;
      }
    });
    const step = Number(new URLSearchParams(location.search).get('step'));
    refresh(Number.isInteger(step) && step >= 1 && step <= 6 ? step - 1 : 0);
  }
  Finora.views.accountant = {
    mount,
    filtered,
    selectCase: (key) => {
      requested = key;
    },
  };
})(window.Finora);
