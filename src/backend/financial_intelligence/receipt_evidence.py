"""Positive, uniquely bound receipt allocations over a date window."""
from datetime import date

from .context import EvaluationContext
from .model import FinancialStateRelease

def incremental_receipts(ctx: EvaluationContext, release: FinancialStateRelease, order_ids: set[str],
                         since: date, through: date, partner: str | None) -> tuple[int, set[date], tuple[str, ...]]:
    banks = {row.key: row.get('booking_date') for row in ctx.snapshot.records('bank_statement')
             if row.merchant_id == release.merchant_id}
    lines = {row.key: row for row in ctx.snapshot.records('settlement_lines')
             if row.merchant_id == release.merchant_id}
    providers = {row.key: row.get('provider_code') for row in ctx.snapshot.records('settlements')
                 if row.merchant_id == release.merchant_id}
    batches: dict[str, set[str]] = {}
    for item in release.allocations:
        if item.layer == 'bank->settlement' and item.target and item.amount_vnd > 0:
            batches.setdefault(item.target.key, set()).add(item.source.key)
    total, dates, refs, seen = 0, set(), set(), set()
    for item in release.allocations:
        if not item.target or item.target.collection != 'sales_orders' or item.target.key not in order_ids:
            continue
        source = str(item.source)
        if source in seen:
            return 0, set(), ()
        if item.layer == 'bank->order' and not partner:
            bank = item.source.key
        elif item.layer == 'settlement->order' and (line := lines.get(item.source.key)):
            batch = line.get('settlement_id')
            if not partner or providers.get(batch) != partner or len(batches.get(batch, ())) != 1:
                continue
            if line.get('line_type') == 'adjustment' and item.amount_vnd > 0:
                continue
            bank, = batches[batch]
        else:
            continue
        day = banks.get(bank)
        if day is not None and since < day <= through:
            seen.add(source)
            total += item.amount_vnd
            dates.add(day)
            refs.update((source, f'bank_statement:{bank}'))
    return total, dates, tuple(sorted(refs))
