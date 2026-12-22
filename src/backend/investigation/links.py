"""Check allocations an investigator proposes from wording. A proposal changes no balance: the accountant decides."""
from __future__ import annotations

from collections import defaultdict
import re

from backend.agents.people import LABEL, fold

from .case_file import TEXT_FIELD

MAX_LINKS = 8
# Words too common in memos and product names to tell one order from another.
_COMMON = frozenset("don hang tien cho cua mua ban tra bo cai chiec doi size mau va voi".split())


def _component(pairs: list[tuple[str, str]]) -> list[list[tuple[str, str]]]:
    groups: list[tuple[set, list]] = []
    for pair in pairs:
        joined = [group for group in groups if group[0] & set(pair)]
        nodes, rows = set(pair), [pair]
        for group in joined:
            nodes |= group[0]
            rows = group[1] + rows
            groups.remove(group)
        groups.append((nodes, rows))
    return [rows for _, rows in groups]


def _payment_of(scope, target: str) -> str | None:
    """An order stands for its only open transfer."""
    if target.startswith('payments:'):
        return target if target in scope.records else None
    order = target.split(':', 1)[1]
    rows = [ref for ref, row in scope.records.items() if row.collection == 'payments'
            and row.get('order_id') == order and scope.is_open_transfer(row.key)]
    return rows[0] if len(rows) == 1 else None


def _clues(scope, orders: set[str], support: list[dict]) -> list[str]:
    """Which kind of sign tied the money to the order. Kinds only: no code, name or wording is kept."""
    rows = [scope.records[ref] for ref in sorted(orders) if ref in scope.records]
    codes = [re.sub(r'\D', '', row.get('channel_order_ref') or '') for row in rows]
    goods = {word for row in rows for item in scope.items_of(row.key) or () for word in re.findall(r'[a-z]{3,}', fold(str(item)))}
    buyers = {scope.people.label(name) for row in rows if (name := row.get('customer_name'))}
    found = set()
    for item in support:
        kind, quote = item['ref'].split(':', 1)[0], item['quote']
        if kind in ('sales_orders', 'ops_tickets'):
            found.add('order_note' if kind == 'sales_orders' else 'ticket')
            continue
        if any(code.endswith(number) or code.startswith(number) for number in re.findall(r'\d{2,}', quote) for code in codes if code):
            found.add('order_code')
        if (set(re.findall(r'[a-z]{3,}', fold(quote))) - _COMMON) & goods:
            found.add('goods')
        if any(re.search(rf'\b{re.escape(label)}\b', quote) for label in buyers if label.startswith(LABEL)):
            found.add('buyer_name')
    return sorted(found)


def checked_links(proposed: list[dict], scope, quotes: dict[str, list[str]]) -> tuple[list[dict], list[dict]]:
    """Accept a group only if the money is free, sums agree to the dong, and a quoted source mentions it.

    ``quotes`` maps a record to the fragments of its wording that the investigator cited and code verified.
    """
    accepted, rejected, pairs = [], [], []
    for item in proposed[:MAX_LINKS]:
        source, target = item['source'], item['target']
        payment = _payment_of(scope, target)
        reason = None
        if source not in scope.records or not source.startswith('bank_statement:') or payment is None:
            reason = 'link_outside_case'
        elif not scope.is_free_credit(source.split(':', 1)[1]):
            reason = 'credit_not_free'
        elif not scope.is_open_transfer(payment.split(':', 1)[1]):
            reason = 'payment_not_open'
        if reason:
            rejected.append(dict(source=source, target=target, reason=reason))
        elif (source, payment) not in pairs:
            pairs.append((source, payment))
    own = {order.order_id for order in scope.orders}
    for group in _component(pairs):
        sources = sorted({source for source, _ in group})
        payments = sorted({payment for _, payment in group})
        orders = {f"sales_orders:{scope.records[ref].get('order_id')}" for ref in payments}
        paid = sum(scope.records[ref].get('amount_vnd') for ref in sources)
        due = sum(scope.records[ref].get('amount_vnd') for ref in payments)
        support = [dict(ref=ref, quote=quote) for ref in sorted({*sources, *payments, *orders, *(
            ref for ref, row in scope.records.items() if row.collection == 'ops_tickets'
            and f"sales_orders:{row.get('order_id')}" in orders)}) for quote in quotes.get(ref, ())]
        reason = ('amounts_differ' if paid != due else 'no_quoted_source' if not support else
                  'case_not_covered' if not own & {ref.split(':', 1)[1] for ref in orders} else None)
        if reason:
            rejected.extend(dict(source=source, target=target, reason=reason) for source, target in group)
            continue
        accepted.append(dict(
            links=[dict(source=source, target=target, order=f"sales_orders:{scope.records[target].get('order_id')}")
                   for source, target in group],
            total_vnd=paid, support=support, clues=_clues(scope, orders, support), status='needs_accountant'))
    return accepted, rejected


def quoted(claims) -> dict[str, list[str]]:
    result: dict[str, list[str]] = defaultdict(list)
    for claim in claims:
        if claim.field == TEXT_FIELD and claim.relation == 'mentions':
            result[claim.ref].append(claim.value)
    return result
