"""Synthetic BTC-shaped evidence for the worked examples; no engine imports."""

import csv
import hashlib
import json
import shutil
from pathlib import Path


BTC = (Path(__file__).resolve().parents[4] / "H4B S1_Round 2_Topic 2_dataset"
       / "ai-merchant-revenue-assurance")
MERCHANT = "example-merchant"
ORDER = "example-order"
ORDER_REF = "EXAMPLE01"

# Source merchant, channel, rail, GMV, merchant discount, subsidy, customer
# shipping, merchant shipping, processing fee, commission, withholding.
TERMS = (
    ("019", "POS", "CARD_INT", 45_000, 0, 0, 0, 0, 1_238, 0, 0),
    ("011", "WEB", "CARD_INT", 391_000, 0, 0, 15_000, 0, 11_165, 0, 0),
    ("011", "WEB", "CARD_DOM", 344_000, 33_000, 0, 20_000, 0, 5_826, 0, 0),
    ("018", "POS", "VNPAY", 302_000, 0, 0, 0, 0, 2_658, 0, 0),
    ("018", "WEB", "MOMO", 118_000, 11_000, 0, 30_000, 0, 2_055, 0, 0),
    ("024", "WEB", "VNPAY", 347_000, 0, 0, 30_000, 0, 3_318, 0, 0),
    ("028", "POS", "MOMO", 238_000, 0, 0, 0, 0, 3_570, 0, 0),
    ("023", "WEB", "COD", 387_000, 31_000, 0, 35_000, 0, 16_865, 0, 0),
    ("023", "WEB", "TRANSFER", 721_000, 0, 0, 20_000, 0, 0, 0, 0),
    ("017", "WEB", "VNPAY", 109_000, 0, 0, 15_000, 0, 1_091, 0, 0),
    ("027", "WEB", "VIETQR", 68_000, 0, 0, 15_000, 0, 0, 0, 0),
    ("011", "SHOPEE", "SHOPEE", 304_000, 0, 30_000, 0, 0, 4_110, 25_840, 0),
    ("003", "SFOOD", "SFOOD", 382_000, 0, 30_000, 0, 0, 0, 74_490, 0),
    ("011", "WEB", "VNPAY", 920_000, 72_000, 0, 25_000, 0, 7_682, 0, 0),
    ("011", "WEB", "VNPAY", 256_000, 16_000, 0, 20_000, 0, 2_288, 0, 0),
    ("019", "POS", "CARD_DOM", 50_000, 0, 0, 0, 0, 880, 0, 0),
    ("028", "POS", "MOMO", 210_000, 18_000, 0, 0, 0, 2_112, 0, 0),
    ("028", "POS", "MOMO", 102_000, 0, 0, 0, 0, 1_122, 0, 0),
    ("016", "POS", "CASH", 605_000, 0, 0, 0, 0, 0, 0, 0),
    ("034", "LAZADA", "LAZADA", 275_000, 11_000, 40_000, 0, 20_000, 3_360, 20_592, 3_960),
    ("030", "LAZADA", "LAZADA", 1_465_000, 90_000, 30_000, 0, 20_000, 20_175, 68_750, 20_625),
)


def _write_csv(path, template, rows):
    with template.open(encoding="utf-8-sig", newline="") as source:
        header = next(csv.reader(source))
    with path.open("w", encoding="utf-8-sig", newline="") as target:
        writer = csv.DictWriter(target, fieldnames=header)
        writer.writeheader()
        writer.writerows(rows)


def build_package(root: Path, sample: int) -> Path:
    """Build an attested export with one order and only the merchant's terms."""
    mid, channel, rail, gmv, discount, subsidy, shipping, shop_shipping, fee, commission, withholding = TERMS[sample - 1]
    seller_basis = gmv - discount
    payable = seller_basis - subsidy + shipping
    day = {2: "2026-12-01", 17: "2026-10-05", 18: "2026-10-05"}.get(sample, "2026-11-09")
    payout_day = "2026-10-06" if sample == 17 else "2026-11-11"
    order_time = f"{day}T09:00:00+07:00"
    complete_time = f"{day}T09:05:00+07:00"
    delivery_time = f"{day}T10:00:00+07:00"
    manifest = json.loads((BTC / "data/_manifest.json").read_text(encoding="utf-8-sig"))
    files = {name: [] for name in manifest["files"]}
    contract_path = "reference/merchant_provider_contracts.csv"
    with (BTC / contract_path).open(encoding="utf-8-sig", newline="") as source:
        contracts = [dict(row, merchant_id=MERCHANT) for row in csv.DictReader(source)
                     if row["merchant_id"] == f"MCH-{mid}"]
    files[contract_path] = contracts
    term = next(row for row in contracts if row["rail_code"] == rail
                and row["effective_from"] <= day <= (row["effective_to"] or "9999-12-31"))
    provider, method = term["provider_code"], term["method_code"]

    bank, account, legal, payer = "Example Bank", "001234", "Example Retail", "EXAMPLE BUYER"
    balance = 1_000_000

    def add(collection, **fields):
        if collection != "order_lines":
            fields["merchant_id"] = MERCHANT
        files[f"data/{collection}.csv"].append(fields)

    def bank_line(amount, date, counterparty, e2e, description=""):
        nonlocal balance
        balance += amount
        index = len(files["data/bank_statement.csv"]) + 1
        add("bank_statement", statement_line_id=f"statement-{index}", bank_name=bank, account_no=account,
            booking_date=date, value_date=date, amount_vnd=amount, balance_after_vnd=balance,
            counterparty=counterparty, description=description, bank_ref=f"bank-{index}", end_to_end_id=e2e)

    add("merchants", legal_name=legal, trade_name=legal, business_type="household", vat_registered=0,
        bank_name=bank, bank_account_no=account, bank_account_name=legal,
        onboarded_date="2026-01-01", channels=channel)
    add("bank_accounts", bank_name=bank, account_no=account, account_name=legal, currency="VND",
        opening_date="2026-01-01", opening_balance_vnd=balance)
    add("sales_orders", order_id=ORDER, channel_code=channel, channel_order_ref=ORDER_REF,
        order_time=order_time, fulfillment_status="cancelled" if sample == 17 else "delivered",
        promise_deliver_by=f"{day}T17:00:00+07:00", delivered_at=None if sample == 17 else delivery_time,
        cancelled_at=delivery_time if sample == 17 else None,
        oms_payment_status={9: "pending", 11: "partial"}.get(sample, "paid"),
        oms_settlement_status="pending" if sample in {2, 6, 8, 9, 14, 18, 19} else "settled",
        oms_paid_amount_vnd={9: 0, 11: 63_000}.get(sample, payable), currency="VND",
        gmv_vnd=gmv, discount_merchant_vnd=discount, discount_platform_vnd=subsidy,
        shipping_customer_vnd=shipping, shipping_merchant_vnd=shop_shipping, seller_basis_vnd=seller_basis,
        customer_payable_vnd=payable, vat_rate_bps=0, vat_base_vnd=0, vat_amount_vnd=0)
    add("order_lines", line_id="item-1", order_id=ORDER, sku="sku-1", product_name="Example item",
        qty=1, unit_price_vnd=gmv, line_amount_vnd=gmv)

    paid = {11: 63_000, 18: 0}.get(sample, payable)
    status = {8: "collected_by_carrier", 9: "pending", 11: "partial", 14: "held", 18: "failed"}.get(sample, "success")
    charged_fee = fee + (28_000 if sample == 4 else 0)
    payment_deductions = 0 if sample in {9, 18} else charged_fee + commission + withholding + shop_shipping
    completed = {"collected_by_carrier": delivery_time, "partial": complete_time, "success": complete_time}
    capture_count = 2 if sample == 10 else 1
    for index in range(1, capture_count + 1):
        add("payments", payment_id=f"payment-{index}", order_id=ORDER, channel_code=channel,
            provider_code=provider, method_code=method, provider_txn_id=None if sample == 9 else f"txn-{index}",
            provider_order_ref=ORDER_REF, initiated_at=order_time, completed_at=completed.get(status),
            status=status, amount_vnd=paid, fee_vnd=payment_deductions, net_vnd=paid - payment_deductions,
            payer_name=payer, failure_reason={14: "verification pending", 18: "authorization declined"}.get(sample))

    def payout(index, date, components, transaction):
        settlement, e2e = f"payout-{index}", f"e2e-{index}"
        for line, (kind, value) in enumerate(components.items(), 1):
            if value:
                add("settlement_lines", line_id=f"payout-{index}-line-{line}", settlement_id=settlement,
                    provider_code=provider, provider_txn_id=transaction, channel_order_ref=ORDER_REF,
                    line_type=kind, amount_vnd=value)
        gross = sum(value for value in components.values() if value > 0)
        debits = -sum(value for value in components.values() if value < 0)
        add("settlements", settlement_id=settlement, provider_code=provider, settlement_date=date,
            status="paid", gross_credit_vnd=gross, gross_debit_vnd=debits, net_vnd=gross - debits,
            bank_reference=e2e, bank_account_no=account, paid_out_at=f"{date}T17:30:00+07:00")
        bank_line(gross - debits, date, provider, e2e)
        return gross - debits

    bank_booked = 0
    if sample not in {2, 6, 8, 9, 14, 18, 19}:
        sale = {11: paid, 15: seller_basis}.get(sample, seller_basis + shipping)
        components = dict(sale=sale, platform_subsidy=subsidy, payment_fee=-charged_fee,
                          commission=-commission, withholding=-withholding, shipping_fee=-shop_shipping)
        if sample == 21:
            components["penalty"] = -15_000
        bank_booked = payout(1, payout_day, components, "txn-1")
        if sample == 10:
            payout(2, payout_day, components, "txn-2")
    if sample == 7:
        add("refunds", refund_id="refund-1", payment_id="payment-1", order_id=ORDER,
            provider_refund_id="provider-refund-1", requested_at="2026-11-12T10:00:00+07:00",
            completed_at="2026-11-12T10:05:00+07:00", status="completed", amount_vnd=paid,
            reason_code="RETURN")
        payout(2, "2026-11-13", {"refund": -paid}, "txn-1")
    if sample == 8:
        add("cod_shipments", shipment_id="shipment-1", order_id=ORDER, carrier=provider, tracking_no="parcel-1",
            picked_at=complete_time, delivered_at=delivery_time, cod_amount_vnd=payable, carrier_fee_vnd=fee,
            expected_remit_date="2026-11-18", remittance_status="not_remitted")
    if sample == 9:
        bank_line(payable, day, payer, "transfer-1")
    if sample == 16:
        bank_line(-150_000, "2026-11-12", provider, "dispute-1", description=f"Reference {ORDER_REF}")
    if sample == 19:
        add("cash_drawer_daily", business_date=day, expected_cash_vnd=paid,
            counted_cash_vnd=paid - 20_000, variance_vnd=-20_000)

    fee_booked = {3: 0, 5: 1_507}.get(sample, charged_fee if bank_booked else 0)
    commission_booked = 0 if sample == 13 else commission
    withholding_booked = 0 if sample == 20 else withholding
    cash_booked = paid if sample == 19 else 0
    if sample == 18:
        bank_booked = payable
    liability = subsidy if sample == 12 else 0
    invoice = seller_basis + shipping + subsidy
    open_ar = (invoice - bank_booked - cash_booked - fee_booked - commission_booked
               - withholding_booked - shop_shipping)
    add("ar_subledger", order_id=ORDER, invoice_ar_vnd=invoice, vat_amount_vnd=0,
        revenue_511_vnd=invoice - liability, fee_booked_vnd=fee_booked, commission_booked_vnd=commission_booked,
        withholding_booked_vnd=withholding_booked, shipping_expense_booked_vnd=shop_shipping,
        bank_booked_vnd=bank_booked, cash_booked_vnd=cash_booked, open_ar_vnd=open_ar,
        liability_3387_vnd=liability, updated_at="2026-12-02T18:00:00+07:00")

    (root / "data").mkdir(parents=True)
    (root / "reference").mkdir()
    for name, rows in files.items():
        target = root / name
        if name.startswith("reference/") and name != contract_path:
            shutil.copyfile(BTC / name, target)
            with target.open(encoding="utf-8-sig", newline="") as stream:
                count = sum(1 for _ in csv.DictReader(stream))
        else:
            _write_csv(target, BTC / name, rows)
            count = len(rows)
        manifest["files"][name] = {"md5": hashlib.md5(target.read_bytes()).hexdigest(), "rows": count}
    manifest["order_cases"] = 1
    (root / "data/_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return root
