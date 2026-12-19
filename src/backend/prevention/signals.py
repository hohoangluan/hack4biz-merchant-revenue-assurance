"""Join released findings to C02 cohorts. Only repeated, traceable issues warrant a trial."""
from collections import defaultdict

from backend.financial_intelligence.analytics import _capture_rail
from backend.financial_intelligence.forecast import primary_capture
from backend.financial_intelligence.matching import build_index
from backend.financial_intelligence.model import Dim
from .economics import price_switches


# The check follows an observed discrepancy, never the identity of the merchant or provider.
CHECKS = {
    'SHIPPING_OMITTED': ('Kiểm tra phí vận chuyển khách trả',
                         'So phí vận chuyển khách trả trên đơn với phần còn thiếu ở dòng bán hàng trên bảng kê.'),
    'FEE_NOT_ACCRUED': ('Kiểm tra phí thanh toán chưa ghi sổ',
                        'So cột phí thanh toán trên bảng kê với phí đã ghi sổ theo từng đơn.'),
    'COMMISSION_NOT_ACCRUED': ('Kiểm tra hoa hồng chưa ghi sổ',
                               'So hoa hồng sàn đã trừ với cột hoa hồng trên sổ theo từng đơn.'),
    'WITHHOLDING_NOT_ACCRUED': ('Kiểm tra khoản khấu trừ chưa ghi sổ',
                                'So khoản khấu trừ trên bảng kê với sổ theo từng đơn.'),
    'STALE_FEE_SCHEDULE': ('Kiểm tra phiên bản biểu phí',
                           'So ngày giao dịch với ngày hiệu lực của biểu phí dùng khi ghi sổ.'),
    'PLATFORM_SUBSIDY_MISSING': ('Kiểm tra trợ giá của sàn',
                                 'So trợ giá đã nhận với khoản còn treo trên sổ theo từng đơn.'),
    'REFUND_NOT_SYNCED': ('Kiểm tra doanh thu sau hoàn tiền',
                          'Đối chiếu biên nhận hoàn, dòng trừ trên bảng kê và doanh thu còn ghi trên sổ.'),
    'TRANSFER_UNMATCHED': ('Đối chiếu chuyển khoản còn chờ',
                           'Ghép mã chuyển khoản đã ghi có với đơn còn chờ trước khi nhắc khách thanh toán.'),
    'CHARGEBACK': ('Kiểm tra khoản bị ghi nợ',
                   'Ghép từng dòng ghi nợ với mã giao dịch và chứng từ giao hàng trước khi lập hồ sơ.'),
    'PAYOUT_NETTING': ('Kiểm tra tiền phạt giao hàng',
                       'So thời điểm giao thực tế với hạn đã hẹn trên từng đơn bị trừ tiền phạt.'),
    'COD_NOT_REMITTED': ('Kiểm tra vận đơn quá hạn chuyển tiền',
                          'So mã vận đơn đã thu hộ với bảng kê và ngày đến hạn chuyển tiền của hãng.'),
}


def attach_signals(ctx, release, segments):
    """Enrich a private baseline copy. One order in a shared settlement is not a new incident."""
    index = build_index(ctx.snapshot, frozenset(c.provider_code for c in ctx.policy.contracts), ctx.engine_config)
    price_switches(ctx, release, index, segments)
    findings = {f.finding_key: f for f in release.findings if f.is_exception and f.scope_type == 'order'
                and f.code in CHECKS and f.verification_status == 'record_backed' and f.merchant_id == ctx.merchant_id}
    impacts = {i.impact_key: i for i in release.impact_items if i.certainty == 'record_backed'}
    cohorts = defaultdict(lambda: defaultdict(list))
    for order in release.orders:
        if not any(key in findings for key in order.finding_keys):
            continue
        day = index.orders[order.order_id].get('order_time')
        if day is None or day.date() > ctx.as_of_date:
            continue
        pay, captures = primary_capture(index, order.order_id)
        partner, method = _capture_rail(captures or ([pay] if pay else []))
        if not partner or not method:
            continue
        for key in order.finding_keys:
            f = findings.get(key)
            if f and f.scope_id == order.order_id and f.impact_keys and all(k in impacts for k in f.impact_keys):
                cohorts[order.channel_code, method, partner][f.code].append(f)

    for segment in segments:
        groups = cohorts[segment['channel'], segment['method'], segment['partner']]
        signals = []
        for code, rows in groups.items():
            orders = sorted({f.scope_id for f in rows})
            total = segment['metrics']['order_count']['value']
            if len(orders) < 2 or len(orders) >= total:
                continue
            events = set()
            for f in rows:
                if code in ('TRANSFER_UNMATCHED', 'CHARGEBACK', 'COD_NOT_REMITTED'):
                    prefix = 'cod_shipments:' if code == 'COD_NOT_REMITTED' else 'bank_statement:'
                    refs = {ref for ref in f.evidence if ref.startswith(prefix)}
                else:
                    refs = {line.get('settlement_id') for line in index.lines_by_order[f.scope_id]
                            if f'settlement_lines:{line.key}' in f.evidence and line.get('settlement_id')}
                if len(refs) == 1:
                    events.update(refs)
            if len(events) < 2:
                continue
            legs = [impacts[k] for k in {key for f in rows for key in f.impact_keys}]
            dimensions = {leg.dimension for leg in legs}
            if len(dimensions) != 1:
                continue
            dimension = dimensions.pop()
            if dimension not in (Dim.SHORTFALL, Dim.UNAPPLIED, Dim.ACCOUNTING):
                continue
            title, check = CHECKS[code]
            unit = {'TRANSFER_UNMATCHED': 'dòng ghi có', 'CHARGEBACK': 'dòng ghi nợ',
                    'COD_NOT_REMITTED': 'vận đơn'}.get(code, 'lô đối soát')
            signals.append(dict(code=code, title=title, accountant=check, event_unit=unit, events=len(events),
                                affected=len(orders), total=total, other_orders=total-len(orders),
                                dimension=dimension.value, amount_vnd=sum(abs(i.amount_vnd) for i in legs),
                                order_refs=orders))
        if signals:
            segment['signal'] = min(signals, key=lambda s: (-s['events'], -s['affected'], s['code']))


def trial(signal):
    return dict(**signal, owner='Cho kế toán kiểm tra song song ở kỳ sau, giữ nguyên cách thu và ghi lại số phút tăng thêm.',
                measure='So tỷ lệ đơn gặp cùng lỗi qua các kỳ có cùng cách thu, đối tác và cơ cấu đơn tương tự. '
                        'Nếu mẫu quá ít hoặc cơ cấu thay đổi, chưa kết luận hiệu quả.',
                stop='Dừng kiểm tra thử và quay lại quy trình cũ nếu chậm chốt sổ hoặc bỏ sót giao dịch.')
