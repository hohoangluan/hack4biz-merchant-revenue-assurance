"""Positive, uniquely bound receipt allocations over a date window."""
from datetime import date

from .context import EvaluationContext
from .model import FinancialStateRelease


def batch_credits(release: FinancialStateRelease, sid: str) -> dict[str, int]:
    """Return only unique positive bank allocations. Never remove a reversal from a total."""
    credits = {}
    for item in release.allocations:
        if item.layer == 'bank->settlement' and item.target and item.target.key == sid:
            if type(item.amount_vnd) is not int or item.amount_vnd <= 0 or item.source.key in credits:
                return {}
            credits[item.source.key] = item.amount_vnd
    return credits


def verified_batch(ctx, release, origin):
    """Confirm a bank shortfall only against the intact batch and additional matched credits."""
    sid = origin['settlement_id']

    def records(table):
        return (r for r in ctx.snapshot.records(table) if r.merchant_id == release.merchant_id)

    header = next((h for h in records('settlements') if h.key == sid), None)
    lines = {r.key: r.get('amount_vnd') for r in records('settlement_lines') if r.get('settlement_id') == sid}
    if (not header or header.get('provider_code') != origin['responsible_party']
            or header.get('net_vnd') != origin['header_vnd'] or lines != origin['line_amounts']
            or not all(type(value) is int for value in lines.values()) or sum(lines.values()) != origin['header_vnd']):
        return None
    credits = batch_credits(release, sid)
    prior = origin['credits']
    if (not prior.items() < credits.items() or sum(credits.values()) != origin['header_vnd']
            or sum(credits.values()) - sum(prior.values()) != origin['recoverable_vnd']):
        return None
    matched = [r for r in records('bank_statement') if r.key in credits]
    if (len(matched) != len(credits) or {r.key for r in matched} != credits.keys() or any(
            type(r.get('booking_date')) is not date or r.get('booking_date') > ctx.as_of_date
            or type(r.get('amount_vnd')) is not int or r.get('amount_vnd') != credits[r.key] for r in matched)):
        return None
    return (max(r.get('booking_date') for r in matched),
            (f'settlements:{sid}', *(f'settlement_lines:{key}' for key in sorted(lines)),
             *(f'bank_statement:{key}' for key in sorted(credits))))


def incremental_receipts(ctx: EvaluationContext, release: FinancialStateRelease, order_ids: set[str],
                         since: date, through: date, partner: str | None, *,
                         historical: bool = False) -> tuple[int, set[date], tuple[str, ...]]:
    """Only historical observations may use a single allocation without underlying amounts."""
    banks = {}
    for row in ctx.snapshot.records('bank_statement'):
        if row.merchant_id == release.merchant_id:
            banks[row.key] = row if row.key not in banks else None
    lines = {row.key: row for row in ctx.snapshot.records('settlement_lines')
             if row.merchant_id == release.merchant_id}
    headers = {row.key: row for row in ctx.snapshot.records('settlements')
               if row.merchant_id == release.merchant_id}
    batches = {}
    total, dates, refs, seen = 0, set(), set(), set()
    for item in release.allocations:
        if not item.target or item.target.collection != 'sales_orders' or item.target.key not in order_ids:
            continue
        source = str(item.source)
        if source in seen or type(item.amount_vnd) is not int:
            return 0, set(), ()
        if item.layer == 'bank->order' and not partner:
            keys = {item.source.key}
            credits = {item.source.key: item.amount_vnd}
        elif item.layer == 'settlement->order' and (line := lines.get(item.source.key)):
            batch = line.get('settlement_id')
            if not partner or batch not in headers or headers[batch].get('provider_code') != partner:
                continue
            if not historical and line.get('amount_vnd') != item.amount_vnd:
                return 0, set(), ()
            if batch not in batches:
                credits = batch_credits(release, batch)
                expected = headers[batch].get('net_vnd')
                detail = [r.get('amount_vnd') for r in lines.values() if r.get('settlement_id') == batch]
                # Multiple credits can establish receipt only when all belong to
                # the same matched payout and together cover its full detail.
                if type(expected) is int and detail and all(type(amount) is int for amount in detail):
                    matched = sum(detail) == expected == sum(credits.values())
                else:
                    # Historical releases may only retain the single-bank allocation.
                    matched = historical and len(credits) == 1
                batches[batch] = credits if matched else {}
            credits = batches[batch]
            keys = credits.keys()
            if line.get('line_type') == 'adjustment' and item.amount_vnd > 0:
                continue
        else:
            continue
        if keys and all((row := banks.get(key)) and type(row.get('booking_date')) is date
                        and since < row.get('booking_date') <= through
                        and ((historical and len(keys) == 1 and row.get('amount_vnd') is None)
                             or (type(row.get('amount_vnd')) is int and row.get('amount_vnd') == credits[key]))
                        for key in keys):
            seen.add(source)
            total += item.amount_vnd
            dates.update(banks[key].get('booking_date') for key in keys)
            refs.add(source)
            refs.update(f'bank_statement:{key}' for key in keys)
    return total, dates, tuple(sorted(refs))
