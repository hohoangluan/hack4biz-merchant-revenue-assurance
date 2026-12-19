"""Map scoped collection needs to a dated VPBank product snapshot."""
from backend.policy_catalog.vpbank import VPBankProfile


def product_fit(channel: str, method: str) -> tuple[str | None, bool]:
    """Return the preferred product key and whether the fit is direct."""
    if method in {"VIETQR", "TRANSFER"}:
        return "MerchantQR", True
    if channel == "POS" and method == "CARD":
        return "POS/SmartPOS", True
    if channel == "WEB" and method in {"CARD", "EWALLET", "QR_GATEWAY"}:
        return "EcomPay", True
    if method == "COD":
        return "MerchantQR", False
    if channel == "POS" and method in {"EWALLET", "QR_GATEWAY"}:
        return "MerchantQR", False
    if method in {"EWALLET", "CARD", "QR_GATEWAY", "ESCROW"}:
        return "EcomPay", False
    return None, False


def focused_comparison(comparisons, channel, focus):
    """A missing cash or in-house comparator must never borrow a different rail."""
    return next((row for row in comparisons if row.get("channel") == channel and
                 all(row.get(key) == focus[key] for key in ("method", "partner"))), None)


def comparison(segment: dict, decision: str, profile: VPBankProfile | None, *, peers=()) -> dict | None:
    """Compare only evidenced fit; do not invent terms or imply an offer."""
    channel, method, partner = segment["channel"], segment["method"], segment["partner"]
    if method == "CASH" or partner == "VPBANK":
        return None
    product, direct = product_fit(channel, method)
    if product is None:
        return None
    if profile and direct:
        direct = method in profile["methods"] and (not profile["channels"] or channel in profile["channels"])
    metrics = segment["metrics"]
    if not profile:
        difference = "Chưa xác minh được phạm vi sản phẩm trong tài liệu VPBank."
    elif direct:
        difference = {
            "MerchantQR": "MerchantQR cho phép khách quét mã để chuyển khoản. Cần kiểm tra mã đơn trên sao kê.",
            "POS/SmartPOS": "POS và SmartPOS nhận thẻ tại quầy. Cần kiểm tra chi phí thiết bị và cách xuất bảng kê.",
            "EcomPay": "EcomPay nhận thanh toán trực tuyến. Cần kiểm tra khả năng tích hợp và dữ liệu trả về theo đơn.",
        }[product]
    elif method == "COD":
        difference = "MerchantQR có thể hỗ trợ trả trước, không thay thu hộ lúc giao hàng hay việc hãng chuyển tiền thu hộ."
    elif method == "ESCROW":
        difference = "EcomPay phù hợp thanh toán trên web riêng, không thay cơ chế giữ tiền hoặc bảo vệ đơn của sàn."
    elif channel == 'POS' and method in ('EWALLET', 'QR_GATEWAY'):
        difference = "MerchantQR hỗ trợ quét mã tại quầy. Chưa xác nhận khách có thể dùng đúng ví hoặc cổng đang dùng."
    else:
        difference = "Chưa chứng minh có phương án thay thế tương đương cho cách thu hiện tại."
    result = dict(product=profile["product"] if profile else product, channel=channel, method=method, partner=partner,
                  decision=decision, order_count=metrics.get('order_count', {}).get('value'),
                  top_choice=None, ranking_status='insufficient_comparable_evidence',
                  comparator=dict(role='incumbent', provider=partner if partner != 'unknown' else None),
                  comparison=difference,
                  status=("incomplete" if direct or (product and not profile) else "no_direct_equivalent"),
                  status_reason=("Chưa xác minh báo giá, cam kết chuyển tiền, điều kiện đăng ký hoặc bảng kê đối chiếu của VPBank cho cửa hàng này."
                                 if profile else "Chưa có hồ sơ sản phẩm VPBank phù hợp để đối chiếu."),
                  when_better=["Xác minh điều kiện đăng ký và thử trên cùng nhóm khách.",
                               "Chỉ ưu tiên nếu tổng chi phí sau tích hợp thấp hơn hoặc tiền về sớm hơn "
                               "mà vẫn đối soát được từng đơn và khách vẫn thanh toán thuận tiện."],
                  sources=[dict(path=profile["source"], observed_on=profile["as_of"])] if profile else [],
                  incumbent_fee_bps=metrics["effective_fee_bps"],
                  incumbent_settlement_days=metrics["settlement_business_days"],
                  vpbank_fee_bps=dict(value=None, basis="assumed", unit="bps"),
                  vpbank_settlement_days=dict(value=None, basis="assumed", unit="business_days"))
    if direct and profile:
        # One all-in ceiling for migrating the whole comparable checkout mix.
        # This is the incumbent contract cost, never a VPBank quote.
        sample = [s.get('ordinary_payouts', {}) for s in (peers or [segment])
                  if s['channel'] == channel and s['partner'] != 'VPBANK'
                  and product_fit(channel, s['method']) == (product, True) and s['method'] in profile['methods']]
        totals = {key: sum(row.get(key, 0) for row in sample)
                  for key in ('count', 'base_vnd', 'fee_vnd', 'assumed_rails')}
        if totals['base_vnd'] > 0:
            rate = totals['fee_vnd'] * 100 / totals['base_vnd']
            result['break_even'] = dict(totals, percent=round(rate, 6), basis='incumbent_contract',
                                        scope='channel_product')
            limit = f"{rate:.2f}%".replace('.', ',')
            amount = f"{totals['fee_vnd']:,} đ / {totals['base_vnd']:,} đ".replace(',', '.')
            note = (f"Nhóm {channel} có thể so với {product}, {totals['count']} đơn thường. "
                    f"Phí xử lý hiện tại {amount}, hòa vốn khoảng {limit}. "
                    "Chỉ ưu tiên khi tổng phí và chi phí tích hợp phân bổ thấp hơn mức này, "
                    "tiền về và tỷ lệ thanh toán thành công không kém hơn."
                    if totals['fee_vnd'] else
                    "Phí xử lý hiện tại bằng 0 đ. Chỉ ưu tiên khi lợi ích đo được bù hơn toàn bộ chi phí mới.")
            if totals['assumed_rails']:
                note += ' Mẫu có giả định thẻ nội địa. Cần xác minh trước khi so giá.'
            result['when_better'] = [note, 'Cần báo giá VPBank, xác minh điều kiện đăng ký và đối soát từng đơn.']
    if method == "COD":
        result["when_better"].insert(0, "Chỉ áp dụng với khách chấp nhận trả trước. Giữ COD ở nơi vẫn cần.")
    elif method == "ESCROW":
        result["when_better"].insert(0, "Chỉ áp dụng cho giao dịch riêng mà cửa hàng kiểm soát bước thanh toán.")
    return result
