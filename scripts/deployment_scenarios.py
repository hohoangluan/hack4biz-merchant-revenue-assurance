"""Where should Finora run, and which plan holds up best? CapEx, OpEx, NPV and ROI over many scenarios.

python -B scripts/deployment_scenarios.py            # print the tables
python -B scripts/deployment_scenarios.py --write    # also save docs/quality/deployment-scenarios.json

Drivers come from docs/submission/financial-model.xlsx and the cash-flow function from the test that checks that
workbook, so the first option repeats the published figures. Prices are public list prices read on 22/12/2026.
Everything marked ASSUMED is a team estimate that a real quote must replace.
"""
import argparse
from itertools import product
import json
from pathlib import Path
from runpy import run_path
import sys

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / 'docs/quality/deployment-scenarios.json'
model = run_path(str(ROOT / 'tests/backend/acceptance/test_financial_model.py'))
WORLDS = dict(low='C', base='D', high='E')
USD = 26_250          # Vietcombank selling rate, 12/12/2026
HOURS = 730
EXTRA = 1.10 * 1.10   # ASSUMED: 10% VAT not recovered, then 10% for storage and traffic

# One machine or database, VND a month without tax. small: 2 CPU, 4 GB. large: 4 CPU, 16 GB. pair: with a standby.
def abroad(**hourly):
    return {name: usd * HOURS * USD for name, usd in hourly.items()}


CLOUDS = {
    'greennode': dict(country='vn', small=567_600, large=1_905_600, db_small=1_096_000, db_large=3_464_000,
                      pair_small=2 * 1_096_000, pair_large=2 * 3_464_000, log_small=716_940, log_large=2_244_280),
    'aws': dict(country='sg', **abroad(small=.0424, large=.204, db_small=.102, db_large=.468, pair_small=.203,
                                       pair_large=.937, log_small=.0424, log_large=.204)),
    'azure': dict(country='sg', **abroad(small=.0528, large=.216, db_small=.104, db_large=.488, pair_small=2 * .244,
                                         pair_large=2 * .488, log_small=.0528, log_large=.216)),
    'oracle': dict(country='sg', **abroad(small=.038, large=.092, db_small=.106, db_large=.228, pair_small=.212,
                                          pair_large=.456, log_small=.038, log_large=.092)),
}
FIREWALL = dict(lean=5_640_000, full=11_400_000)


def bill(cloud, size, shared):
    """Two app machines, a database pair, a copy at a second site and a test area.

    A stand-alone set also pays for its own log servers and firewall. In a shared one the bank already runs them.
    """
    c, unit = CLOUDS[cloud], 'small' if size == 'lean' else 'large'
    second_site = c['db_' + unit] + (c[unit] if size == 'full' else 0)
    total = 2 * c[unit] + c['pair_' + unit] + second_site + c['small'] + c['db_small']
    if not shared:
        total += (1 if size == 'lean' else 3) * c['log_' + unit] + FIREWALL[size]
    return total * EXTRA


# infra: VND a month. security: extra person-months of security and legal work, ASSUMED. hardware: bought in year 0.
OPTIONS = {
    'bank_platform': dict(infra=6_000_000, security=0, hardware=0),                       # the published model
    'own_servers': dict(infra=12_000_000 + 22_500_000, security=2,                        # ASSUMED: rack space, half an engineer
                        hardware=4 * 107_700_000 * 1.5 + 200_000_000),                    # list price, ASSUMED memory, disks, firewall
}
for cloud, size, shared in product(CLOUDS, ('lean', 'full'), (True, False)):
    OPTIONS[f"{cloud}_{size}_{'shared' if shared else 'alone'}"] = dict(
        infra=bill(cloud, size, shared), hardware=0,
        security=(1 if shared else 2) + (2 if CLOUDS[cloud]['country'] != 'vn' else 0))


def run(drivers, option, *, price=None, partners=1, case_cost=1_000, elasticity=None):
    a = dict(drivers)
    deploy = OPTIONS[option]
    a[47] = deploy['infra']
    a[41] += deploy['security']
    a[14] *= partners
    a[36] = case_cost * a[50]
    if price:
        a[22] = price
    if elasticity:
        a[25] = elasticity
    npv, _, _, cash, annual, expense, gains = model['simulate'](a)
    cash = [cash[0] - deploy['hardware'], *cash[1:]]
    expense += deploy['hardware']
    trial = a[39] * a[43]
    total, payback = 0, None
    for year, flow in enumerate(cash):
        if year and total < 0 <= total + flow:
            payback = round(12 * (year - 1 - total / flow), 1)
        total += flow
    active, paying = annual[-1][:2]
    gross = a[9] * a[17] * a[18] * a[19] / a[8]
    return dict(npv=npv - deploy['hardware'], roi=gains / expense - 1, payback=payback,
                capex=-cash[0] - trial, opex=expense - (-cash[0] - trial), gains=gains,
                cost_to_income=annual[-1][5] / annual[-1][4], active=active, paying=paying,
                shop_gain=active * gross * a[20] + paying * (gross * (a[21] - a[20]) - 12 * a[22]))


def search(worlds):
    """Every plan against nine futures. A plan is judged by its base case and by its worst demand response."""
    plans = []
    for option, price, partners, case_cost in product(OPTIONS, (49_000, 69_000, 99_000, 149_000), (0, .5, 1, 1.5),
                                                      (500, 1_000, 2_000)):
        futures = {(w, e): run(worlds[w], option, price=price, partners=partners, case_cost=case_cost, elasticity=e)
                   for w in WORLDS for e in (.6, 1.2, 1.8)}
        base = [futures['base', e]['npv'] for e in (.6, 1.2, 1.8)]
        middle = futures['base', 1.2]
        plans.append(dict(option=option, price=price, partners=partners, case_cost=case_cost, base_npv=middle['npv'],
                          base_worst_npv=min(base), low_npv=futures['low', 1.2]['npv'], high_npv=futures['high', 1.2]['npv'],
                          paying=middle['paying'], active=middle['active'], shop_gain=middle['shop_gain'],
                          positive_futures=sum(f['npv'] > 0 for f in futures.values())))
    return plans


def free_for_bank_users(a, case_cost):
    """Offer the AI plan free to shops that receive their money at VPBank. How many more must move to pay for it?"""
    fraction, moved = a[24], a[26]
    fee_kept = 12 * a[22] * (1 - a[37])
    agent = 12 * a[50] * case_cost
    before = fraction * (fee_kept - agent) + moved * a[27] * a[28]

    def after(share):
        return share * (a[27] * a[28] - agent) + (1 - share) * fraction * (fee_kept - agent)
    low, high = 0.0, 1.0
    while high - low > 1e-9:
        middle = (low + high) / 2
        low, high = (middle, high) if after(middle) < before else (low, middle)
    gross = a[9] * a[17] * a[18] * a[19] / a[8]
    return dict(moved_now=moved, moved_needed=high, extra_points=100 * (high - moved),
                shop_gain_per_year=gross * a[21], ai_cost_per_shop_year=agent)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    data = load_workbook(ROOT / 'docs/submission/financial-model.xlsx', data_only=True)
    worlds = {name: model['drivers'](data, column) for name, column in WORLDS.items()}
    for name, column in WORLDS.items():   # The first option must repeat the published result.
        assert abs(run(worlds[name], 'bank_platform')['npv'] - data['Scenarios'][column + '16'].value) < 1, name
    table = {option: {name: run(worlds[name], option) for name in WORLDS} for option in OPTIONS}
    million = lambda value: round(value / 1e6, 1)
    print('| Option | Infra/month | CapEx | OpEx | NPV low | NPV base | ROI base | Payback | Cost/income | NPV high |')
    for option, rows in sorted(table.items(), key=lambda item: -item[1]['base']['npv']):
        r = rows['base']
        print(f"| {option} | {million(OPTIONS[option]['infra'])} | {million(r['capex'])} | {million(r['opex'])} | "
              f"{million(rows['low']['npv'])} | {million(r['npv'])} | {r['roi']:.1%} | {r['payback']} | "
              f"{r['cost_to_income']:.0%} | {million(rows['high']['npv'])} |")
    plans = search(worlds)
    best = lambda key, rows=plans: max(rows, key=key)
    safe = [p for p in plans if p['base_worst_npv'] > 0]
    chosen = dict(profit=best(lambda p: p['base_npv']), customers=best(lambda p: (p['paying'], p['base_npv']), safe),
                  robust=best(lambda p: p['base_worst_npv']),
                  outside_bank=best(lambda p: p['base_npv'], [p for p in plans if p['option'] != 'bank_platform']))
    print(f'\n{len(plans)} plans x 9 futures = {9 * len(plans)} runs, {len(safe)} plans stay positive in every base future')
    by_option = {option: count for option in OPTIONS if (count := sum(p['option'] == option for p in safe))}
    print(by_option)
    for name, p in chosen.items():
        print(name, {k: (million(v) if 'npv' in k or k == 'shop_gain' else round(v, 2) if isinstance(v, float) else v)
                     for k, v in p.items()})
    limits = {}
    for name in ('base', 'high'):
        low, high = 0, 500_000_000
        while high - low > 1000:
            middle = (low + high) // 2
            OPTIONS['probe'] = dict(infra=middle, security=0, hardware=0)
            low, high = (middle, high) if run(worlds[name], 'probe')['npv'] > 0 else (low, middle)
        limits[name] = low
    OPTIONS.pop('probe')
    print('\nHighest infrastructure bill with NPV above zero, VND a month', limits)
    offer = {str(cost): free_for_bank_users(worlds['base'], cost) for cost in (500, 1_000, 2_000)}
    print('Free AI for shops paid at VPBank', json.dumps(offer, indent=1))
    if args.write:
        RESULTS.write_text(json.dumps(dict(
            clouds=CLOUDS, options=OPTIONS, table=table, plans=len(plans),
            runs=9 * len(plans), safe_plans=len(safe), safe_by_option=by_option, chosen=chosen, infrastructure_limit=limits,
            offer=offer), indent=1) + '\n', encoding='utf-8', newline='\n')


if __name__ == '__main__':
    main()
