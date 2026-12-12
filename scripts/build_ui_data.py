"""Build the static data file for the Finora UI prototype.

Reads the hackathon SQLite (read-only), runs a compact, deterministic version of
the reconciliation rules (docs/reconciliation-rules.md) and writes
src/frontend/js/data.js as `window.FINORA_DATA = {...}`.

No LLM, no network. Same input -> same output.

Usage:  python scripts/build_ui_data.py
"""
from __future__ import annotations

import json
import sqlite3
import statistics
from collections import defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "H4B S1_Round 2_Topic 2_dataset" / "ai-merchant-revenue-assurance" / "data" / "revenue_assurance.sqlite"
OUT = ROOT / "src" / "frontend" / "js" / "data.js"

CUTOFF = date(2026, 12, 2)
HOLIDAYS = {date(2026, 9, 2)}
TWO_APPROVER_LIMIT = 1_000_000


# ---------------------------------------------------------------- calendar
def is_bd(d: date) -> bool:
    return d.weekday() < 5 and d not in HOLIDAYS


def next_bd(d: date) -> date:
    d += timedelta(days=1)
    while not is_bd(d):
        d += timedelta(days=1)
    return d


def add_bd(d: date, n: int) -> date:
    for _ in range(n):
        d = next_bd(d)
    return d


def ts(s: str | None) -> datetime | None:
    return datetime.fromisoformat(s) if s else None


def base_day(t: datetime, cutoff_hour: int) -> date:
    d = t.date()
    if is_bd(d) and t.hour < cutoff_hour:
        return d
    return next_bd(d)


def due_dates(t: datetime, sla: int, cutoff_hour: int, grace: int = 1) -> tuple[date, date]:
    payout = add_bd(base_day(t, cutoff_hour), sla)
    return payout, add_bd(payout, grace)


def bps_fee(amount: int, bps: int) -> int:
    return (amount * bps + 5000) // 10000


def iso(d: date | datetime | None) -> str | None:
    return d.isoformat() if d else None


# ---------------------------------------------------------------- load
con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
con.row_factory = sqlite3.Row


def rows(sql: str, *a):
    return [dict(r) for r in con.execute(sql, a)]


def to_int(r: dict, *cols):
    for c in cols:
        r[c] = int(r[c] or 0)
    return r


merchants = rows("select * from merchants order by merchant_id")
orders = [to_int(r, "gmv_vnd", "discount_merchant_vnd", "discount_platform_vnd", "shipping_customer_vnd",
                 "shipping_merchant_vnd", "seller_basis_vnd", "customer_payable_vnd", "oms_paid_amount_vnd")
          for r in rows("select * from sales_orders")]
payments = [to_int(r, "amount_vnd", "fee_vnd", "net_vnd") for r in rows("select * from payments")]
refunds = [to_int(r, "amount_vnd") for r in rows("select * from refunds")]
shipments = [to_int(r, "cod_amount_vnd", "carrier_fee_vnd") for r in rows("select * from cod_shipments")]
settlements = {r["settlement_id"]: to_int(r, "net_vnd") for r in rows("select * from settlements")}
slines = [to_int(r, "amount_vnd") for r in rows("select * from settlement_lines")]
bank = [to_int(r, "amount_vnd") for r in rows("select * from bank_statement")]
ar = {r["order_id"]: to_int(r, *[k for k in r if k.endswith("_vnd")]) for r in rows("select * from ar_subledger")}
cash_days = [to_int(r, "expected_cash_vnd", "counted_cash_vnd", "variance_vnd") for r in rows("select * from cash_drawer_daily")]
contracts = [to_int(r, "percent_bps", "fixed_fee_vnd", "commission_bps", "payment_fee_bps", "withholding_bps",
                    "sla_business_days", "cutoff_hour") for r in rows("select * from merchant_provider_contracts")]
sla = {(r["provider_code"], r["method_code"]): to_int(r, "sla_business_days", "cutoff_hour_local", "grace_business_days")
       for r in rows("select * from sla_policies")}
root_causes = {r["root_cause_code"]: r for r in rows("select * from root_causes")}
tickets = rows("select * from ops_tickets")

order_by_id = {o["order_id"]: o for o in orders}
order_by_ref = {o["channel_order_ref"].strip(): o["order_id"] for o in orders}
pays_by_order = defaultdict(list)
for p in payments:
    pays_by_order[p["order_id"]].append(p)
lines_by_txn = defaultdict(list)
for ln in slines:
    if ln["provider_txn_id"]:
        lines_by_txn[ln["provider_txn_id"]].append(ln)
ship_by_order = {s["order_id"]: s for s in shipments}
refund_by_order = defaultdict(list)
for r in refunds:
    refund_by_order[r["order_id"]].append(r)
bank_by_e2e = {b["end_to_end_id"]: b for b in bank if b["end_to_end_id"]}


def contract_for(mid: str, provider: str, method: str, on: date) -> list[dict]:
    out = []
    for c in contracts:
        if c["merchant_id"] != mid or c["provider_code"] != provider or c["method_code"] != method:
            continue
        f = date.fromisoformat(c["effective_from"])
        t = date.fromisoformat(c["effective_to"]) if c["effective_to"] else date.max
        if f <= on <= t:
            out.append(c)
    return out


# ---------------------------------------------------------------- reconciliation (compact)
findings: list[dict] = []
order_state: dict[str, str] = {}          # order_id -> received | in_transit | exception | open
received_by_order: dict[str, int] = {}
fees_by_order: defaultdict[str, int] = defaultdict(int)
cycle_obs: defaultdict[tuple, list] = defaultdict(list)   # (mid, provider) -> days


def add_finding(o: dict, code: str, exposure: int, evidence: list[str], why: str, extra: dict | None = None):
    rc = root_causes[code]
    stage = rc["loss_stage"]
    two = abs(exposure) > TWO_APPROVER_LIMIT or stage in ("accounting", "excess")
    f = {
        "id": f"CASE-{len(findings) + 1:04d}",
        "order_id": o["order_id"] if o else None,
        "merchant_id": o["merchant_id"] if o else extra.get("merchant_id"),
        "channel": o["channel_code"] if o else None,
        "code": code,
        "name": rc["name_vi"],
        "definition": rc["definition_vi"],
        "action": rc["default_action_vi"],
        "owner": rc["default_owner"] or None,
        "stage": stage,
        "difficulty": rc["difficulty"],
        "is_exception": rc["is_exception"] == "1",
        "exposure": exposure,
        "approvers": 0 if rc["is_exception"] != "1" else (2 if two else 1),
        "evidence": evidence,
        "why": why,
        "order_time": o["order_time"] if o else None,
    }
    if extra:
        f.update({k: v for k, v in extra.items() if k != "merchant_id"})
    findings.append(f)
    return f


for o in orders:
    oid, mid = o["order_id"], o["merchant_id"]
    pays = pays_by_order.get(oid, [])
    ok = [p for p in pays if p["status"] == "success"]
    state = "received"

    # order mapping: gateway ref wins
    for p in pays:
        ref_oid = order_by_ref.get((p["provider_order_ref"] or "").strip())
        if ref_oid and ref_oid != oid:
            add_finding(o, "ORDER_MAPPING_ERROR", 0, [p["payment_id"], p["provider_order_ref"]],
                        f"Cổng ghi mã {p['provider_order_ref']} thuộc {ref_oid}, OMS gắn vào {oid}.",
                        {"rule": "MT-REF-01"})
            state = "exception"

    if len(ok) > 1:
        extra = ok[1:]
        add_finding(o, "DUPLICATE_CAPTURE", -sum(p["net_vnd"] for p in extra),
                    [p["payment_id"] for p in ok],
                    f"{len(ok)} giao dịch thành công cùng số tiền {ok[0]['amount_vnd']:,}₫ cho một đơn.".replace(",", "."),
                    {"rule": "EV-DUP-01"})
        state = "exception"

    for p in pays:
        prov, meth = p["provider_code"], p["method_code"]
        pol = sla.get((prov, meth), {"sla_business_days": 1, "cutoff_hour_local": 17, "grace_business_days": 1})
        st = p["status"]
        t_start = ts(p["completed_at"]) or ts(p["initiated_at"])

        if st == "partial":
            add_finding(o, "PARTIAL_PAYMENT", o["customer_payable_vnd"] - p["amount_vnd"], [p["payment_id"]],
                        f"Khách trả {p['amount_vnd']:,}₫ trên {o['customer_payable_vnd']:,}₫.".replace(",", "."),
                        {"rule": "EV-PART-01"})
            state = "exception"
            continue
        if st == "failed" and o["oms_payment_status"] == "paid":
            add_finding(o, "FALSE_PAYMENT_SUCCESS", o["customer_payable_vnd"], [p["payment_id"]],
                        f"Cổng báo {p['failure_reason'] or 'thất bại'}, OMS vẫn ghi đã thu.", {"rule": "EV-FPS-01"})
            state = "exception"
            continue
        if st == "pending" and meth == "TRANSFER":
            add_finding(o, "TRANSFER_UNMATCHED", p["amount_vnd"], [p["payment_id"]],
                        "Đơn chờ chuyển khoản; có báo có cùng số tiền nhưng nội dung không ghi mã đơn.",
                        {"rule": "MT-BANK-03"})
            state = "exception"
            continue
        if meth == "COD":
            s = ship_by_order.get(oid)
            if not s:
                continue
            due, grace = due_dates(ts(o["order_time"]), pol["sla_business_days"], pol["cutoff_hour_local"])
            fees_by_order[oid] += s["carrier_fee_vnd"]
            net = s["cod_amount_vnd"] - s["carrier_fee_vnd"]
            if s["remittance_status"] == "remitted":
                received_by_order[oid] = received_by_order.get(oid, 0) + net
                cycle_obs[(mid, prov)].append((ts(s["remitted_at"]).date() - ts(o["order_time"]).date()).days)
            elif CUTOFF > grace:
                add_finding(o, "COD_NOT_REMITTED", net, [s["shipment_id"], p["payment_id"]],
                            f"Đặt {ts(o['order_time']):%d/%m} → hạn nộp {due:%d/%m}, ân hạn {grace:%d/%m}. Ngày chốt 02/12 đã quá hạn.",
                            {"rule": "EV-COD-01", "due": iso(due), "grace": iso(grace), "carrier": prov})
                state = "exception"
            else:
                add_finding(o, "IN_TRANSIT", 0, [s["shipment_id"]],
                            f"Hạn nộp {due:%d/%m}, ân hạn {grace:%d/%m}. Chưa cần làm gì, kiểm lại {next_bd(grace):%d/%m}.",
                            {"rule": "EV-TRN-01", "due": iso(due), "grace": iso(grace), "pending_amount": net,
                             "recheck": iso(next_bd(grace)), "carrier": prov})
                if state == "received":
                    state = "in_transit"
            continue
        if st not in ("success", "held") or meth == "CASH":
            if meth == "CASH" and st == "success":
                received_by_order[oid] = received_by_order.get(oid, 0) + p["amount_vnd"]
            continue

        lines = lines_by_txn.get(p["provider_txn_id"], [])
        due, grace = due_dates(t_start, pol["sla_business_days"], pol["cutoff_hour_local"])
        if not lines:
            if CUTOFF <= grace:
                add_finding(o, "IN_TRANSIT", 0, [p["payment_id"]],
                            f"Hạn payout {due:%d/%m}, ân hạn {grace:%d/%m}. Kiểm lại {next_bd(grace):%d/%m}.",
                            {"rule": "EV-TRN-01", "due": iso(due), "grace": iso(grace), "pending_amount": p["net_vnd"],
                             "recheck": iso(next_bd(grace)), "provider": prov})
                if state == "received":
                    state = "in_transit"
            elif st == "held":
                add_finding(o, "PROVIDER_HOLD", p["net_vnd"], [p["payment_id"]],
                            f"{prov} giữ tiền ({p['failure_reason'] or 'hold'}) đã quá ân hạn {grace:%d/%m}.",
                            {"rule": "EV-HOLD-01", "due": iso(due), "grace": iso(grace), "provider": prov})
                state = "exception"
            else:
                add_finding(o, "SETTLEMENT_LATE", p["net_vnd"], [p["payment_id"]],
                            f"Payout kỳ vọng {due:%d/%m}, ân hạn {grace:%d/%m}; chưa có dòng quyết toán.",
                            {"rule": "EV-LATE-01", "due": iso(due), "grace": iso(grace), "provider": prov})
                state = "exception"
            continue

        # settled: money, fees, cycle
        stl = settlements.get(lines[0]["settlement_id"])
        by_type = defaultdict(int)
        for ln in lines:
            by_type[ln["line_type"]] += ln["amount_vnd"]
        net_line = sum(by_type.values())
        received_by_order[oid] = received_by_order.get(oid, 0) + net_line
        fee_total = -sum(v for k, v in by_type.items() if k in ("payment_fee", "commission", "withholding", "shipping_fee", "penalty"))
        fee_total = max(fee_total, p["fee_vnd"]) if not by_type.get("payment_fee") and p["fee_vnd"] else fee_total
        fees_by_order[oid] += fee_total
        if stl and stl["paid_out_at"]:
            cycle_obs[(mid, prov)].append((ts(stl["paid_out_at"]).date() - t_start.date()).days)

        cts = contract_for(mid, prov, meth, t_start.date())
        a = ar.get(oid, {})
        # direct-channel fee check (deducted in payout or in payment record)
        actual_fee = -by_type.get("payment_fee", 0) or p["fee_vnd"]
        if cts and not any(c["commission_bps"] for c in cts):
            expected = [bps_fee(p["amount_vnd"], c["percent_bps"]) + c["fixed_fee_vnd"] for c in cts]
            if actual_fee > max(expected):
                add_finding(o, "FEE_OVERCHARGE", actual_fee - max(expected), [p["payment_id"], lines[0]["line_id"]],
                            f"Phí trừ {actual_fee:,}₫, hợp đồng {max(expected):,}₫ ({cts[0]['contract_id']}).".replace(",", "."),
                            {"rule": "FC-FEE-01"})
                state = "exception"
            elif a and a.get("fee_booked_vnd", 0) < actual_fee and actual_fee:
                stale = prov == "MOMO" and t_start.date() >= date(2026, 10, 15) and a["fee_booked_vnd"] == bps_fee(p["amount_vnd"], 110)
                add_finding(o, "STALE_FEE_SCHEDULE" if stale else "FEE_NOT_ACCRUED", 0, [lines[0]["line_id"], oid],
                            (f"Sổ ghi phí {a['fee_booked_vnd']:,}₫ theo biểu 110 bps; hợp đồng từ 15/10 là 150 bps ({actual_fee:,}₫)."
                             if stale else f"Payout trừ phí {actual_fee:,}₫, sổ mới ghi {a['fee_booked_vnd']:,}₫.").replace(",", "."),
                            {"rule": "AC-FEE-02" if stale else "AC-FEE-01"})
                state = "exception"
        if a and by_type.get("commission") and a.get("commission_booked_vnd", 0) < -by_type["commission"]:
            add_finding(o, "COMMISSION_NOT_ACCRUED", 0, [lines[0]["line_id"]],
                        f"Hoa hồng trên payout {-by_type['commission']:,}₫, sổ ghi {a['commission_booked_vnd']:,}₫.".replace(",", "."),
                        {"rule": "AC-COM-01"})
            state = "exception"
        if a and by_type.get("withholding") and a.get("withholding_booked_vnd", 0) < -by_type["withholding"]:
            add_finding(o, "WITHHOLDING_NOT_ACCRUED", 0, [lines[0]["line_id"]],
                        f"Khấu trừ trên payout {-by_type['withholding']:,}₫, sổ ghi {a['withholding_booked_vnd']:,}₫.".replace(",", "."),
                        {"rule": "AC-WHT-01"})
            state = "exception"
        if a and by_type.get("platform_subsidy") and a.get("liability_3387_vnd", 0) > 0:
            add_finding(o, "PLATFORM_SUBSIDY_MISSING", 0, [lines[0]["line_id"]],
                        f"Sàn trợ {by_type['platform_subsidy']:,}₫, sổ treo 3387 {a['liability_3387_vnd']:,}₫.".replace(",", "."),
                        {"rule": "AC-SUB-01"})
            state = "exception"
        if o["shipping_customer_vnd"] and o["channel_code"] in ("WEB", "POS") and by_type.get("sale", 0) == o["customer_payable_vnd"] - o["shipping_customer_vnd"]:
            add_finding(o, "SHIPPING_OMITTED", o["shipping_customer_vnd"], [lines[0]["line_id"]],
                        f"Khách trả ship {o['shipping_customer_vnd']:,}₫, payout chỉ có tiền hàng.".replace(",", "."),
                        {"rule": "MT-SHIP-01"})
            state = "exception"
        if by_type.get("penalty") and o["delivered_at"] and o["promise_deliver_by"] and ts(o["delivered_at"]) <= ts(o["promise_deliver_by"]):
            add_finding(o, "PAYOUT_NETTING", -by_type["penalty"], [lines[0]["line_id"]],
                        f"Bị phạt {-by_type['penalty']:,}₫ dù giao {ts(o['delivered_at']):%d/%m %H:%M}, trước hạn {ts(o['promise_deliver_by']):%d/%m %H:%M}.".replace(",", "."),
                        {"rule": "MT-PEN-01"})
            state = "exception"
        if by_type.get("refund") and a and a.get("revenue_511_vnd", 0) > 0:
            add_finding(o, "REFUND_NOT_SYNCED", 0, [lines[0]["line_id"]] + [r["refund_id"] for r in refund_by_order.get(oid, [])],
                        f"Payout đã trừ hoàn {-by_type['refund']:,}₫, sổ còn doanh thu {a['revenue_511_vnd']:,}₫.".replace(",", "."),
                        {"rule": "AC-RFD-01"})
            state = "exception"

    if o["fulfillment_status"] == "cancelled" and ok and not refund_by_order.get(oid):
        add_finding(o, "CANCEL_NOT_REFUNDED", -sum(p["net_vnd"] for p in ok), [p["payment_id"] for p in ok],
                    "Đơn đã hủy, tiền đã về, chưa có giao dịch hoàn.", {"rule": "EV-CAN-01"})
        state = "exception"
    if not pays:
        state = "open"
    order_state[oid] = state

# cash drawer shortage -> largest cash order that day
cash_orders = defaultdict(list)
for p in payments:
    if p["method_code"] == "CASH" and p["status"] == "success":
        o = order_by_id[p["order_id"]]
        cash_orders[(p["merchant_id"], o["order_time"][:10])].append(o)
for cd in cash_days:
    if cd["variance_vnd"] < 0:
        cands = sorted(cash_orders.get((cd["merchant_id"], cd["business_date"]), []),
                       key=lambda o: (o["customer_payable_vnd"], o["order_id"]))
        if cands:
            o = cands[-1]
            add_finding(o, "CASH_DRAWER_SHORT", -cd["variance_vnd"], [f"KQ-{cd['merchant_id']}-{cd['business_date']}"],
                        f"Kiểm quỹ {cd['business_date'][8:]}/{cd['business_date'][5:7]}: POS {cd['expected_cash_vnd']:,}₫, đếm được {cd['counted_cash_vnd']:,}₫.".replace(",", "."),
                        {"rule": "EV-CASH-01"})
            order_state[o["order_id"]] = "exception"

# chargebacks from bank debits
for b in bank:
    if b["description"].startswith("CHARGEBACK"):
        ref = b["description"].split()[-1]
        oid = order_by_ref.get(ref)
        if oid:
            o = order_by_id[oid]
            add_finding(o, "CHARGEBACK", -b["amount_vnd"], [b["statement_line_id"], b["bank_ref"]],
                        f"Sao kê {b['booking_date'][8:]}/{b['booking_date'][5:7]} trừ {-b['amount_vnd']:,}₫ tranh chấp thẻ.".replace(",", "."),
                        {"rule": "MT-CB-01"})
            order_state[oid] = "exception"

# ---------------------------------------------------------------- per-merchant analytics
PROVIDER_LABEL = {
    "CASH": "Tiền mặt", "VIETQR": "VietQR", "MOMO": "MoMo", "ZALOPAY": "ZaloPay", "VNPAY": "VNPAY QR",
    "ONEPAY": "Thẻ (OnePay)", "BANK_TRANSFER": "Chuyển khoản", "GRABFOOD": "GrabFood", "SHOPEEFOOD": "ShopeeFood",
    "GHN": "COD GHN", "GHTK": "COD GHTK", "JNT": "COD J&T", "SHOPEE": "Shopee", "TIKTOK": "TikTok Shop", "LAZADA": "Lazada",
}
METHOD_GROUP = {"CASH": "Tiền mặt", "VIETQR": "QR", "QR_GATEWAY": "QR", "EWALLET": "Ví điện tử", "CARD": "Thẻ",
                "TRANSFER": "Chuyển khoản", "COD": "COD", "ESCROW": "Sàn / App giao đồ ăn"}


def month_key(s: str) -> str:
    return s[:7]


months = sorted({month_key(o["order_time"]) for o in orders})
fz_by_merchant = defaultdict(list)
for f in findings:
    fz_by_merchant[f["merchant_id"]].append(f)

out_merchants = []
bench_rows = []
for m in merchants:
    mid = m["merchant_id"]
    mos = [o for o in orders if o["merchant_id"] == mid]
    mpays = [p for p in payments if p["merchant_id"] == mid]
    gmv = sum(o["gmv_vnd"] for o in mos)
    payable = sum(o["customer_payable_vnd"] for o in mos if o["fulfillment_status"] != "cancelled")
    fees = sum(fees_by_order.get(o["order_id"], 0) for o in mos)
    received = sum(received_by_order.get(o["order_id"], 0) for o in mos)
    mf = fz_by_merchant.get(mid, [])
    exc = [f for f in mf if f["is_exception"]]
    transit = [f for f in mf if f["code"] == "IN_TRANSIT"]

    monthly = []
    for mk in months:
        mo = [o for o in mos if month_key(o["order_time"]) == mk]
        bank_in = sum(b["amount_vnd"] for b in bank if b["merchant_id"] == mid and b["booking_date"][:7] == mk
                      and b["description"].startswith("PAYOUT"))
        cash_in = sum(p["amount_vnd"] for p in mpays if p["method_code"] == "CASH" and p["status"] == "success"
                      and month_key(p["initiated_at"]) == mk)
        monthly.append({"month": mk, "orders": len(mo), "gmv": sum(o["gmv_vnd"] for o in mo),
                        "payable": sum(o["customer_payable_vnd"] for o in mo),
                        "fees": sum(fees_by_order.get(o["order_id"], 0) for o in mo),
                        "received": bank_in + cash_in})

    # daily payouts into bank, last 45 days of period
    start = CUTOFF - timedelta(days=44)
    daily = []
    for i in range(45):
        d = start + timedelta(days=i)
        ds = d.isoformat()
        daily.append({"d": ds,
                      "in": sum(b["amount_vnd"] for b in bank if b["merchant_id"] == mid and b["booking_date"] == ds and b["amount_vnd"] > 0
                                and b["description"].startswith("PAYOUT")),
                      "orders": sum(1 for o in mos if o["order_time"][:10] == ds)})

    # channel / provider economics
    prov_rows = []
    by_prov = defaultdict(list)
    for p in mpays:
        if p["status"] in ("success", "held", "partial", "collected_by_carrier", "pending"):
            by_prov[(p["provider_code"], p["method_code"])].append(p)
    for (prov, meth), ps in sorted(by_prov.items(), key=lambda kv: -sum(p["amount_vnd"] for p in kv[1])):
        amt = sum(p["amount_vnd"] for p in ps)
        fee = sum(fees_by_order.get(p["order_id"], 0) for p in ps) if meth in ("ESCROW", "COD") else sum(
            (fees_by_order.get(p["order_id"], 0) or p["fee_vnd"]) for p in ps)
        c_now = contract_for(mid, prov, meth, CUTOFF)
        pol = sla.get((prov, meth), {})
        obs = cycle_obs.get((mid, prov), [])
        prov_rows.append({
            "provider": prov, "method": meth, "label": PROVIDER_LABEL.get(prov, prov), "group": METHOD_GROUP.get(meth, meth),
            "count": len(ps), "amount": amt, "fee": fee,
            "fee_bps": round(fee * 10000 / amt) if amt else 0,
            "contract_bps": (c_now[0]["percent_bps"] + c_now[0]["commission_bps"] + c_now[0]["payment_fee_bps"] + c_now[0]["withholding_bps"]) if c_now else None,
            "fixed_fee": c_now[0]["fixed_fee_vnd"] if c_now else 0,
            "sla_days": pol.get("sla_business_days"),
            "cycle_days": round(statistics.mean(obs), 1) if obs else None,
            "exceptions": sum(1 for f in exc if any(p["order_id"] == f["order_id"] for p in ps)),
        })

    # COD carriers
    cod = []
    for carrier in ("GHN", "GHTK", "JNT"):
        ss = [s for s in shipments if s["merchant_id"] == mid and s["carrier"] == carrier]
        c_now = contract_for(mid, carrier, "COD", CUTOFF)
        if not ss and not c_now:
            continue
        rem = [s for s in ss if s["remittance_status"] == "remitted"]
        cod.append({
            "carrier": carrier, "label": PROVIDER_LABEL[carrier], "count": len(ss),
            "amount": sum(s["cod_amount_vnd"] for s in ss), "fee": sum(s["carrier_fee_vnd"] for s in ss),
            "percent_bps": c_now[0]["percent_bps"] if c_now else None, "fixed_fee": c_now[0]["fixed_fee_vnd"] if c_now else None,
            "remit_days": round(statistics.mean([(ts(s["remitted_at"]).date() - ts(s["picked_at"]).date()).days for s in rem]), 1) if rem else None,
            "pending": sum(1 for s in ss if s["remittance_status"] != "remitted"),
            "overdue": sum(1 for f in exc if f["code"] == "COD_NOT_REMITTED" and f.get("carrier") == carrier),
        })

    # contracts snapshot for simulation
    ctr = {}
    for c in contract_for_all if False else contracts:  # noqa: SIM
        if c["merchant_id"] == mid and (not c["effective_to"] or date.fromisoformat(c["effective_to"]) >= CUTOFF):
            ctr[c["provider_code"] + ("_" + c["rail_code"] if c["provider_code"] == "ONEPAY" else "")] = {
                "percent_bps": c["percent_bps"], "fixed": c["fixed_fee_vnd"], "commission_bps": c["commission_bps"],
                "payment_fee_bps": c["payment_fee_bps"], "withholding_bps": c["withholding_bps"], "sla": c["sla_business_days"]}

    # repeat customers (masked phone + name)
    cust = defaultdict(int)
    for o in mos:
        cust[(o["customer_name"], o["customer_phone_masked"])] += 1
    repeat_orders = sum(n for n in cust.values() if n > 1)

    status_money = defaultdict(int)
    for o in mos:
        stt = order_state.get(o["order_id"], "open")
        status_money[stt] += o["customer_payable_vnd"]

    recent = sorted(mos, key=lambda o: o["order_time"], reverse=True)[:8]
    recent_out = []
    for o in recent:
        ps = pays_by_order.get(o["order_id"], [])
        recent_out.append({"order_id": o["order_id"], "time": o["order_time"], "channel": o["channel_code"],
                           "method": PROVIDER_LABEL.get(ps[0]["provider_code"], "") if ps else "",
                           "customer": (o["customer_name"] or "").split()[-1] if o["customer_name"] else "",
                           "amount": o["customer_payable_vnd"], "state": order_state.get(o["order_id"], "open")})

    cycles = [d for (mm, _), v in cycle_obs.items() if mm == mid for d in v]
    digital = sum(p["amount_vnd"] for p in mpays if p["method_code"] not in ("CASH", "COD"))
    tot_amt = sum(p["amount_vnd"] for p in mpays) or 1
    k = {
        "orders": len(mos), "gmv": gmv, "payable": payable, "fees": fees, "received": received,
        "fee_rate_bps": round(fees * 10000 / payable) if payable else 0,
        "exposure_short": sum(f["exposure"] for f in exc if f["exposure"] > 0),
        "exposure_excess": -sum(f["exposure"] for f in exc if f["exposure"] < 0),
        "in_transit": sum(f.get("pending_amount", 0) for f in transit),
        "exceptions": len(exc), "in_transit_count": len(transit),
        "cycle_days": round(statistics.mean(cycles), 2) if cycles else 0,
        "digital_share": round(digital / tot_amt, 3),
        "cod_share": round(sum(p["amount_vnd"] for p in mpays if p["method_code"] == "COD") / tot_amt, 3),
        "cash_share": round(sum(p["amount_vnd"] for p in mpays if p["method_code"] == "CASH") / tot_amt, 3),
        "marketplace_share": round(sum(p["amount_vnd"] for p in mpays if p["method_code"] == "ESCROW") / tot_amt, 3),
        "repeat_share": round(repeat_orders / len(mos), 3) if mos else 0,
        "days": (CUTOFF - date(2026, 9, 1)).days + 1,
    }
    bench_rows.append((mid, m["business_type"], k))
    out_merchants.append({
        "id": mid, "name": m["trade_name"], "legal_name": m["legal_name"], "type": m["business_type"],
        "size": m["size_band"], "industry": m["industry_name"], "industry_code": m["industry_code"], "city": m["city"],
        "channels": m["channels"].split("|"), "vat": m["vat_registered"] == "1", "kpi": k, "monthly": monthly,
        "daily": daily, "providers": prov_rows, "cod": cod, "contracts": ctr,
        "status_money": dict(status_money), "recent": recent_out,
    })

# peer benchmarks (quartiles over all merchants, and by business type)
def quart(vals):
    v = sorted(vals)
    if not v:
        return None
    q = statistics.quantiles(v, n=4) if len(v) > 1 else [v[0]] * 3
    return {"min": v[0], "q1": q[0], "median": q[1], "q3": q[2], "max": v[-1]}


bench = {}
for key in ("fee_rate_bps", "cycle_days", "digital_share", "cod_share"):
    bench[key] = quart([k[key] for _, _, k in bench_rows])
bench["exception_rate"] = quart([k["exceptions"] / k["orders"] for _, _, k in bench_rows if k["orders"]])

# carrier reliability across the dataset (for "switch carrier" scenarios)
carriers = {}
for carrier in ("GHN", "GHTK", "JNT"):
    ss = [s for s in shipments if s["carrier"] == carrier]
    rem = [s for s in ss if s["remittance_status"] == "remitted"]
    overdue = sum(1 for f in findings if f["code"] == "COD_NOT_REMITTED" and f.get("carrier") == carrier)
    carriers[carrier] = {
        "label": PROVIDER_LABEL[carrier], "shipments": len(ss),
        "avg_fee_rate_bps": round(sum(s["carrier_fee_vnd"] for s in ss) * 10000 / max(1, sum(s["cod_amount_vnd"] for s in ss))),
        "remit_days": round(statistics.mean([(ts(s["remitted_at"]).date() - ts(s["picked_at"]).date()).days for s in rem]), 1) if rem else None,
        "overdue_rate": round(overdue / len(ss), 3) if ss else 0,
    }

for f in findings:
    f.pop("definition", None) if False else None

data = {
    "generated_from": "revenue_assurance.sqlite",
    "cutoff": CUTOFF.isoformat(),
    "months": months,
    "merchants": out_merchants,
    "findings": findings,
    "benchmarks": bench,
    "carriers": carriers,
    "root_causes": {k: {"name": v["name_vi"], "stage": v["loss_stage"], "owner": v["default_owner"],
                        "definition": v["definition_vi"], "action": v["default_action_vi"], "exception": v["is_exception"] == "1"}
                    for k, v in root_causes.items()},
    "tickets_open": sum(1 for t in tickets if t["status"] != "closed"),
}

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text("window.FINORA_DATA = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")

# console summary
cnt = defaultdict(int)
for f in findings:
    cnt[f["code"]] += 1
print(f"wrote {OUT.relative_to(ROOT)}  ({OUT.stat().st_size // 1024} KB)")
print("findings:", dict(sorted(cnt.items(), key=lambda kv: -kv[1])))
for oid in ("ORD-00047", "ORD-00373", "ORD-02186"):
    for f in findings:
        if f["order_id"] == oid:
            print(oid, f["code"], f["exposure"], "approvers", f["approvers"], f.get("why"))
