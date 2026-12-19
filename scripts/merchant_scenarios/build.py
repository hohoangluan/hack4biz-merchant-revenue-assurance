"""Reproducible, isolated merchant fixtures. Run with python -B -m scripts.merchant_scenarios.build."""
import argparse
import csv
import hashlib
import json
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from .catalog import scenarios

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "H4B S1_Round 2_Topic 2_dataset" / "ai-merchant-revenue-assurance"
OUTPUT = ROOT / "datasets/merchant-scenarios"
COMBINED = ROOT / "var/merchant-scenarios/combined"
VN = timezone(timedelta(hours=7))
DAY = timedelta(days=1)
SHARED = {"root_causes", "chart_of_accounts", "sla_policies"}
SHOPS = {
    901: ("Cửa hàng đa thanh toán", "POS|WEB", {"VIETQR", "VNPAY", "ONEPAY"}),
    902: ("Cửa hàng giao tận nơi", "WEB", {"GHN"}),
    903: ("Cửa hàng tại quầy", "POS", {"CASH", "MOMO"}),
    904: ("Cửa hàng trên sàn", "SHOPEE", {"SHOPEE"}),
}


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        return reader.fieldnames, list(reader)


def write_csv(path, fields, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def digest(path):
    return hashlib.md5(path.read_bytes(), usedforsecurity=False).hexdigest()


def day(mmdd):
    return date.fromisoformat("2026-" + mmdd)


def at(d, hour, minute=0):
    return datetime(d.year, d.month, d.day, hour, minute, tzinfo=VN).isoformat()


def working(d):
    return d.weekday() < 5 and d != day("09-02")


def payout_date(d, hour, contract):
    if hour >= int(contract["cutoff_hour"]):
        d += DAY
    while not working(d):
        d += DAY
    for _ in range(int(contract["sla_business_days"])):
        d += DAY
        while not working(d):
            d += DAY
    return d


def pct(amount, bps):
    return (amount * int(bps) + 5000) // 10000


def account(mid):
    return "TEST" + mid[-3:]


def shop_records(t, contracts):
    for number, (name, channels, providers) in SHOPS.items():
        mid = f"MCH-{number}"
        title = f"Mô phỏng {number} · {name}"
        t["merchants"].append(dict(merchant_id=mid, legal_name=title, trade_name=title,
            business_type="household", mst=f"TEST-{number}", industry_code="RETAIL",
            industry_name="Bán lẻ", city="Hà Nội", vat_registered=0, size_band="micro",
            bank_name="VPBank", bank_account_no=account(mid), bank_account_name=title,
            onboarded_date="2026-08-01", channels=channels))
        t["bank_accounts"].append(dict(merchant_id=mid, bank_name="VPBank", account_no=account(mid),
            account_name=title, currency="VND", opening_date="2026-08-01", opening_balance_vnd=0))
        for c in contracts:
            if c["merchant_id"] == "MCH-010" and c["provider_code"] in providers:
                t["merchant_provider_contracts"].append(
                    dict(c, merchant_id=mid, contract_id=f"SIM-{number}-{c['contract_id']}"))


def contract_for(t, mid, rail, d):
    matches = [c for c in t["merchant_provider_contracts"] if c["merchant_id"] == mid
               and (c["rail_code"] == rail or (rail == "GHN" and c["provider_code"] == rail))
               and c["effective_from"] <= str(d) <= (c["effective_to"] or "9999-12-31")]
    if len(matches) != 1:
        raise ValueError((mid, rail, d, matches))
    return matches[0]


def ledger(t, keys, stamp, invoice, held, fee, commission, withheld, bank, cash):
    # Accounting reflects order postings. Unallocated charges and bank differences
    # remain for reconciliation at batch level, without inventing a per-order allocation.
    balance = invoice + held - fee - commission - withheld - bank - cash
    t["ar_subledger"].append(dict(**keys, invoice_ar_vnd=invoice + held, revenue_511_vnd=invoice,
        vat_amount_vnd=0, fee_booked_vnd=fee, commission_booked_vnd=commission,
        withholding_booked_vnd=withheld, shipping_expense_booked_vnd=0, bank_booked_vnd=bank,
        cash_booked_vnd=cash, open_ar_vnd=balance, liability_3387_vnd=held, updated_at=stamp))
    for debit, credit, amount, memo in [
        ("131", "511", invoice, "Doanh thu"), ("131", "3387", held, "Tiền khách chờ xử lý"),
        ("642", "131", fee, "Phí thanh toán"), ("6422", "131", commission, "Hoa hồng"),
        ("811", "131", withheld, "Khấu trừ"), ("112", "131", bank, "Báo cáo quyết toán"),
        ("111", "131", cash, "Thu tại quầy"),
    ]:
        if not amount:
            continue
        journal = f"SIMJ-{len(t['gl_journal']) // 2 + 1:05}"
        for idx, code in enumerate((debit, credit), 1):
            t["gl_journal"].append(dict(**keys, journal_id=journal, line_no=idx, posted_at=stamp,
                account_code=code, debit_vnd=amount if idx == 1 else 0, credit_vnd=amount if idx == 2 else 0,
                memo=memo))


def add_refunds(t, keys, order, d, payment):
    done = 0
    for i, (amount, status) in enumerate(order.refunds):
        n = 800001 + len(t["refunds"])
        row = dict(**keys, refund_id=f"REF-{n}", payment_id=payment["payment_id"],
            provider_refund_id=f"SIMREF-{n}", requested_at=at(d, 13 + i),
            completed_at=at(d, 13 + i, 30) if status == "completed" else "", status=status,
            amount_vnd=amount, reason_code="CUSTOMER_REQUEST", reason_text="Khách yêu cầu hoàn")
        t["refunds"].append(row)
        if order.replay_refund:
            t["refunds"].append(dict(row, refund_id=f"REF-{n+1}"))
        if status == "completed":
            done += amount
    return done


def add_order(t, batch, order, groups, mid):
    index = 80001 + len(t["sales_orders"])
    oid, d = f"ORD-{index}", day(order.day)
    keys = dict(order_id=oid, merchant_id=mid)
    cod, cash = order.rail == "GHN", order.rail == "CASH"
    channel = "SHOPEE" if order.rail == "SHOPEE" else "WEB" if cod or order.cancelled else "POS"
    ref = f"{channel}SIM{index}"
    basis = order.amount - order.shipping + order.subsidy
    delivered = at(d + DAY, 14) if cod else at(d, order.hour, 35)
    settled = batch.paid is not None
    t["sales_orders"].append(dict(**keys, channel_code=channel, channel_order_ref=ref,
        order_time=at(d, order.hour), fulfillment_status="cancelled" if order.cancelled else "delivered",
        promise_deliver_by="" if order.cancelled else at(d + (2 * DAY if cod else DAY), 16),
        delivered_at="" if order.cancelled else delivered, cancelled_at=at(d, 12) if order.cancelled else "",
        oms_payment_status="paid", oms_settlement_status="settled" if settled else "pending",
        oms_paid_amount_vnd=order.amount, currency="VND", gmv_vnd=basis, discount_merchant_vnd=0,
        discount_platform_vnd=order.subsidy, shipping_customer_vnd=order.shipping, shipping_merchant_vnd=0,
        seller_basis_vnd=basis, customer_payable_vnd=order.amount, vat_rate_bps=0, vat_base_vnd=0,
        vat_amount_vnd=0, einvoice_status="not_required", customer_name=f"Khách mô phỏng {index}",
        ship_city="Hà Nội"))
    t["order_lines"].append(dict(line_id=f"ITEM-{index}", order_id=oid, sku="SIM-01",
        product_name="Hàng bán lẻ mô phỏng", qty=1, unit_price_vnd=basis, line_amount_vnd=basis))
    parts = order.parts or ((order.amount, order.rail),)
    total_fee = commission = withheld = bank = refunded = 0
    posted = d + DAY if cod else d
    for i, (amount, rail) in enumerate(parts):
        c = contract_for(t, mid, rail, d)
        provider = c["provider_code"]
        due = payout_date(d, order.hour, c)
        paid = due if batch.paid == "scheduled" else day(batch.paid) if settled else None
        if paid:
            posted = max(posted, paid)
        fee = pct(amount, c["percent_bps"]) + pct(amount, c["payment_fee_bps"]) + int(c["fixed_fee_vnd"])
        fee += order.extra_fee
        comm, tax = pct(basis, c["commission_bps"]), pct(basis, c["withholding_bps"])
        total_fee += fee
        commission += comm
        withheld += tax
        n = 800001 + len(t["payments"])
        txn = f"TXN-{n}"
        pay = dict(**keys, payment_id=f"PAY-{n}", channel_code=channel, provider_code=provider,
            method_code=c["method_code"], provider_txn_id=txn, provider_order_ref=ref,
            initiated_at=at(d, order.hour, 2*i+1), completed_at=("" if not settled else delivered)
            if cod else at(d, order.hour, 2*i+2), status="collected_by_carrier" if cod and not settled else "success",
            amount_vnd=amount, fee_vnd=fee+comm+tax, net_vnd=amount-fee-comm-tax,
            payer_name=f"Khách mô phỏng {index}", description=f"Thanh toán {ref}")
        if order.retry:
            t["payments"].append(dict(pay, payment_id=f"PAY-{n+1}", provider_txn_id=f"TXN-{n+1}",
                initiated_at=at(d, order.hour), completed_at="", status="failed",
                failure_reason="TIMEOUT", fee_vnd=0, net_vnd=0))
        t["payments"].append(pay)
        if order.replay:
            t["payments"].append(dict(pay, payment_id=f"PAY-{n+1}"))
        returned = add_refunds(t, keys, order, d, pay) if i == len(parts) - 1 else 0
        refunded += returned
        if cod:
            t["cod_shipments"].append(dict(**keys, shipment_id=f"SHP-{index}", carrier=provider,
                tracking_no=f"TEST-{index}", picked_at=at(d, 13), delivered_at=delivered, cod_amount_vnd=amount,
                carrier_fee_vnd=fee, expected_remit_date=due, remittance_status="remitted" if paid else "pending",
                remitted_at=at(paid, 15) if paid else ""))
            if batch.ticket:
                t["ops_tickets"].append(dict(**keys, ticket_id=f"TKT-{index}", opened_at=at(due+5*DAY, 9),
                    updated_at=at(due+6*DAY, 11), status=batch.ticket, priority="medium",
                    assigned_team="merchant_finance", symptom="Kiểm tra chuyển khoản thu hộ",
                    amount_claimed_vnd=amount-fee, latest_note="Đã liên hệ hãng vận chuyển."))
        if not paid or cash:
            continue
        for kind, value, memo in [
            ("sale", amount + order.subsidy - (order.shipping if order.missing_ship else 0), "Doanh số"),
            ("platform_subsidy", 0 if order.missing_subsidy else order.subsidy, "Trợ giá sàn"),
            ("payment_fee", -fee, "Phí xử lý"), ("commission", -comm, "Hoa hồng"),
            ("withholding", -tax, "Khấu trừ"), ("penalty", -order.penalty, "Phạt giao trễ"),
            ("refund", -returned, "Hoàn tiền"),
        ]:
            if value:
                groups[provider, paid].append((ref, txn, kind, value, memo))
                bank += value
    held = sum(a for a, _ in parts) - refunded - (0 if order.cancelled else order.amount)
    invoice = 0 if order.cancelled else basis + order.shipping + order.subsidy
    ledger(t, keys, at(posted, 19), invoice, held, total_fee,
           0 if order.missing_commission else commission, withheld, bank, order.amount if cash else 0)
    return oid


def settle(t, mid, batch, provider, paid, lines):
    n = 80001 + len(t["settlements"])
    sid, ref = f"STL-{n}", f"E2ESTL{n}"
    keys = dict(merchant_id=mid, provider_code=provider, settlement_id=sid)
    if batch.adjustment:
        lines.append(("", "", "adjustment", batch.adjustment, "Khấu trừ dịch vụ theo kỳ"))
    for idx, (order_ref, txn, kind, value, description) in enumerate(lines, 1):
        t["settlement_lines"].append(dict(**keys, line_id=f"{sid}-{idx:03}", channel_order_ref=order_ref,
            provider_txn_id=txn, line_type=kind, amount_vnd=value, description=description))
    amounts = [line[3] for line in lines] + [batch.header_delta]
    net = sum(amounts)
    t["settlements"].append(dict(**keys, settlement_date=paid, status="paid",
        gross_credit_vnd=sum(max(0, a) for a in amounts), gross_debit_vnd=sum(max(0, -a) for a in amounts),
        net_vnd=net, bank_reference=ref if net else "", bank_account_no=account(mid),
        paid_out_at=at(paid, 16) if net else ""))
    for idx, amount in enumerate(batch.installments or (net + batch.bank_delta,)):
        if not amount:
            continue
        key = 800001 + len(t["bank_statement"])
        booked = paid + idx * DAY if any(a < 0 for a in batch.installments) else paid
        t["bank_statement"].append(dict(statement_line_id=f"BST-{key}", merchant_id=mid, bank_name="VPBank",
            account_no=account(mid), booking_date=booked, value_date=booked, amount_vnd=amount,
            counterparty=provider, description=("Đảo giao dịch " if amount < 0 else "Quyết toán ") + sid,
            bank_ref=f"TESTBANK-{key}", end_to_end_id=ref))
    return sid


def generate(templates):
    t = defaultdict(list)
    shop_records(t, templates)
    index = []
    for batch in scenarios():
        mid = f"MCH-{batch.merchant}"
        groups = defaultdict(list)
        ids = [add_order(t, batch, order, groups, mid) for order in batch.orders]
        settlements = [settle(t, mid, batch, provider, paid, lines)
                       for (provider, paid), lines in groups.items()]
        if batch.orders[0].rail == "CASH":
            expected = sum(o.amount for o in batch.orders)
            t["cash_drawer_daily"].append(dict(merchant_id=mid, business_date=day(batch.orders[0].day),
                expected_cash_vnd=expected, counted_cash_vnd=expected+batch.drawer_delta,
                variance_vnd=0 if batch.stale_variance else batch.drawer_delta, note="Kiểm quỹ cuối ngày"))
        index.append(dict(case_id=batch.code, merchant_id=mid, order_ids="|".join(ids),
                          settlement_ids="|".join(settlements)))
    balances = defaultdict(int)
    t["bank_statement"].sort(key=lambda r: (r["booking_date"], r["statement_line_id"]))
    for row in t["bank_statement"]:
        balances[row["merchant_id"]] += row["amount_vnd"]
        row["balance_after_vnd"] = balances[row["merchant_id"]]
    return t, index


def source_tables():
    manifest = json.loads((SOURCE / "data/_manifest.json").read_text(encoding="utf-8-sig"))
    tables = {}
    for name, meta in manifest["files"].items():
        path = SOURCE / name
        fields, data = read_csv(path)
        if len(data) != meta["rows"] or digest(path) != meta["md5"]:
            raise ValueError(f"Unexpected source bytes or count in {name}")
        tables[name] = fields, data
    return manifest, tables


def write_package(target, manifest, tables, extra, *, combine=False):
    if target.resolve().is_relative_to(SOURCE.resolve()):
        raise ValueError("Refusing to write to the competition source")
    files = {}
    for name, (fields, source) in tables.items():
        table = Path(name).stem
        rows = source if table in SHARED else (source if combine else []) + extra[table]
        write_csv(target / name, fields, rows)
        files[name] = dict(rows=len(rows), md5=digest(target / name))
    body = dict(manifest, order_cases=files["data/sales_orders.csv"]["rows"], files=files)
    (target / "data/_manifest.json").write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8", newline="\n")
    snapshot = Path("docs/vpbank-merchant-services-snapshot.md")
    (target / "docs").mkdir(exist_ok=True)
    (target / snapshot).write_bytes((SOURCE / snapshot).read_bytes())
    return body["order_cases"]


def build(combined=False):
    manifest, tables = source_tables()
    extra, index = generate(tables["reference/merchant_provider_contracts.csv"][1])
    count = write_package(OUTPUT / "package", manifest, tables, extra)
    write_csv(OUTPUT / "index.csv", index[0].keys(), index)
    print(f"{len(index)} scenarios, {count} synthetic orders in {OUTPUT / 'package'}")
    if combined:
        count = write_package(COMBINED, manifest, tables, extra, combine=True)
        print(f"{count} total orders in {COMBINED}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--combined", action="store_true", help="Also write a merged package under var/")
    build(parser.parse_args().combined)
