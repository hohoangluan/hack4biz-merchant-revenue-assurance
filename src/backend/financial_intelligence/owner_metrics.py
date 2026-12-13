"""Aggregate observed C02 amounts for the owner views."""
from collections import defaultdict
from datetime import date, timedelta

MONEY = ('sales_vnd', 'due_vnd', 'received_vnd', 'within_vnd', 'overdue_vnd', 'refund_vnd', 'non_sales_vnd')


def fee_bps(row):
    return round(row['fee_vnd'] * 10000 / row['fee_base_vnd']) if row['fee_base_vnd'] and row['fee_vnd'] is not None else None


def channel_summary(release):
    baseline = release.metrics['channel_baseline']
    groups = defaultdict(dict)
    for row in baseline['segments']:
        metrics, group = row['metrics'], groups[row['channel']]
        fee = metrics['effective_fee_bps']
        for key, value in dict(sales_vnd=metrics['sales_revenue_vnd']['value'],
                               received_vnd=metrics['receipts_vnd']['value'], fee_vnd=fee['numerator'],
                               fee_base_vnd=fee['denominator'], fee_samples=fee['sample_size']).items():
            previous = group.get(key, 0)
            group[key] = previous + value if previous is not None and value is not None else None
    return dict(merchant_id=release.merchant_id, start=baseline['window']['start'], end=baseline['window']['end'],
                channels=[dict(channel=key, fee_bps=fee_bps(row), **row) for key, row in sorted(groups.items())])


def dashboard_amounts(bindings, start, cut):
    first_week = start - timedelta(days=start.weekday())
    weeks = [(first_week + timedelta(days=offset)).isoformat() for offset in range(0, (cut-first_week).days+1, 7)]
    total, sales_channels = defaultdict(int), defaultdict(int)
    weekly = {week: defaultdict(int) for week in weeks}
    stores = []
    for entry, _, release in bindings:
        sums, store_week = defaultdict(int), defaultdict(int)
        for row in release.metrics['channel_baseline']['daily']:
            day = date.fromisoformat(row['day'])
            if not start <= day <= cut:
                continue
            week = (day - timedelta(days=day.weekday())).isoformat()
            for key, amount in row.items():
                if key not in {'day', 'channel'}:
                    sums[key] += amount
                    total[key] += amount
            for key in ('sales_vnd', 'received_vnd'):
                weekly[week][key] += row.get(key, 0)
            store_week[week] += row.get('sales_vnd', 0)
            if row.get('sales_vnd'):
                sales_channels[row['channel']] += row['sales_vnd']
        stores.append(dict(entry, **{key: sums[key] for key in MONEY}, fee_bps=fee_bps(sums),
                           weekly_sales_vnd=[store_week[week] for week in weeks]))
    return dict(stores=stores, totals={**{key: total[key] for key in MONEY}, 'fee_bps': fee_bps(total)},
                channels=[dict(channel=key, sales_vnd=amount) for key, amount in sorted(sales_channels.items())],
                weekly=[dict(week=week, sales_vnd=weekly[week]['sales_vnd'],
                             received_vnd=weekly[week]['received_vnd']) for week in weeks])


def recovery_amounts(events, start, cut):
    recovered = dict(self_arrived_vnd=0, after_intervention_vnd=0, simulated_vnd=0)
    for event in events:
        data = event['attributes']
        effective = data.get('effective_at') or data['as_of']
        if not start.isoformat() <= effective[:10] <= cut.isoformat():
            continue
        if data['simulated']:
            recovered['simulated_vnd'] += data['amount_vnd']
        elif data['attribution'] == 'self_arrived':
            recovered['self_arrived_vnd'] += data['amount_vnd']
        elif data['attribution'] in {'attributed_recovery', 'after_intervention'}:
            recovered['after_intervention_vnd'] += data['amount_vnd']
    return recovered
