"""Which business plan earns the most and brings the most shops? Profit, ROI and customers for each lever.

python -B scripts/growth_plans.py            # print the tables
python -B scripts/growth_plans.py --write    # also save docs/quality/growth-plans.json

The published plan comes from docs/submission/financial-model.xlsx and must repeat its NPV. Every lever added here
is an ASSUMED team estimate. Costs grow with size: coordination per partner, support and servers per active shop.
"""
import argparse
from itertools import product
import json
from pathlib import Path
import random
from runpy import run_path
import statistics
import sys

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / 'docs/quality/growth-plans.json'
published = run_path(str(ROOT / 'tests/backend/acceptance/test_financial_model.py'))
WORLDS = dict(low='C', base='D', high='E')
DRAWS = 5_000
BASE_ACTIVE = 4_400                      # active shops the published fixed costs were sized for
# ASSUMED, low / base / high.
LEVERS = dict(
    signed=(.2, 1, 1),                   # share of the partner target that really signs; the published low case is 20%
    uplift=(0, .10, .15),                # extra share of shops that move their takings to VPBank to get the AI free
    borrowers=(0, .03, .06),             # share of active shops that take a loan they would not have had
    loan=(50e6, 100e6, 150e6),           # average balance of such a loan
    loan_margin=(.005, .02, .03),        # a year, after funding, expected loss, handling and capital
)
NEW_BALANCE = .7                         # shops that move only for the offer bring 70% of the usual balance
ROUTED = 150                             # 500 VND a case, and rules already settle 7 cases in 10
MONTHS = dict(free=1, lending=4)         # extra person-months of work before launch
PLAN = dict(partners=50, case_cost=1_000, price=99_000, free=False, lending=False)


def simulate(a, levers, partners, case_cost, price, free, lending):
    """Cash flows for one plan in one future. `a` holds the published drivers, by row of the Inputs sheet."""
    internal = a[10] * a[11] * a[12] * a[13]
    outside = partners * levers['signed'] * a[15]
    shops = internal + outside
    paying = min(1, a[24] * (a[23] / price) ** a[25])
    moved, balance = a[26], a[26] * a[27]
    if free:
        moved = min(1, moved + levers['uplift'])
        balance += (moved - a[26]) * a[27] * NEW_BALANCE
        paying *= 1 - moved              # shops paid at VPBank stop paying for the plan
    with_ai = paying + (moved if free else 0)
    fee = paying * price * 12
    earned = balance * a[28] + a[29] * a[30] * a[31] + fee
    if lending:
        earned += levers['borrowers'] * levers['loan'] * levers['loan_margin']
    each = with_ai * a[50] * case_cost * 12 + 12 * a[35] + fee * a[37]
    build = (a[38] + a[39] + a[40] + MONTHS['free'] * free + MONTHS['lending'] * lending) * a[43]
    cash, spent, gained, before = [-(build + a[41] * a[44] + a[42] * a[45])], 0, 0, 0
    spent = -cash[0]
    for rate in (a[5], a[6], a[7]):
        active, new = shops * rate, max(0, rate - before * a[32])
        size = max(1, active / BASE_ACTIVE)
        fixed = 12 * ((a[43] * a[46] + a[47]) * size + a[48] + a[49] * max(1, partners / 50))
        out = fixed + new * (shops * a[33] + outside * a[34]) + active * each
        income = active * earned
        cash.append(income - out)
        spent, gained, before = spent + out, gained + income, rate
    total, payback = cash[0], None
    for year, flow in enumerate(cash[1:]):
        if payback is None and total < 0 <= total + flow:
            payback = round(12 * (year - total / flow), 1)
        total += flow
    return dict(npv=sum(x / (1 + a[4]) ** t for t, x in enumerate(cash)), roi=gained / spent - 1, payback=payback,
                active=shops * a[7], with_ai=shops * a[7] * with_ai, moved=shops * a[7] * moved,
                capex=-cash[0] - a[39] * a[43], opex=spent + cash[0] + a[39] * a[43])


def futures(worlds):
    """The same random futures for every plan, so that plans differ only by their own choices."""
    dice, rows = random.Random(20261222), []
    for _ in range(DRAWS):
        drivers = {k: v if worlds['low'][k] == v == worlds['high'][k]
                   else dice.triangular(worlds['low'][k], worlds['high'][k], v) for k, v in worlds['base'].items()}
        rows.append((drivers, {k: dice.triangular(low, high, mode) for k, (low, mode, high) in LEVERS.items()}))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    data = load_workbook(ROOT / 'docs/submission/financial-model.xlsx', data_only=True)
    worlds = {name: published['drivers'](data, column) for name, column in WORLDS.items()}
    at = {name: {k: v[i] for k, v in LEVERS.items()} for i, name in enumerate(WORLDS)}
    want = data['Scenarios']['D16'].value
    assert abs(simulate(worlds['base'], at['base'], **PLAN)['npv'] - want) < 1
    steps = [('Published plan', PLAN), ('AI only for open cases', PLAN | dict(case_cost=ROUTED))]
    steps.append(('AI free when paid at VPBank', steps[-1][1] | dict(free=True)))
    steps.append(('75 partners', steps[-1][1] | dict(partners=75)))
    steps.append(('100 partners', steps[-1][1] | dict(partners=100)))
    steps.append(('100 partners, consented loans', steps[-1][1] | dict(lending=True)))
    steps.append(('100 partners, loans, fee kept', steps[-1][1] | dict(free=False)))
    draws, table = futures(worlds), {}
    for name, plan in steps:
        cases = {w: simulate(worlds[w], at[w], **plan) for w in WORLDS}
        runs = [simulate(a, levers, **plan) for a, levers in draws]
        npvs = sorted(r['npv'] for r in runs)
        table[name] = dict(plan=plan, **cases, chance=sum(x > 0 for x in npvs) / DRAWS, median_npv=statistics.median(npvs),
                           median_roi=statistics.median(r['roi'] for r in runs), bad_npv=npvs[DRAWS // 10])
        b = cases['base']
        print(f"{name:32} capex {b['capex']/1e6:6.0f} opex {b['opex']/1e6:6.0f} npv {b['npv']/1e6:7.1f} roi {b['roi']:6.1%} "
              f"back {b['payback']} active {b['active']:5.0f} AI {b['with_ai']:5.0f} | low {cases['low']['npv']/1e6:7.0f} "
              f"high {cases['high']['npv']/1e6:6.0f} | chance {table[name]['chance']:.0%} median {table[name]['median_npv']/1e6:6.0f} "
              f"{table[name]['median_roi']:.0%} worst tenth {npvs[DRAWS // 10]/1e6:6.0f}")
    grid = [dict(plan=dict(partners=n, case_cost=ROUTED, price=price, free=free, lending=lending),
                 **simulate(worlds['base'], at['base'], n, ROUTED, price, free, lending))
            for n, price, free, lending in product((0, 25, 50, 75, 100), (49_000, 69_000, 99_000, 149_000),
                                                   (False, True), (False, True))]
    for key in ('npv', 'roi', 'with_ai'):
        best = max(grid, key=lambda row: row[key])
        print('best', key, best['plan'], round(best['npv'] / 1e6), f"{best['roi']:.1%}", round(best['with_ai']))
    uplift = {}
    for partners in (50, 75, 100):
        rows = {}
        for points in (0, 5, 10, 15):
            r = simulate(worlds['base'], at['base'] | dict(uplift=points / 100), partners, ROUTED, 99_000, True, False)
            rows[points] = dict(npv=r['npv'], roi=r['roi'], with_ai=r['with_ai'])
        plain = simulate(worlds['base'], at['base'], partners, ROUTED, 99_000, False, False)
        low, high = 0.0, .5
        while high - low > 1e-6:
            middle = (low + high) / 2
            r = simulate(worlds['base'], at['base'] | dict(uplift=middle), partners, ROUTED, 99_000, True, False)
            low, high = (middle, high) if r['npv'] < plain['npv'] else (low, middle)
        uplift[partners] = dict(rows=rows, without_offer=plain['npv'], points_needed=100 * high)
        print(partners, 'partners: offer pays from', round(100 * high, 1), 'points;',
              {k: (round(v['npv'] / 1e6), f"{v['roi']:.0%}", round(v['with_ai'])) for k, v in rows.items()})
    signed = {n: simulate(worlds['base'], at['base'] | dict(signed=n / 100), 100, ROUTED, 99_000, True, False)
              for n in (0, 25, 50, 75, 100)}
    print('signed of 100', {k: (round(v['npv'] / 1e6), f"{v['roi']:.0%}") for k, v in signed.items()})
    chosen = PLAN | dict(partners=100, case_cost=ROUTED, free=True)
    base, plan_at = worlds['base'], at['base']
    bad_news = {
        'only 50 of 100 firms sign': (base, plan_at | dict(signed=.5)),
        'free offer moves nobody': (base, plan_at | dict(uplift=0)),
        'balance a fifth lower': (base | {27: base[27] * .8}, plan_at),
        'costs a fifth higher': (base | {k: base[k] * 1.2 for k in (33, 34, 35, 37, 43, 44, 45, 47, 48, 49)}, plan_at),
        '75 firms, half the uplift, balance a tenth lower': (base | {27: base[27] * .9}, plan_at | dict(signed=.75, uplift=.05)),
    }
    stress = {name: simulate(a, levers, **chosen | (dict(case_cost=ROUTED * 1.2) if 'costs' in name else {}))
              for name, (a, levers) in bad_news.items()}
    for name, r in stress.items():
        print(f"{name:50} npv {r['npv'] / 1e6:7.1f} roi {r['roi']:.1%} back {r['payback']}")
    if args.write:
        RESULTS.write_text(json.dumps(dict(draws=DRAWS, routed_case_cost=ROUTED, levers=LEVERS, new_balance=NEW_BALANCE, extra_months=MONTHS,
                                           plans=table, offer=uplift, signed_of_100=signed, stress=stress), indent=1) + '\n',
                           encoding='utf-8', newline='\n')


if __name__ == '__main__':
    main()
