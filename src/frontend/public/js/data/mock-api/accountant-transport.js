(function (Finora) {
  'use strict';
  const { seed, principals } = Finora.data.accountantSeed;
  const files = new Map(),
    sessions = new Map();
  const fail = (status, message) => {
    throw Object.assign(new Error(message), { status });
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
    if (principal.roles[mid] === 'manager' && (method !== 'GET' || group === 'knowledge'))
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
        const saved = JSON.parse(sessionStorage.getItem(`finora-p3a:6:${mid}`));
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
        sessionStorage.setItem(`finora-p3a:6:${mid}`, JSON.stringify(session));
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
    if (method === 'GET' && group === 'workspace') return structuredClone(workspace);
    if (method === 'GET' && group === 'knowledge')
      return {
        items: structuredClone(
          items.filter((item) =>
            ['tier', 'status'].every(
              (field) => !url.searchParams.get(field) || item[field] === url.searchParams.get(field),
            ),
          ),
        ),
      };
    if (method === 'GET' && op === 'workspace' && detail) {
      const matches = items.filter(
        (item) =>
          item.status === 'active' &&
          (item.subject.code === detail.case.primary_code ||
            (item.subject.channel === 'COD' && detail.case.primary_code === 'COD_NOT_REMITTED')),
      );
      return structuredClone({
        ...detail,
        knowledge: matches,
        similar_cases: Object.values(cases)
          .filter((other) => other !== detail && other.case.primary_code === detail.case.primary_code)
          .slice(0, 3)
          .map((other) => ({
            case_key: other.case.case_key,
            score: 0.8,
            matched_features: ['primary_code'],
            outcome: other.outcome || {},
          })),
      });
    }
    if (method !== 'POST') fail(404, 'resource_not_found');
    const addNote = (statement, subject, pending = false) => {
      if (!clean(statement) || !subject || !Object.values(subject).some(Boolean)) fail(400, 'invalid_input');
      const item = {
        ...items[0],
        item_id: `KNW-${crypto.randomUUID()}`,
        merchant_id: mid,
        statement: clean(statement),
        subject,
        tier: pending ? 'hypothesis' : 'verified',
        status: pending ? 'pending' : 'active',
        evidence_basis: 'human_confirmed',
        source_refs: [],
        created_by: actor,
        confirmed_by: pending ? null : actor,
        version: 1,
        valid_from: at,
        valid_to: null,
        invalidated_by: null,
      };
      items.unshift(item);
      return item;
    };
    if (group === 'knowledge' && key === 'notes')
      return save({ item: addNote(payload.statement, payload.subject) });
    if (group === 'knowledge' && ['confirm', 'reject'].includes(op)) {
      const item = items.find((row) => row.item_id === key);
      if (!item) fail(404, 'item not found');
      if (item.version !== payload.version || item.status !== 'pending') fail(409, 'stale_version');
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
      if (payload.save_as_knowledge) addNote(payload.note, { code: detail.case.primary_code }, true);
      detail.human_disposition = { ...payload, note: clean(payload.note), case_key: caseKey, actor, at };
      return save({ disposition: detail.human_disposition, cause_status: detail.case.cause_status });
    }
    if (op === 'propose') {
      if (!['proposed', 'rejected', 'open', 'reopened'].includes(detail.status)) fail(409, 'stale_version');
      if (detail.status === 'rejected') prop.version++;
      detail.approvals = [];
      setStatus(prop.action_kind === 'wait_and_recheck' ? 'watching' : 'awaiting_approval');
      return save({ proposal: prop });
    }
    if (group === 'proposals' && ['approve', 'reject'].includes(op)) {
      if (payload.version !== prop.version || detail.status !== 'awaiting_approval')
        fail(409, 'stale_version');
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
      if (detail.handoff) return save({ handoff: detail.handoff });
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
