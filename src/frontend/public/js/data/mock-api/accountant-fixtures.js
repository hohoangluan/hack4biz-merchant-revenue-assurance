(function (Finora) {
  'use strict';
  const iso = (day) => (day ? `2026-${day.slice(3, 5)}-${day.slice(0, 2)}` : null);
  const stamp = '2026-12-02T10:00:00+07:00';
  const principals = [
    ['ACC-LEHA', 'Lê Hà', 'owner'],
    ['ACC-MAI', 'Nguyễn Thu Mai', 'accountant'],
    ['ACC-KHOA', 'Phạm Minh Khoa', 'accountant'],
  ].map(([account_id, name, role]) => ({
    account_id,
    name,
    role,
    roles: Object.fromEntries(
      ['MCH-018', 'MCH-011', 'MCH-003', 'MCH-005'].map((mid) => [
        mid,
        role === 'owner' && ['MCH-003', 'MCH-005'].includes(mid) ? 'manager' : role,
      ]),
    ),
  }));
  const needsConfirmation = (proposal) => !['wait_and_recheck', 'no_action'].includes(proposal.action_kind) &&
    (proposal.action_kind !== 'request_data' || proposal.recoverable_vnd > 0);
  function seed(mid, bundle, orders = []) {
    const release_id = bundle.releases[mid],
      cases = {},
      alerts = [],
      items = [];
    function knowledge(suffix, statement, tier, status, evidence_basis, subject, source_refs = []) {
      return {
        item_id: `KNW-${mid}-${suffix}`,
        merchant_id: mid,
        tier,
        status,
        evidence_basis,
        subject,
        statement,
        source_refs,
        created_by: tier === 'verified' ? 'ACC-MAI' : 'knowledge',
        confirmed_by: tier === 'verified' ? 'ACC-MAI' : null,
        version: 1,
        valid_from: '2026-09-01',
        valid_to: status === 'expired' ? '2026-11-01' : null,
        invalidated_by: status === 'expired' ? 'valid_to' : null,
      };
    }
    for (const [legacyId, entry] of Object.entries(bundle.cases)) {
      const books = entry.type === 'books',
        customer = entry.type === 'refund',
        wait = entry.type === 'transit',
        cod = entry.code === 'COD_NOT_REMITTED';
      const key = books ? `BOOKS-${entry.code}` : legacyId,
        ref = `sales_orders:${legacyId}`,
        first = books ? 'books' : wait ? null : cod ? 'carrier_remittance' : 'payment';
      const row = {
        case_key: key,
        merchant_id: mid,
        release_id,
        primary_code: entry.code,
        money_state: books ? 'books_only' : wait ? 'in_transit' : customer ? 'excess' : entry.type,
        amount_at_stake_vnd: entry.amount,
        customer_money: customer,
        involves_books: customer || books,
        cause_status: wait ? 'unknown' : entry.evidence === 'record' ? 'verified' : 'suspected',
        first_divergence_step: first,
        deadline: iso(entry.trail?.find((step) => /Hết ân hạn/.test(step[1]))?.[0]),
        status: wait ? 'watching' : 'proposed',
        title: entry.title,
        summary: entry.description,
        partner: entry.party,
      };
      const gross = orders.find((order) => order.id === legacyId)?.payable ?? null;
      const evidence = books
        ? {}
        : {
            [ref]: {
              label: 'Đơn bán hàng',
              detail: `${legacyId} · ${bundle.bills[legacyId]?.[3] || entry.party}. ${entry.trail?.[0]?.[1] || ''}.`,
            },
          };
      const trace = (
        books
          ? ['books']
          : cod
            ? ['order', 'carrier_collection', 'carrier_fee', 'carrier_remittance', 'bank']
            : ['order', 'payment', 'bank']
      ).map((step, index) => ({
        step,
        expected_vnd: cod
          ? index < 2
            ? gross
            : step === 'carrier_fee' && gross !== null
              ? gross - entry.amount
              : entry.amount
          : null,
        actual_vnd: cod && index < 2 ? gross : null,
        deduction_vnd: null,
        status:
          step === first
            ? 'diverged'
            : wait && index > 0
              ? 'pending'
              : (index === 0 && !books) || (cod && index === 1)
                ? 'ok'
                : 'missing',
        source_refs: !books && index === 0 ? [ref] : [],
      }));
      const report = {
        report_id: `INV-${key}`,
        case_key: key,
        merchant_id: mid,
        release_id,
        cause_codes: [entry.code],
        cause_status: row.cause_status,
        ai_assessment: 'insufficient',
        explanation: { accountant: entry.description, owner: entry.title },
        claims: [],
        rejected_claims: [],
        missing_data: wait
          ? []
          : [
              {
                what: cod ? 'Bảng kê chuyển tiền theo mã vận đơn' : 'Chứng từ xác nhận từ đối tác',
                holder: entry.party,
              },
            ],
        amount_at_stake_vnd: entry.amount,
        responsible_party: entry.party,
        knowledge_used: [],
        similar_cases: [],
        questions_for_accountant: wait ? [] : ['Cửa hàng đã nhận được chứng từ bổ sung sau ngày chốt chưa?'],
        proposed_hypotheses: [],
        source: 'fallback',
        model: null,
        prompt_version: 'investigation.v1',
        cache_key: null,
        trace: {},
      };
      const kind = wait
        ? 'wait_and_recheck'
        : customer
          ? 'refund'
          : books
            ? 'book_correction'
            : cod || ['SHIPPING_OMITTED', 'SETTLEMENT_LATE', 'PARTIAL_PAYMENT'].includes(entry.code)
              ? 'claim'
              : 'request_data';
      const actionCode = cod
        ? 'claim_cod'
        : customer
          ? 'refund_customer'
          : books
            ? 'correct_books'
            : wait
              ? 'wait_and_recheck'
              : {
                  FALSE_PAYMENT_SUCCESS: 'investigate_pos',
                  SHIPPING_OMITTED: 'claim_payout',
                  SETTLEMENT_LATE: 'claim_payout',
                  PARTIAL_PAYMENT: 'collect_customer_balance',
                }[entry.code] || 'request_evidence';
      if (key === 'ORD-00085') {
        const ledger = `demo_ledger:${key}`,
          gateway = `demo_gateway:${key}`;
        evidence[ledger] = {
          label: 'Sổ bán hàng · bản chiếu mẫu',
          detail: 'Sổ cửa hàng ghi đơn đã thu; chưa có báo có khớp.',
        };
        evidence[gateway] = {
          label: 'Đối chiếu cổng · bản chiếu mẫu',
          detail: 'Không tìm thấy giao dịch thành công tương ứng tại cổng.',
        };
        Object.assign(report, {
          source: 'ai',
          model: 'bản mẫu đã lưu',
          claims: [
            {
              statement: 'Cổng chưa xác nhận thanh toán thành công.',
              ref: gateway,
              field: 'capture_id',
              relation: 'missing',
              value: null,
              stance: 'supporting',
            },
            {
              statement: 'Sổ cửa hàng lại ghi đơn đã thanh toán.',
              ref: ledger,
              field: 'status',
              relation: 'eq',
              value: 'paid',
              stance: 'contradicting',
            },
          ],
        });
      }
      const proposal = {
        proposal_id: `PR-${key}`,
        case_key: key,
        version: 1,
        action_code: actionCode,
        action_kind: kind,
        recheck_on:
          wait && row.deadline
            ? new Date(Date.parse(row.deadline) + 86400000).toISOString().slice(0, 10)
            : null,
        rationale: entry.choices?.[0] || 'Theo dõi theo hạn hợp đồng.',
        knowledge_cited: [],
        responsible_party: entry.party,
        evidence_checklist: cod
          ? ['Mã đơn và vận đơn', 'Bảng kê thu hộ', 'Sao kê tài khoản nhận']
          : ['Đơn hàng gốc', 'Chứng từ đối chiếu'],
        recoverable_vnd: kind === 'request_data' || wait ? 0 : (entry.amount ?? 0),
        amount_basis: customer ? 'gross' : kind === 'request_data' || wait ? 'none' : 'net',
        priority_rank: 1,
        preconditions: [],
        approval_requirement: {
          approvers_required: entry.approval || 1,
          reason: row.involves_books
            ? 'books_change'
            : entry.approval === 2
              ? 'amount_above_threshold'
              : 'named_approver_required',
        },
        draft_package: wait
          ? null
          : {
              subject: entry.title,
              body: `Kính gửi ${entry.party}, vui lòng đối chiếu hồ sơ ${key} và cung cấp chứng từ liên quan.`,
            },
        source: 'fallback',
        valid_actions: [actionCode],
        involves_books: row.involves_books,
      };
      const required = needsConfirmation(proposal);
      if (required) row.status = 'awaiting_confirmation';
      const flow = bundle.flows?.[legacyId];
      cases[key] = {
        case: row,
        journey: (flow?.[1] || []).map(([label, status, note]) => ({ label, status, note })),
        stuck: flow?.[2],
        trace,
        report,
        human_disposition: null,
        confirmation: { state: 'missing', required },
        knowledge: [],
        similar_cases: [],
        proposal,
        approvals: [],
        status: row.status,
        handoff: null,
        progress: [],
        outcome: null,
        evidence,
      };
    }
    const rank = (row) =>
      row.customer_money
        ? 1
        : row.money_state !== 'in_transit' && row.deadline && row.deadline < bundle.as_of
          ? 2
          : 3;
    const rows = Object.values(cases)
      .map((detail) => detail.case)
      .sort(
        (left, right) =>
          rank(left) - rank(right) ||
          (left.deadline || '9999').localeCompare(right.deadline || '9999') ||
          (right.amount_at_stake_vnd || 0) - (left.amount_at_stake_vnd || 0) ||
          left.case_key.localeCompare(right.case_key),
      );
    const repeat = rows.filter((row) => row.primary_code === 'COD_NOT_REMITTED');
    if (repeat.length > 1)
      alerts.push({
        alert_id: `ALT-${mid}-cod`,
        merchant_id: mid,
        type: 'recurring',
        subject: { code: 'COD_NOT_REMITTED' },
        case_keys: repeat.map((row) => row.case_key),
        metric: { count: repeat.length },
        threshold: { count: 2 },
        created_at: stamp,
        escalated_to_owner_by: null,
        title: 'Chậm nộp tiền thu hộ lặp lại',
        summary: `${repeat.length} hồ sơ COD cần đối chiếu với hãng vận chuyển.`,
      });
    if (rows.some((row) => row.customer_money))
      alerts.push({
        alert_id: `ALT-${mid}-refund`,
        merchant_id: mid,
        type: 'major_incident',
        subject: { code: 'DUPLICATE_CAPTURE' },
        case_keys: rows.filter((row) => row.customer_money).map((row) => row.case_key),
        metric: { count: rows.filter((row) => row.customer_money).length },
        threshold: { count: 1 },
        created_at: stamp,
        escalated_to_owner_by: null,
        title: 'Khoản thu liên quan đến tiền khách',
        summary: 'Ưu tiên rà chứng từ trước khi đề nghị hoàn tiền.',
      });
    const short = rows.filter((row) => row.money_state === 'short');
    if (short.length > 1) {
      const channels = new Map();
      for (const row of short) {
        const channel = bundle.bills[row.case_key]?.[3]?.split(' · ')[0];
        if (channel) channels.set(channel, [...(channels.get(channel) || []), row]);
      }
      const [channel, group] = [...channels].sort((left, right) => right[1].length - left[1].length)[0] || [];
      if (group?.length >= 2)
        alerts.push({
          alert_id: `ALT-${mid}-channel`,
          merchant_id: mid,
          type: 'channel_concentration',
          subject: { channel },
          case_keys: group.map((row) => row.case_key),
          metric: { count: group.length, total: short.length },
          threshold: { count: 2 },
          created_at: stamp,
          escalated_to_owner_by: null,
          title: `Khoản thiếu tập trung ở kênh ${channel}`,
          summary: `${group.length} trên ${short.length} hồ sơ thiếu tiền thuộc kênh này.`,
        });
    }
    items.push(
      knowledge(
        'handover',
        'Đối chiếu mã đơn với bảng kê trước khi lập hồ sơ tra soát.',
        'verified',
        'active',
        'human_confirmed',
        { channel: 'COD' },
      ),
      knowledge(
        'review',
        'Kiểm tra khả năng đối tác gộp nhiều đơn vào một lần chuyển tiền.',
        'hypothesis',
        'pending',
        'record_backed',
        { channel: 'COD' },
      ),
      knowledge('old', 'Dùng lịch đối chiếu cũ cho kỳ tháng 9.', 'verified', 'expired', 'human_confirmed', {
        channel: 'COD',
      }),
    );
    if (repeat.length > 1)
      items.unshift(
        knowledge(
          'observed',
          `Có ${repeat.length} hồ sơ thu hộ chưa nộp trong bản chốt này.`,
          'observed',
          'active',
          'record_backed',
          { code: 'COD_NOT_REMITTED' },
          repeat.map((row) => `sales_orders:${row.case_key}`),
        ),
      );
    return {
      workspace: { merchant_id: mid, release_id, as_of: bundle.as_of, queue: rows, alerts },
      cases,
      items,
    };
  }
  Finora.data.accountantSeed = { seed, principals, needsConfirmation };
})(window.Finora);
