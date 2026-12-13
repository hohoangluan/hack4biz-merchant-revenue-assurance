const directory = [
  ['MCH-018', 'Organic Góc Bếp'],
  ['MCH-011', 'Denim Dust Studio'],
  ['MCH-003', 'Cơm Tấm Sài Gòn Xưa'],
  ['MCH-005', 'Bánh Mì 1986'],
].map(([id, name]) => ({ id, name }));
const sales = [
  [860000, 3100000, 2640000, 3750000, 1800000],
  [720000, 2210000, 2980000, 3160000, 1420000],
  [610000, 1990000, 2250000, 2030000, 1230000],
  [490000, 1360000, 1190000, 1580000, 880000],
];
const rails = [
  ['store', 'Tại quầy'],
  ['marketplace', 'Sàn thương mại'],
  ['social', 'Mạng xã hội'],
];
const purposes = ['financing_share', 'bank_service_offer'];
const sum = (values) => values.reduce((total, value) => total + value, 0);
const times = ['2026-11-02', '2026-11-09', '2026-11-16', '2026-11-23', '2026-11-30'];
const approvals = [
  [
    'MCH-018',
    'CASE-41',
    'Tra soát tiền thu hộ COD',
    1350000,
    'amount_above_threshold',
    'Bảng kê đối tác ghi nhận đã thu hộ. Chưa tìm thấy khoản ghi có tương ứng sau hạn thanh toán.',
    'Kế toán sẽ chuẩn bị yêu cầu tra soát với đơn vị vận chuyển.',
  ],
  [
    'MCH-011',
    'CASE-56',
    'Đối chiếu bút toán ghi nhận hai lần',
    418460,
    'books_change',
    'Cùng một khoản ghi có xuất hiện ở hai bút toán. Chưa có căn cứ ghi nhận thêm doanh thu.',
    'Kế toán sẽ kiểm tra chứng từ trước khi lập phiếu điều chỉnh.',
  ],
].map(([merchant_id, case_key, title, amount_vnd, reason, rationale, next_action], idx) => ({
  merchant_id,
  store_name: directory[idx].name,
  case_key,
  proposal_id: `PROP-${41 + idx}`,
  proposal_version: 2,
  title,
  amount_vnd,
  amount_basis: idx ? 'gross' : 'net',
  reason,
  rationale,
  next_action,
  source: idx ? 'fallback' : 'ai',
  first: { actor: 'ACC-MAI', name: 'Nguyễn Thu Mai', at: '2026-12-02T02:10:00Z' },
  evidence: idx
    ? [
        {
          ref: 'GL-056',
          label: 'Sổ ghi nhận doanh thu',
          detail: 'Hai dòng ghi sổ cùng tham chiếu một chứng từ ngân hàng.',
        },
      ]
    : [
        {
          ref: 'COD-041',
          label: 'Bảng kê thu hộ',
          detail: 'Đối tác xác nhận đã thu hộ; giá trị đối chiếu là số thuần sau phí.',
        },
        {
          ref: 'BK-041',
          label: 'Sao kê tài khoản nhận tiền',
          detail: 'Đã kiểm tra kỳ sao kê đến ngày chốt; chưa có dòng ghi có khớp bảng kê.',
        },
      ],
}));
export function createOwnerFixture(memory = {}, now = () => new Date().toISOString()) {
  const fail = (status, message) => {
    throw Object.assign(new Error(message), { status });
  };
  const state = memory;
  state.decisions ??= {};
  state.consents ??= {};
  state.strategies ??= {};
  function metrics(idx, short = false) {
    const history = short ? [Math.round((sales[idx][3] * 4) / 7), sales[idx][4]] : sales[idx];
    const revenue = sum(history),
      factor = short ? 0.42 : 1;
    const overdue = Math.round([1385000, 418460, 153000, 0][idx] * factor),
      within = Math.round([860000, 790000, 550000, 428000][idx] * factor);
    const fee_bps = [136, 224, 78, 63][idx],
      due = revenue - Math.round(revenue * (fee_bps / 10000 + 0.014));
    return {
      ...directory[idx],
      sales_vnd: revenue,
      due_vnd: due,
      received_vnd: due - overdue - within,
      within_vnd: within,
      overdue_vnd: overdue,
      refund_vnd: Math.round([0, 263000, 0, 0][idx] * factor),
      non_sales_vnd: Math.round(350000 * factor),
      fee_bps,
      weekly_sales_vnd: history,
    };
  }
  function channelRows(shop) {
    const parts = [Math.round(shop.sales_vnd * 0.52), Math.round(shop.sales_vnd * 0.31)];
    parts.push(shop.sales_vnd - sum(parts));
    return rails.map(([channel, label], idx) => {
      const revenue = parts[idx],
        fee = Math.round((revenue * shop.fee_bps) / 10000);
      return {
        channel,
        label,
        sales_vnd: revenue,
        received_vnd: Math.round((shop.received_vnd * revenue) / shop.sales_vnd),
        fee_bps: shop.fee_bps,
        fee_vnd: fee,
        fee_base_vnd: revenue,
        fee_samples: 32 + idx * 12,
      };
    });
  }
  const inbox = (mid) =>
    approvals.filter((row) => (!mid || row.merchant_id === mid) && !state.decisions[row.proposal_id]);
  function dashboard(period, mid) {
    if (!['28d', '7d'].includes(period)) fail(400, 'invalid_request');
    const short = period === '7d',
      stores = directory.map((_, idx) => metrics(idx, short)).filter((shop) => !mid || shop.id === mid);
    const totals = Object.fromEntries(
      Object.keys(stores[0])
        .filter((key) => key.endsWith('_vnd') && key !== 'weekly_sales_vnd')
        .map((key) => [key, sum(stores.map((shop) => shop[key]))]),
    );
    totals.fee_bps = Math.round(
      sum(stores.map((shop) => shop.fee_bps * shop.sales_vnd)) / totals.sales_vnd,
    );
    const weekly = (short ? times.slice(-2) : times).map((week, idx) => ({
      week,
      sales_vnd: sum(stores.map((shop) => shop.weekly_sales_vnd[idx])),
      received_vnd: sum(
        stores.map((shop) =>
          Math.round((shop.weekly_sales_vnd[idx] * shop.received_vnd) / shop.sales_vnd),
        ),
      ),
    }));
    weekly.at(-1).received_vnd += totals.received_vnd - sum(weekly.map((row) => row.received_vnd));
    const issues = stores
      .filter((shop) => shop.overdue_vnd > 0)
      .map((shop) => ({
        merchant_id: shop.id,
        title: 'Khoản thanh toán đã quá hạn đối chiếu',
        assignee: 'Nguyễn Thu Mai',
        amount_vnd: shop.overdue_vnd,
      }));
    return {
      period,
      as_of: '2026-12-02',
      start: short ? '2026-11-26' : '2026-11-05',
      end: '2026-12-02',
      directory,
      totals,
      stores,
      channels: rails.map(([channel, label], idx) => ({
        channel,
        label,
        sales_vnd: sum(stores.map((shop) => channelRows(shop)[idx].sales_vnd)),
      })),
      weekly,
      issues,
      approvals_count: inbox(mid).length,
      recovered: {
        self_arrived_vnd: stores.length * (short ? 18000 : 75000),
        after_intervention_vnd: stores.length * (short ? 30000 : 132000),
        simulated_vnd: stores.length * (short ? 0 : 16000),
      },
    };
  }
  function recommendations(mid) {
    const strategy = (state.strategies[mid] ??= { version: 3, answers: {}, selected: {} });
    return {
      version: strategy.version,
      items: rails.map(([channel], idx) => {
        const allowed = strategy.answers[channel]?.allow_process_changes ?? null;
        const goal = strategy.answers[channel]?.goal ?? null;
        const change = allowed !== false && goal !== 'continuity',
          decision = change ? 'process_change' : 'keep';
        const product = ['VPBank MerchantQR', 'VPBank EcomPay', 'VPBank MerchantQR'][idx];
        return {
          channel,
          decision,
          source: 'fallback',
          rationale: change
            ? [
                'Gắn mã tham chiếu riêng để dễ ghép tiền vào với từng lượt bán tại quầy.',
                'Chuẩn hóa mã kỳ chi trả trước khi so sánh phí sàn.',
                'Gắn nội dung chuyển khoản riêng cho từng đơn trực tuyến.',
              ][idx]
            : goal === 'continuity'
              ? 'Ưu tiên không gián đoạn cách khách đang thanh toán.'
              : 'Giữ cách thu hiện tại vì cửa hàng chưa thể đổi quy trình.',
          benefit: change
            ? 'Có thể giảm thời gian dò lại giao dịch.'
            : 'Không làm gián đoạn cách khách đang trả tiền.',
          drawback: change
            ? 'Nhân viên cần làm quen với thao tác mới.'
            : 'Việc đối chiếu thủ công vẫn còn.',
          condition: 'Thử trên một nhóm giao dịch và đo lại tỷ lệ khớp.',
          vpbank: {
            product,
            comparison:
              idx === 1
                ? 'Không thay dịch vụ thu hộ của sàn. Chỉ so sánh cho đơn bán trực tiếp trên website.'
                : 'So với cách thu hiện tại, cần đối chiếu khả năng trả mã giao dịch và xuất sao kê.',
            when_better: 'Khi báo giá cùng phạm vi, thời gian tiền về và dữ liệu đối soát phù hợp hơn.',
            sources: ['VPBank Merchant Services Snapshot · Phụ lục C'],
          },
          questions: [
            {
              field: 'allow_process_changes',
              label: 'Cửa hàng có thể thay đổi quy trình đối soát của kênh này không?',
              answer: allowed,
              choices: [
                { value: true, label: 'Có thể thử' },
                { value: false, label: 'Chưa thể thay đổi' },
              ],
            },
            {
              field: 'goal',
              label: 'Ưu tiên của cửa hàng là gì?',
              answer: goal,
              choices: [
                { value: 'continuity', label: 'Giữ ổn định cách khách trả tiền' },
                { value: 'reconciliation', label: 'Giảm thời gian đối soát' },
              ],
            },
          ],
          options: allowed !== false ? ['process_change', 'keep'] : ['keep'],
          selected: strategy.selected[channel] ?? null,
        };
      }),
    };
  }
  function consent(mid) {
    if (!state.consents[mid]) {
      const history =
        mid === directory[0].id
          ? [
              {
                purpose: 'bank_service_offer',
                actor: 'Lê Hà',
                action: 'revoke',
                at: '2026-12-01T03:40:00Z',
              },
              {
                purpose: 'bank_service_offer',
                actor: 'Lê Hà',
                action: 'grant',
                at: '2026-11-18T08:10:00Z',
              },
            ]
          : [];
      state.consents[mid] = {
        merchant_id: mid,
        purposes: purposes.map((purpose) =>
          history.length && purpose === history[0].purpose
            ? {
                purpose,
                version: 2,
                record: {
                  merchant_id: mid,
                  purpose,
                  granted_by: 'ACC-LEHA',
                  granted_at: history[1].at,
                  revoked_at: history[0].at,
                },
              }
            : { purpose, version: 0, record: null },
        ),
        history,
      };
    }
    return state.consents[mid];
  }
  return function dispatch(path, body, principal = 'ACC-LEHA') {
    if (principal !== 'ACC-LEHA') fail(403, 'forbidden');
    if (path === '/api/account' && !body)
      return { stores: directory.map((shop) => ({ ...shop, access: 'owner' })) };
    const url = new URL(path, 'http://fixture'),
      parts = url.pathname.split('/').map(decodeURIComponent),
      mid = parts[2] === 'merchants' ? parts[3] : url.searchParams.get('merchant_id');
    if (mid && !directory.some((shop) => shop.id === mid)) fail(403, 'forbidden');
    if (parts[2] === 'owner' && !body) {
      if (parts[3] === 'dashboard') return dashboard(url.searchParams.get('period') || '28d', mid);
      if (parts[3] === 'approvals') return { items: inbox(mid) };
    }
    const idx = directory.findIndex((shop) => shop.id === mid),
      resource = parts[4];
    if (idx === -1) fail(404, 'resource_not_found');
    if (resource === 'channels' && !body)
      return {
        merchant_id: mid,
        start: '2026-11-05',
        end: '2026-12-02',
        channels: channelRows(metrics(idx)),
      };
    if (resource === 'recommendations' && !body) return recommendations(mid);
    if (resource === 'cases' && body && parts[6] === 'approvals' && parts[7] === 'step-2') {
      const item = approvals.find((row) => row.merchant_id === mid && row.case_key === parts[5]);
      if (!item) fail(404, 'resource_not_found');
      if (
        !inbox(mid).includes(item) ||
        item.proposal_id !== body.proposal_id ||
        item.proposal_version !== body.proposal_version
      )
        fail(409, 'stale_version');
      if (
        !['approve', 'reject'].includes(body.decision) ||
        (body.decision === 'reject' && !body.note?.trim())
      )
        fail(400, 'invalid_request');
      const approval = { ...body, actor: principal, role: 'owner', step: 2, at: now() };
      state.decisions[item.proposal_id] = approval;
      return { status: body.decision === 'approve' ? 'approved' : 'rejected', approval };
    }
    if (['context', 'strategy'].includes(resource) && body) {
      const current = recommendations(mid),
        stored = state.strategies[mid];
      if (body.expected_version !== current.version) fail(409, 'stale_version');
      if (resource === 'context') {
        const entries = Object.entries(body.answers || {});
        if (
          !entries.length ||
          entries.some(
            ([channel, answer]) =>
              !current.items.some((item) => item.channel === channel) ||
              Object.entries(answer).some(([field, value]) =>
                field === 'allow_process_changes'
                  ? typeof value !== 'boolean'
                  : field === 'goal'
                    ? !['continuity', 'reconciliation'].includes(value)
                    : true,
              ),
          )
        )
          fail(400, 'invalid_request');
        for (const [channel, answer] of entries) {
          stored.answers[channel] = { ...stored.answers[channel], ...answer };
          delete stored.selected[channel];
        }
        return { status: 'updated', version: ++stored.version };
      }
      const item = current.items.find((row) => row.channel === body.channel);
      if (!item?.options.includes(body.decision)) fail(409, 'stale_version');
      stored.selected[body.channel] = body.decision;
      return { channel: body.channel, selected: body.decision, version: ++stored.version };
    }
    if (resource === 'consent') {
      const data = consent(mid);
      if (!body) return data;
      const row = data.purposes.find((item) => item.purpose === body.purpose);
      if (!row || !['grant', 'revoke'].includes(body.action)) fail(400, 'invalid_request');
      const active = !!row.record && !row.record.revoked_at;
      if (row.version !== body.expected_version || active === (body.action === 'grant'))
        fail(409, 'stale_version');
      const at = now();
      row.record = active
        ? { ...row.record, revoked_at: at }
        : {
            merchant_id: mid,
            purpose: row.purpose,
            granted_by: principal,
            granted_at: at,
            revoked_at: null,
          };
      data.history.unshift({ purpose: row.purpose, actor: 'Lê Hà', action: body.action, at });
      return { version: ++row.version, record: row.record };
    }
    fail(404, 'resource_not_found');
  };
}
