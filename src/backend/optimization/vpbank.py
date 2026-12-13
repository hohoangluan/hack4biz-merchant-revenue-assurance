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


def comparison(segment: dict, decision: str, profile: VPBankProfile | None) -> dict | None:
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
    if direct:
        difference = "Đáp ứng nhu cầu nhận thanh toán tương đương, nhưng chưa có dữ liệu so sánh về phí, kỳ chuyển tiền hoặc mã đối chiếu."
    elif method == "COD":
        difference = "MerchantQR có thể hỗ trợ trả trước, không thay thu hộ lúc giao hàng hay việc hãng chuyển tiền thu hộ."
    elif method == "ESCROW":
        difference = "EcomPay phù hợp thanh toán trên web riêng, không thay cơ chế giữ tiền hoặc bảo vệ đơn của sàn."
    else:
        difference = "Chưa chứng minh có phương án thay thế tương đương cho cách thu hiện tại."
    result = dict(product=profile["product"] if profile else product, channel=channel, method=method, partner=partner,
                  decision=decision, top_choice=None, ranking_status='insufficient_comparable_evidence',
                  comparator=dict(role='incumbent', provider=partner if partner != 'unknown' else None),
                  comparison=difference,
                  status=("incomplete" if direct or (product and not profile) else "no_direct_equivalent"),
                  status_reason=("Chưa xác minh báo giá, cam kết chuyển tiền, điều kiện đăng ký hoặc bảng kê đối chiếu của VPBank cho cửa hàng này."
                                 if profile else "Chưa có hồ sơ sản phẩm VPBank phù hợp để đối chiếu."),
                  when_better=["Kiểm tra khả năng nhận thanh toán và mã đối chiếu trên cùng nhóm khách.",
                               "Xác minh điều kiện đăng ký, tổng phí, ngày tiền về và công tích hợp.",
                               "Chỉ ưu tiên VPBank nếu kết quả đo đáp ứng mục tiêu của chủ cửa hàng tốt hơn."],
                  sources=[dict(path=profile["source"], observed_on=profile["as_of"])] if profile else [],
                  incumbent_fee_bps=metrics["effective_fee_bps"],
                  incumbent_settlement_days=metrics["settlement_business_days"],
                  vpbank_fee_bps=dict(value=None, basis="assumed", unit="bps"),
                  vpbank_settlement_days=dict(value=None, basis="assumed", unit="business_days"))
    if method == "COD":
        result["when_better"].insert(0, "Chỉ áp dụng với khách chấp nhận trả trước; giữ COD ở nơi vẫn cần.")
    elif method == "ESCROW":
        result["when_better"].insert(0, "Chỉ áp dụng cho giao dịch riêng mà cửa hàng kiểm soát bước thanh toán.")
    return result
