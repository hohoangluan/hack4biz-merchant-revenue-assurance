"""Count observable shapes in each input package before inspecting any Finora result."""
from collections import Counter, defaultdict

from .build import SOURCE, OUTPUT, read_csv, write_csv


def batch_totals(package):
    # Oracle from raw evidence, kept out of the engine and its score.
    def rows(name):
        return read_csv(package / f"data/{name}.csv")[1]
    lines, bank = Counter(), Counter()
    for row in rows("settlement_lines"):
        lines[row["settlement_id"]] += int(row["amount_vnd"])
    for row in rows("bank_statement"):
        bank[row["merchant_id"], row["end_to_end_id"]] += int(row["amount_vnd"])
    result = {}
    for row in rows("settlements"):
        sid = row["settlement_id"]
        result[sid] = (lines[sid], int(row["net_vnd"]), bank[row["merchant_id"], row["bank_reference"]])
    return result


def counts(package):
    def rows(name):
        return read_csv(package / "data" / f"{name}.csv")[1]

    orders = {o["order_id"]: o for o in rows("sales_orders")}
    payments = rows("payments")
    paid = {p["payment_id"]: int(p["amount_vnd"]) for p in payments}
    txns = defaultdict(dict)
    events = Counter()
    for p in payments:
        if p["status"] == "success":
            key = (p["merchant_id"], p["provider_code"], p["provider_txn_id"] or p["payment_id"])
            events[key] += 1
            txns[p["order_id"]][key] = paid[p["payment_id"]]
    multiple = {oid: sum(parts.values()) for oid, parts in txns.items() if len(parts) > 1}
    refunds = rows("refunds")
    reversed_ids = Counter((r["merchant_id"], r["provider_refund_id"] or r["refund_id"]) for r in refunds)
    by_payment = defaultdict(set)
    for r in refunds:
        if r["status"] == "completed":
            by_payment[r["payment_id"]].add(r["provider_refund_id"] or r["refund_id"])
    totals = batch_totals(package)
    bank = defaultdict(list)
    for b in rows("bank_statement"):
        if b["end_to_end_id"]:
            bank[b["merchant_id"], b["end_to_end_id"]].append(int(b["amount_vnd"]))
    groups = [bank[r["merchant_id"], r["bank_reference"]] for r in rows("settlements")]
    cash = rows("cash_drawer_daily")
    return {
        "Đơn hàng": len(orders),
        "Đơn có nhiều giao dịch thành công khác nhau": len(multiple),
        "Đơn trả nhiều phần vừa đủ tiền": sum(v == int(orders[k]["customer_payable_vnd"])
                                              for k, v in multiple.items()),
        "Mã giao dịch thành công lặp lại": sum(v > 1 for v in events.values()),
        "Đơn có nhiều lần thu thành công và có bản ghi hoàn": len(set(multiple) & {r["order_id"] for r in refunds}),
        "Đơn hủy có bản ghi hoàn": len({r["order_id"] for r in refunds
                                       if orders[r["order_id"]]["fulfillment_status"] == "cancelled"}),
        "Bản ghi hoàn đang chờ": sum(r["status"] == "pending" for r in refunds),
        "Bản ghi hoàn thất bại": sum(r["status"] == "failed" for r in refunds),
        "Bản ghi hoàn thành công nhỏ hơn tiền đã thu": sum(
            r["status"] == "completed" and int(r["amount_vnd"]) < paid[r["payment_id"]] for r in refunds),
        "Lần thu có nhiều mã hoàn thành công khác nhau": sum(len(v) > 1 for v in by_payment.values()),
        "Mã hoàn lặp lại": sum(v > 1 for v in reversed_ids.values()),
        "Lô quyết toán": len(groups),
        "Lô có nhiều dòng sao kê cùng tham chiếu": sum(len(g) > 1 for g in groups),
        "Lô có cả báo có và báo nợ cùng tham chiếu": sum(
            any(a < 0 for a in g) and any(a > 0 for a in g) for g in groups),
        "Lô có tổng chi tiết khác tiêu đề": sum(a != b for a, b, _ in totals.values()),
        "Lô có tiêu đề khác tổng sao kê": sum(b != c for _, b, c in totals.values()),
        "Lô bù trừ về 0 và không phát sinh sao kê": sum(
            int(r["net_vnd"]) == 0 and not group for r, group in zip(rows("settlements"), groups)),
        "Kỳ kiểm quỹ": len(cash),
        "Kỳ đếm thừa quỹ": sum(int(c["counted_cash_vnd"]) > int(c["expected_cash_vnd"]) for c in cash),
        "Kỳ có cột chênh lệch sai phép tính": sum(int(c["counted_cash_vnd"]) - int(c["expected_cash_vnd"])
                                                  != int(c["variance_vnd"]) for c in cash),
    }


def coverage():
    original, extra = counts(SOURCE), counts(OUTPUT / "package")
    return [dict(metric=k, btc=v, synthetic=extra[k]) for k, v in original.items()]


if __name__ == "__main__":
    result = coverage()
    write_csv(OUTPUT / "coverage.csv", result[0].keys(), result)
    print(f"{sum(r['btc'] == 0 and r['synthetic'] > 0 for r in result)} previously absent patterns")
