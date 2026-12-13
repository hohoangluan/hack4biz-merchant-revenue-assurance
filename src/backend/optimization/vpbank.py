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
        difference = "Comparable acceptance need; no like-for-like fee, settlement or reference terms are available."
    elif method == "COD":
        difference = "MerchantQR may support prepayment; it does not replace collection at delivery or carrier remittance."
    elif method == "ESCROW":
        difference = "EcomPay can serve an independent web checkout, not marketplace escrow or its order protections."
    else:
        difference = "There is no demonstrated like-for-like replacement for the current channel workflow."
    result = dict(product=profile["product"] if profile else product, channel=channel, method=method, partner=partner,
                  decision=decision, top_choice=None, ranking_status='insufficient_comparable_evidence',
                  comparator=dict(role='incumbent', provider=partner if partner != 'unknown' else None),
                  comparison=difference,
                  status=("incomplete" if direct or (product and not profile) else "no_direct_equivalent"),
                  status_reason=("No VPBank quote, SLA, eligibility or reconciliation export verified for this merchant."
                                 if profile else "The applicable VPBank snapshot profile is unavailable."),
                  when_better=["Confirm acceptance and required references on the same customer cohort.",
                               "Verify merchant eligibility, all-in fees, bank receipt dates and integration effort.",
                               "Prefer VPBank only if measured trade-offs better meet the owner's priorities."],
                  sources=[dict(path=profile["source"], observed_on=profile["as_of"])] if profile else [],
                  incumbent_fee_bps=metrics["effective_fee_bps"],
                  incumbent_settlement_days=metrics["settlement_business_days"],
                  vpbank_fee_bps=dict(value=None, basis="assumed", unit="bps"),
                  vpbank_settlement_days=dict(value=None, basis="assumed", unit="business_days"))
    if method == "COD":
        result["when_better"].insert(0, "Only for customers willing to prepay; retain COD where required.")
    elif method == "ESCROW":
        result["when_better"].insert(0, "Only for independent sales where the merchant controls checkout.")
    return result
