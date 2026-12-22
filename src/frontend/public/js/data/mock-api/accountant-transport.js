(function (Finora) {
  'use strict';
  const { seed, principals, needsConfirmation } = Finora.data.accountantSeed;
  const unconfirmed = (detail) => needsConfirmation(detail.proposal) && detail.confirmation.state !== 'confirmed';
  const files = new Map(),
    sessions = new Map();
  const fail = (status, message) => {
    throw Object.assign(new Error(message), { status, code: message });
  };
  async function file(name) {
    if (!files.has(name)) {
      const response = await fetch(`js/data/mock-api/${name}.json`);
      if (!response.ok) fail(response.status, 'Không đọc được mẫu đối soát.');
      files.set(name, await response.json());
    }
    return structuredClone(files.get(name));
  }
  async function handle(path, method, payload, actor) {
    const url = new URL(path, 'http://fixture.local'),
      parts = url.pathname.split('/').filter(Boolean).map(decodeURIComponent),
      principal = principals.find((row) => row.account_id === actor);
    if (!principal) fail(403, 'forbidden');
    const directory = (await file('directory')).map((row) => ({ ...row, access: principal.roles[row.id] }));
    if (method === 'GET' && path === '/api/principals') return { principals };
    if (method === 'GET' && path === '/api/account') return { stores: directory };
    const [, resource, mid, group, key, op] = parts;
    if (resource !== 'merchants' || !principal.roles[mid]) fail(403, 'forbidden');
    if (principal.roles[mid] === 'manager' && method !== 'GET')
      fail(403, 'forbidden');
    if (method === 'GET' && group === 'view') return { ...(await file(mid)), directory };
    if (method === 'GET' && group === 'orders') {
      const all = await file(`${mid}-orders`),
        query = url.searchParams,
        needle = Finora.lib.stores.fold(query.get('q') || ''),
        filter = query.get('state');
      const rows = all.filter(
        (row) =>
          (!filter || (filter === 'case' ? row.caseId : row.moneyState === filter)) &&
          (!needle || Finora.lib.stores.fold([row.id, row.summary, row.method].join(' ')).includes(needle)),
      );
      const size = Math.max(1, Number(query.get('size')) || 20),
        pages = Math.max(1, Math.ceil(rows.length / size)),
        page = Math.max(1, Math.min(pages, Number(query.get('page')) || 1));
      return {
        merchant_id: mid,
        total: rows.length,
        size,
        pages,
        page,
        rows: rows.slice((page - 1) * size, page * size),
      };
    }
    if (!sessions.has(mid)) {
      const initial = seed(mid, await file(mid), await file(`${mid}-orders`));
      try {
        const saved = JSON.parse(sessionStorage.getItem(`finora-p3a:7:${mid}`));
        sessions.set(mid, saved || initial);
      } catch {
        sessions.set(mid, initial);
      }
    }
    const session = sessions.get(mid),
      { workspace, cases, items } = session;
    const detail =
      group === 'cases'
        ? cases[key]
        : group === 'proposals'
          ? Object.values(cases).find((row) => row.proposal?.proposal_id === key)
          : null;
    const caseKey = detail?.case.case_key,
      prop = detail?.proposal;
    const setStatus = (value) => {
      detail.status = detail.case.status = value;
      workspace.queue.find((row) => row.case_key === caseKey).status = value;
    };
    const save = (result) => {
      try {
        sessionStorage.setItem(`finora-p3a:7:${mid}`, JSON.stringify(session));
      } catch {}
      return structuredClone(result);
    };
    const clean = (value) =>
      String(value || '')
        .trim()
        .slice(0, 2000)
        .replace(/[\w.+-]+@[\w.-]+\.[\w]+/g, '[email đã che]')
        .replace(/(?:\+?84|0)[\s().-]*(?:\d[\s().-]*){8,10}/g, '[số đã che]');
    const at = new Date().toISOString();
    const today = new Date(Date.now() + 7 * 3600000).toISOString().slice(0, 10);
    const subjectFor = (row) => ({
      code: row.primary_code,
      ...(row.partner ? { partner: row.partner } : { case_key: row.case_key }),
      ...(row.first_divergence_step && { step: row.first_divergence_step }),
      ...(row.primary_code === 'COD_NOT_REMITTED' && { channel: 'COD' }),
    });
    const matchesCase = (item) => {
      const subject = subjectFor(detail.case);
      return Object.entries(item.subject).every(([name, value]) => value && subject[name] === value);
    };
    for (const item of items) {
      if (item.valid_to && item.valid_to < today && ['active', 'pending'].includes(item.status))
        Object.assign(item, { status: 'expired', invalidated_by: 'valid_to' });
    }
    if (method === 'GET' && group === 'workspace') return structuredClone(workspace);
    if (method === 'GET' && group === 'knowledge')
      return {
        items: structuredClone(
          items.filter((item) => (principal.roles[mid] !== 'manager' || item.status === 'active') &&
            ['tier', 'status'].every(
              (field) => !url.searchParams.get(field) || item[field] === url.searchParams.get(field),
            ),
          ),
        ),
      };
    if (method === 'GET' && op === 'note' && detail) {
      if (principal.roles[mid] === 'manager') fail(403, 'forbidden');
      const cards = items.filter(matchesCase).map(item => ({
        ...item, statement_vi: item.statement, about_vi: item.subject.partner || item.subject.channel || caseKey,
      }));
      return structuredClone({
        pending: cards.filter(item => item.status === 'pending'),
        confirmed: cards.filter(item => item.status === 'active' && item.tier === 'verified'),
        note: cards.find(item => item.status === 'active' && item.tier === 'observed')?.statement || '',
      });
    }
    if (method === 'GET' && op === 'workspace' && detail) {
      const matches = items.filter(item => item.status === 'active' && matchesCase(item));
      return structuredClone({
        ...detail,
        cause_options: [...new Map(Object.values(cases).map((row) => [row.case.primary_code, row.case.title]))]
          .map(([code, name]) => ({ code, name })),
        knowledge: matches,
        similar_cases: Object.values(cases)
          .filter((other) => other !== detail && other.case.primary_code === detail.case.primary_code
            && detail.case.partner && other.case.partner === detail.case.partner)
          .slice(0, 3)
          .map((other) => ({
            case_key: other.case.case_key,
            score: 0.8,
            matched_features: ['code', 'partner'],
            outcome: other.outcome || {},
          })),
      });
    }
    if (method !== 'POST') fail(404, 'resource_not_found');
    const addNote = (statement, row, code, validTo = null) => {
      if (principal.roles[mid] !== 'accountant') fail(403, 'forbidden');
      if (!row) fail(404, 'case not found');
      if (!clean(statement) || (validTo && (!/^\d{4}-\d{2}-\d{2}$/.test(validTo) || validTo < today)))
        fail(400, 'invalid_input');
      const item = {
        ...items[0],
        item_id: `KNW-${crypto.randomUUID()}`,
        merchant_id: mid,
        statement: clean(statement),
        subject: { ...subjectFor(row), code: code || row.primary_code },
        tier: 'hypothesis',
        status: 'pending',
        evidence_basis: 'record_backed',
        source_refs: [`case:${row.case_key}@${row.release_id}`],
        created_by: actor,
        confirmed_by: null,
        version: 1,
        valid_from: at,
        valid_to: validTo,
        invalidated_by: null,
      };
      items.unshift(item);
      return item;
    };
    if (group === 'knowledge' && key === 'notes') {
      if (Object.keys(payload).some(name => !['case_key', 'statement', 'valid_to'].includes(name)))
        fail(400, 'invalid_input');
      return save({ item: addNote(payload.statement, cases[payload.case_key]?.case, null, payload.valid_to) });
    }
    if (group === 'knowledge' && ['confirm', 'reject', 'withdraw'].includes(op)) {
      if (principal.roles[mid] !== 'accountant') fail(403, 'forbidden');
      const item = items.find((row) => row.item_id === key);
      if (!item) fail(404, 'item not found');
      if (item.version !== payload.version) fail(409, 'stale_version');
      if (op === 'withdraw') {
        if (item.status !== 'active' || item.tier !== 'verified') fail(409, 'stale_version');
        Object.assign(item, { status: 'expired', invalidated_by: 'withdrawn', version: item.version + 1 });
        return save({ item });
      }
      if (item.status !== 'pending') fail(409, 'stale_version');
      Object.assign(
        item,
        op === 'confirm'
          ? { status: 'active', tier: 'verified', evidence_basis: 'human_confirmed', confirmed_by: actor }
          : { status: 'rejected' },
      );
      item.version++;
      return save({ item });
    }
    if (group === 'alerts' && op === 'escalate') {
      if (principal.role !== 'accountant') fail(403, 'forbidden');
      const alert = workspace.alerts.find((row) => row.alert_id === key);
      if (!alert) fail(404, 'alert not found');
      alert.escalated_to_owner_by ||= actor;
      return save({ alert });
    }
    if (!detail) fail(404, 'case not found');
    if (op === 'investigation' && parts[6] === 'run') return save({ report: detail.report });
    if (op === 'disposition') {
      if (
        !['confirmed', 'corrected', 'rejected'].includes(payload.disposition) ||
        (payload.disposition === 'corrected' && !/^[A-Z0-9_]+$/.test(payload.corrected_code || ''))
      )
        fail(400, 'invalid_input');
      const confirms = payload.disposition === 'confirmed';
      if (confirms && principal.roles[mid] !== 'accountant') fail(403, 'forbidden');
      if (confirms && !payload.release_id) fail(400, 'invalid_input');
      if (payload.release_id && payload.release_id !== detail.case.release_id) fail(409, 'stale_version');
      if (!confirms && !clean(payload.note)) fail(400, 'reason_required');
      const held = detail.confirmation.state === 'held', lifts = payload.evidence_status === 'reviewed_original';
      if (lifts && (!confirms || !held || !clean(payload.note))) fail(400, 'invalid_input');
      if (payload.save_as_knowledge === true && payload.disposition !== 'rejected' && clean(payload.note))
        addNote(payload.note, detail.case, payload.corrected_code);
      detail.human_disposition = { ...payload, note: clean(payload.note), case_key: caseKey, actor, at };
      const state = confirms && (!held || lifts) ? 'confirmed' : 'held';
      detail.confirmation = { ...detail.confirmation, state, disposition: payload.disposition, actor, actor_name: principal.name, at };
      // Bác bỏ hoặc sửa sẽ đóng bản nháp. Bản sau chỉ xin chứng từ, không kèm số tiền yêu cầu.
      if (state === 'held' && !held) {
        detail.human_review = { status: payload.evidence_status || 'disputed', version: 1 };
        detail.case.evidence_hold = true;
        detail.money_proposal = prop;
        detail.proposal = { ...prop, version: prop.version + 1, action_code: 'request_evidence', action_kind: 'request_data',
          recoverable_vnd: 0, amount_basis: 'none', involves_books: false, valid_actions: ['request_evidence'],
          approval_requirement: { approvers_required: 1, reason: 'named_approver_required' } };
      } else if (lifts) {
        detail.human_review = { status: 'reviewed_original', version: 2 };
        detail.case.evidence_hold = false;
        detail.proposal = { ...detail.money_proposal, version: prop.version + 1 };
      }
      detail.confirmation.required = needsConfirmation(detail.proposal);
      if (state === 'held' && !held || lifts) {
        detail.approvals = [];
        if (['proposed', 'awaiting_confirmation', 'awaiting_approval', 'approved'].includes(detail.status)) setStatus('reopened');
      } else if (state === 'confirmed' && detail.status === 'awaiting_confirmation') setStatus('awaiting_approval');
      return save({ disposition: detail.human_disposition, cause_status: detail.case.cause_status });
    }
    if (op === 'propose') {
      if (!['proposed', 'awaiting_confirmation', 'rejected', 'open', 'reopened'].includes(detail.status)) fail(409, 'stale_version');
      if (detail.status === 'rejected') prop.version++;
      detail.approvals = [];
      setStatus(prop.action_kind === 'wait_and_recheck' ? 'watching' : unconfirmed(detail) ? 'awaiting_confirmation' : 'awaiting_approval');
      return save({ proposal: prop });
    }
    if (group === 'proposals' && ['approve', 'reject'].includes(op)) {
      if (payload.version !== prop.version) fail(409, 'stale_version');
      if (op === 'approve' && unconfirmed(detail)) fail(409, 'confirmation_required');
      if (detail.status !== 'awaiting_approval') fail(409, 'stale_version');
      if (
        detail.approvals.some((row) => row.actor === actor) ||
        (!detail.approvals.length &&
          prop.approval_requirement.approvers_required === 2 &&
          principal.role !== 'accountant')
      )
        fail(403, 'forbidden');
      const approval = {
        proposal_id: key,
        proposal_version: prop.version,
        actor,
        role: principal.role,
        decision: op,
        note: clean(payload.note),
        at,
        step: detail.approvals.length + 1,
      };
      detail.approvals.push(approval);
      if (op === 'reject' || detail.approvals.length === prop.approval_requirement.approvers_required)
        setStatus(op === 'reject' ? 'rejected' : 'approved');
      return save({ approval });
    }
    if (op === 'handoff') {
      if (!prop || prop.proposal_id !== payload.proposal_id || prop.version !== payload.version)
        fail(409, 'stale_version');
      if (detail.handoff) return save({ handoff: detail.handoff });
      if (unconfirmed(detail)) fail(409, 'confirmation_required');
      if (detail.status !== 'approved') fail(409, 'invalid_transition');
      setStatus('sent_simulated');
      detail.handoff = {
        handoff_id: `HOF-${caseKey}`,
        merchant_id: mid,
        case_key: caseKey,
        proposal_id: prop.proposal_id,
        proposal_version: prop.version,
        scope_key: caseKey,
        actor,
        at,
        mode: 'simulated',
        label: 'MÔ PHỎNG — Finora không gửi thật',
        simulated: true,
        package: prop.draft_package,
      };
      return save({ handoff: detail.handoff });
    }
    if (op === 'progress') {
      if (principal.role !== 'accountant') fail(403, 'forbidden');
      if (!detail.handoff) fail(409, 'invalid_transition');
      if (
        ![
          'submitted',
          'partner_acknowledged',
          'partner_requested_evidence',
          'partner_declined',
          'partner_reported_paid',
          'no_response',
        ].includes(payload.status)
      )
        fail(400, 'invalid_input');
      const progress = {
        status: payload.status,
        note: clean(payload.note),
        actor,
        at,
        handoff_id: detail.handoff.handoff_id,
        label: 'MÔ PHỎNG',
        simulated: true,
      };
      detail.progress.push(progress);
      setStatus('awaiting_response');
      return save({ progress });
    }
    fail(404, 'route_not_found');
  }
  Finora.data.accountantMock = { handle };
})(window.Finora);
