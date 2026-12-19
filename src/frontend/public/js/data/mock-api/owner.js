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
const periods = { '28d': 28, '7d': 7, '3d': 3, '1d': 1 };
const cutoff = '2026-12-02';
const discrepancyRows = [
  ['MCH-018', '2026-11-25', 'SHOPEE', 'Shopee', 'SETTLEMENT_LATE', 'Đối tác trả tiền trễ hạn', 3, 803300],
  ['MCH-018', '2026-11-28', 'WEB', 'Website', 'COD_NOT_REMITTED', 'Đơn vị giao hàng chưa chuyển tiền thu hộ', 2, 346700],
  ['MCH-018', '2026-12-01', 'SHOPEE', 'Shopee', 'FEE_OVERCHARGE', 'Phí khấu trừ cao hơn hợp đồng', 2, 235000],
  ['MCH-011', '2026-11-27', 'TIKTOK', 'TikTok Shop', 'PAYOUT_NETTING', 'Bị trừ tiền phạt dù giao đúng hạn', 2, 418460],
  ['MCH-011', '2026-12-02', 'POS', 'Tại quầy', 'DUPLICATE_CAPTURE', 'Khách bị thu tiền hai lần', 1, -263000],
  ['MCH-003', '2026-11-20', 'WEB', 'Website', 'PARTIAL_PAYMENT', 'Khách thanh toán thiếu', 1, 153000],
].map(([merchant, day, channel, label, cause, title, order_count, amount]) => ({
  merchant, day, channel, label, cause, title, order_count,
  partner: cause === 'SETTLEMENT_LATE' ? label : cause === 'COD_NOT_REMITTED' ? 'J&T' : null,
  amount_vnd: Math.abs(amount), direction: amount < 0 ? 'excess' : 'shortfall',
}));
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
  function metrics(idx, start = '2026-11-05', days = 28) {
    const history = sales[idx].flatMap((amount, week) => {
      if (days === 28) return [amount];
      const monday = Date.parse(times[week]);
      const weekLength = week === times.length - 1 ? 3 : 7;
      const elapsed = Math.max(0, (Date.parse(start) - monday) / 86400000);
      return elapsed < weekLength ? [Math.round(amount * (weekLength - elapsed) / weekLength)] : [];
    });
    const revenue = sum(history);
    const factor = revenue / sum(sales[idx]);
    const rows = discrepancyRows.filter((row) => row.merchant === directory[idx].id && start <= row.day);
    const overdue = sum(rows.filter((row) => row.direction === 'shortfall').map((row) => row.amount_vnd));
    const within = Math.round([860000, 790000, 550000, 428000][idx] * factor);
    const fee_bps = [136, 224, 78, 63][idx],
      due = revenue - Math.round(revenue * (fee_bps / 10000 + 0.014));
    return {
      ...directory[idx],
      sales_vnd: revenue,
      due_vnd: due,
      received_vnd: due - overdue - within,
      within_vnd: within,
      overdue_vnd: overdue,
      refund_vnd: sum(rows.filter((row) => row.cause === 'DUPLICATE_CAPTURE').map((row) => row.amount_vnd)),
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
        on_time_count: [28,19,14][idx],
        on_time_samples: [30,23,15][idx],
        settlement_min_bd: [1,3,1][idx],
        settlement_max_bd: [2,4,3][idx],
        settlement_samples: [30,23,15][idx],
      };
    });
  }
  const inbox = (mid) =>
    approvals.filter((row) => (!mid || row.merchant_id === mid) && !state.decisions[row.proposal_id]);
  function position(mid) {
    const groups = [];
    const schedule = new Map();
    const stores = directory.map((_, idx) => metrics(idx)).filter(shop => !mid || shop.id === mid).map(shop => {
      const rows = discrepancyRows.filter(item => item.merchant === shop.id);
      const record = { merchant_id: shop.id, short_mix: [], short_vnd: shop.overdue_vnd, refund_vnd: shop.refund_vnd,
        transit_vnd: shop.within_vnd, short_count: 0, refund_count: 0, transit_count: 2 };
      rows.forEach(item => {
        const kind = item.direction === 'excess' ? 'refund' : 'short';
        const { cause, title, channel, partner, amount_vnd, order_count } = item;
        record[kind + '_count'] += order_count;
        if (kind === 'short') {
          const [method, provider] = cause === 'COD_NOT_REMITTED' ? ['COD', 'JNT'] :
            channel === 'WEB' ? ['CARD', 'ONEPAY'] : ['ESCROW', channel];
          record.short_mix.push({method,partner:provider,cause,title,amount_vnd,order_count});
        }
        groups.push({kind, cause, title, order_count, amount_vnd, stores: [{
          merchant_id: shop.id, partner, channel, amount_vnd, order_count, status:'open',
          deadline:'2026-12-05', assignee:'Nguyễn Thu Mai',
        }]});
      });
      const half = Math.round(shop.within_vnd / 2);
      const days = ['2026-12-03','2026-12-04','2026-12-07','2026-12-08'];
      [days[directory.findIndex(entry => entry.id === shop.id)],'2026-12-09'].forEach((date,i) => {
        const day = schedule.get(date) || {date, order_count:0, amount_vnd:0, stores:[]};
        const amount_vnd = i ? shop.within_vnd - half : half;
        day.stores.push({merchant_id:shop.id,order_count:1,amount_vnd});
        day.order_count++;
        day.amount_vnd += amount_vnd;
        schedule.set(date,day);
      });
      return record;
    });
    const totals = Object.fromEntries(Object.keys(stores[0]).filter(k => k.endsWith('_count') || k.endsWith('_vnd'))
      .map(k => [k,sum(stores.map(shop => shop[k]))]));
    return {...totals, groups, stores, schedule:[...schedule.values()].sort((a,b) => a.date.localeCompare(b.date))};
  }
  function dashboard(period, mid) {
    if (!Object.hasOwn(periods, period)) fail(400, 'invalid_request');
    const days = periods[period];
    const start = new Date(Date.parse(cutoff) - (days - 1) * 86400000).toISOString().slice(0, 10);
    const stores = directory.map((_, idx) => metrics(idx, start, days)).filter((shop) => !mid || shop.id === mid);
    const methods = [['CARD','ONEPAY'],['ESCROW','SHOPEE'],['ESCROW','TIKTOK']];
    for (const shop of stores) {
      shop.sales_mix = channelRows(shop).map(({sales_vnd},i) =>
        ({ method:methods[i][0], partner:methods[i][1], sales_vnd }));
    }
    const totals = Object.fromEntries(
      Object.keys(stores[0])
        .filter((key) => key.endsWith('_vnd') && key !== 'weekly_sales_vnd')
        .map((key) => [key, sum(stores.map((shop) => shop[key]))]),
    );
    totals.fee_bps = Math.round(
      sum(stores.map((shop) => shop.fee_bps * shop.sales_vnd)) / totals.sales_vnd,
    );
    const weekly = times.slice(-stores[0].weekly_sales_vnd.length).map((week, idx) => ({
      week,
      sales_vnd: sum(stores.map((shop) => shop.weekly_sales_vnd[idx])),
      received_vnd: sum(
        stores.map((shop) =>
          Math.round((shop.weekly_sales_vnd[idx] * shop.received_vnd) / shop.sales_vnd),
        ),
      ),
    }));
    weekly.at(-1).received_vnd += totals.received_vnd - sum(weekly.map((row) => row.received_vnd));
    // Cảnh báo đã báo chủ gắn với cửa hàng, độc lập với kỳ của biểu đồ.
    const issues = stores.map((shop) => ({
      merchant_id: shop.id,
      title: 'Khoản thanh toán đã quá hạn đối chiếu',
      assignee: 'Nguyễn Thu Mai',
      amount_vnd: sum(discrepancyRows
        .filter((row) => row.merchant === shop.id && row.direction === 'shortfall')
        .map((row) => row.amount_vnd)),
    })).filter((row) => row.amount_vnd > 0);
    const discrepancies = discrepancyRows
      .filter((row) => (!mid || row.merchant === mid) && start <= row.day)
      .sort((a, b) => b.amount_vnd - a.amount_vnd)
      .map(({ merchant, day, ...row }) => row);
    return {
      period,
      as_of: cutoff,
      position: position(mid),
      start,
      end: cutoff,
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
      discrepancies,
      approvals_count: inbox(mid).length,
      recovered: {
        self_arrived_vnd: stores.length * Math.round(75000 * days / 28),
        after_intervention_vnd: stores.length * Math.round(132000 * days / 28),
        simulated_vnd: stores.length * (days === 28 ? 16000 : 0),
      },
    };
  }
  function recommendations(mid) {
    const strategy = (state.strategies[mid] ??= { version: 3, answers: {}, selected: {} });
    return {
      version: strategy.version,
      release_id: 'demo-' + mid,
      items: rails.map(([channel], idx) => {
        const allowed = strategy.answers[channel]?.allow_process_changes ?? null;
        const goal = strategy.answers[channel]?.goal ?? null;
        const change = allowed !== false && goal !== 'continuity',
          decision = change ? 'process_change' : 'keep';
        const product = ['VPBank MerchantQR', 'VPBank EcomPay', 'VPBank MerchantQR'][idx];
        return {
          channel,
          decision,
          demo: true,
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
    if (resource === 'owner-advice' && body) {
      const { version, release_id } = recommendations(mid);
      if (body.expected_version !== version || body.release_id !== release_id) fail(409, 'stale_version');
      return { version, release_id, source: 'demo', plans: [
        {
          title: 'Giữ số 0 đầu mã đơn khi xuất tệp',
          summary: 'Kiểm tra xem hai mã khác nhau có bị đọc thành một khi mở bảng kê hay không.',
          body: 'Ví dụ, nếu 00124 bị đổi thành 124, hai đơn có thể bị ghép nhầm dù tổng tiền cả phiên vẫn khớp. Nếu tệp giữ đúng mã, hãy kiểm tra bảng phân bổ trước khi đổi quy trình.',
          actions: {
            owner: 'Khi đã xác nhận lỗi, thử định dạng cột mã dưới dạng văn bản trên bản sao của một ca. Giữ nguyên tệp gốc.',
            accountant: 'So mã trên đơn, tệp gốc và bảng đã mở. Kiểm cả dòng khớp và dòng lệch, kể cả hai mã chỉ khác số 0 ở đầu.',
            measure: 'So số đơn ghép nhầm trên tổng đơn có mã cần đối chiếu giữa hai cách. Ghi thêm số phút kiểm mỗi ca.',
            stop: 'Nếu cách mới bỏ sót đơn đúng, dừng thử và rà lại các dòng bị ảnh hưởng bằng tệp gốc.',
          },
        },
        {
          title: 'Tách riêng các dòng trùng mã để xác minh',
          body: 'Nếu mã gốc vẫn trùng giữa các kênh, thử đối chiếu thêm mã phiên và kênh bán trên bản sao bảng kê.\n\n| Người phụ trách | Việc cần làm |\n|---|---|\n| Chủ cửa hàng | Chọn một phiên từng ghép nhầm và một phiên khớp để so |\n| Kế toán | Đối chiếu mã đơn, kênh, phiên và chứng từ gốc. Để riêng dòng còn nhiều khả năng |\n\nSo tỷ lệ ghép sai và thời gian kiểm trước và sau. Nếu vẫn có nhiều đơn phù hợp, giữ dòng chưa phân bổ và xin bảng kê chi tiết. Không tự chia tiền theo tỷ lệ.',
        },
      ] };
    }
    if (resource === 'owner-history' && !body) {
      const decisions = approvals
        .filter((item) => item.merchant_id === mid)
        .flatMap((item) => {
          const first = { title: 'Kế toán đã duyệt hồ sơ', actor: item.first.actor, at: item.first.at };
          const decision = state.decisions[item.proposal_id];
          return decision
            ? [{ title: decision.decision === 'reject' ? 'Đã từ chối phiên bản đề xuất' : 'Đã ghi nhận quyết định duyệt', actor: decision.actor, at: decision.at }, first]
            : [first];
        });
      const permissions = consent(mid).history.map((item) => ({
        title: item.action === 'grant' ? 'Đã cấp quyền sử dụng dữ liệu' : 'Đã thu hồi quyền sử dụng dữ liệu',
        actor: item.actor,
        at: item.at,
      }));
      return { items: [...decisions, ...permissions].sort((a, b) => Date.parse(b.at) - Date.parse(a.at)).slice(0, 20) };
    }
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
