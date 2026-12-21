"""C12 batch queries for one C07 focus. No text from a question becomes evidence."""
from collections import Counter
from dataclasses import replace

from backend.financial_intelligence.actuals import order_actuals
from backend.financial_intelligence.analytics import _ordinary_payout
from backend.financial_intelligence.forecast import clock_time, expected_components, payout_dates, primary_capture
from backend.financial_intelligence.matching import build_index
from backend.financial_intelligence.model import Dim
from backend.financial_intelligence.rail_evidence import rail_causes
from backend.policy_catalog.partners import PARTNER_SOURCE
from backend.policy_catalog.vpbank import future_qr_reference, service_reference


TOPICS = ('processing_fee', 'remittance_terms', 'service_coverage', 'switch_cost',
          'agreement_conditions', 'bank_capability')
_RATES = ('percent_bps', 'fixed_fee_vnd', 'payment_fee_bps', 'commission_bps', 'withholding_bps')
_REPLAY = 'same_orders_contract_replay'


def _unknown(*missing):
    return dict(status='unknown', missing=list(missing))


def _one(rows, **filters):
    matches = [r for r in rows if isinstance(r, dict) and all(r.get(k) == v for k, v in filters.items())]
    return matches[0] if len(matches) == 1 else None


def _orders(ctx, release, channel, method, partner, ix):
    """Use exactly C02's original payout cohort, excluding inferred card rails and split payments."""
    for state in release.orders:
        if state.merchant_id != ctx.merchant_id or state.channel_code != channel:
            continue
        pay, captures = primary_capture(ix, state.order_id)
        if (len(captures) != 1 or pay.get('provider_code') != partner or pay.get('method_code') != method
                or state.expected.assumptions):
            continue
        order = ix.orders[state.order_id]
        stamp, clock = clock_time(order, pay)
        if (not order.get('order_time') or order.get('order_time').date() > ctx.as_of_date
                or not stamp or stamp.date() > ctx.as_of_date or (pay.get('amount_vnd') or 0) <= 0
                or not _ordinary_payout(order, state, order_actuals(ix, state.order_id, True))):
            continue
        yield order, pay, stamp, clock, state.expected


def _replay(ctx, orders, method, incumbent, partner, ordinary, switches, comparisons):
    """Reprice the incumbent orders on their own transaction dates, never the rival's observed mix."""
    switch = None
    if partner != incumbent:
        switch = _one(switches, method=method, from_partner=incumbent, to_partner=partner, pricing_basis=_REPLAY)
        if not switch or method in ('ESCROW', 'CASH'):
            return None
    if (not orders or len(orders) != ordinary.get('count')
            or sum(p.get('amount_vnd') for _, p, *_ in orders) != ordinary.get('base_vnd')):
        return None
    records = {}
    for row in ctx.snapshot.reference_inputs.get('merchant_provider_contracts', ()):
        if row.merchant_id == ctx.merchant_id:
            key = row.get('contract_id')
            records[key] = row if key not in records else None
    terms, clocks = Counter(), set()
    fee = saving = earlier = later = 0
    for order, pay, stamp, clock, expected in orders:
        resolution = ctx.policy.resolve(ctx.merchant_id, partner, method, stamp.date())
        candidates = [c for c in resolution.candidates if method != 'CARD' or c.rail_code == expected.rail_code]
        if resolution.status != 'resolved' or len(candidates) != 1 or not expected.expected_payout_date:
            return None
        term = candidates[0]
        source = records.get(term.contract_id)
        if (not source or any(source.get(k) != v for k, v in vars(term).items())
                or any(type(source.get(k)) is not int or source.get(k) < 0
                       for k in (*_RATES, 'sla_business_days', 'cutoff_hour'))
                or (not switch and expected.contract_id != term.contract_id)):
            return None
        terms[term] += 1
        clocks.add(clock)
        components = expected_components(order, term, pay.get('amount_vnd'))
        fee -= components['payment_fee']
        saving += sum(components.values()) - expected.contractual_net_vnd
        target = replace(pay, fields={**pay.fields, 'provider_code': partner})
        due = payout_dates(ctx.policy, target, term, stamp)[0]
        earlier += due < expected.expected_payout_date
        later += due > expected.expected_payout_date
    schedule = dict(earlier_orders=earlier, later_orders=later, same_day_orders=len(orders) - earlier - later)
    if switch:
        checked = dict(count=len(orders), base_vnd=ordinary['base_vnd'], from_fee_vnd=ordinary['fee_vnd'],
                       to_fee_vnd=fee, saving_vnd=saving, **schedule)
        if any(type(switch.get(k)) is not int or switch[k] != v for k, v in checked.items()):
            return None
        # C07 may include other decision scopes in the same batch. Only check references
        # for this exact pair. A stale reference must never validate a different price.
        for item in comparisons.values():
            if (item.get('method'), item.get('from_partner'), item.get('to_partner')) != (method, incumbent, partner):
                continue
            if item.get('pricing_basis') != _REPLAY or any(
                    type(item.get(k)) is not int or item[k] != checked[k] for k in ('count', 'from_fee_vnd', 'to_fee_vnd')):
                return None
    elif fee != ordinary.get('fee_vnd') or saving or earlier or later:
        return None
    return dict(terms=terms, clocks=sorted(clocks), fee=fee, schedule=schedule if switch else {})


def _wallet_fee_scope(ctx, release, ix, facts, reported):
    """Check the claimed omission against released impacts, independently of the question planner."""
    signal = facts.get('signal') or {}
    if signal.get('code') != 'FEE_NOT_ACCRUED' or signal.get('dimension') != Dim.ACCOUNTING:
        return False
    key = facts['channel'], facts['focus']['partner'], facts['focus']['method']
    orders, causes = rail_causes(ix, release, ctx.as_of_date).get(key, ((), ()))
    if (signal.get('total') != len(orders) or len(orders) != reported.get('order_count')
            or key[1] in ('unknown', 'VPBANK')):
        return False
    for cause in causes:
        if (cause.code != signal['code'] or cause.dimension != Dim.ACCOUNTING or cause.ambiguous
                or len(cause.events) < 2 or not 2 <= len(cause.orders) < len(orders)):
            continue
        measured = cause.summary()
        return (measured in reported.get('causes', ()) and all(
            type(signal.get(k)) is int and signal[k] == measured[k] for k in ('events', 'affected', 'amount_vnd')))
    return False


def _bank(ctx, release, ix, facts, reported, channel, method):
    service = _one(facts.get('vpbank_services') or (), method=method, channel=channel, basis='reference_only')
    if (channel, method) == ('POS', 'EWALLET'):
        reference = future_qr_reference(channel, method)
        if (not reference or service != dict(reference, basis='reference_only')
                or not _wallet_fee_scope(ctx, release, ix, facts, reported)):
            return _unknown('verified_wallet_fee_omission_and_future_qr_scope')
        return dict(status='partial', missing=reference['unknowns'],
                    **{k: v for k, v in service.items() if k not in ('method', 'unknowns')})
    reference = service_reference(channel, method)
    if not reference or not service or any(service.get(k) != reference[k]
                                           for k in ('source', 'as_of', 'product', 'capability_vi')):
        return _unknown('documented_product_for_method')
    return dict(status='partial', basis='reference_only', product=reference['product'],
                capability_vi=reference['capability_vi'], source=reference['source'],
                as_of=reference['as_of'], missing=reference['unknowns'])


def _coverage(summary, segments, partner, method):
    """This partner's own history is separate from the incumbent orders used for pricing."""
    actual = _one(segments, method=method, partner=partner)
    reported = _one(summary['partners'], method=method, partner=partner)
    if not actual or not reported:
        return _unknown('partner_history', 'service_equivalence')
    metrics = actual['metrics']
    sla = metrics['sla_on_time_rate']
    timing = reported.get('timing') or {}
    if (reported.get('order_count') != metrics['order_count']['value']
            or timing.get('due_orders') != sla['denominator'] or timing.get('full_on_time_orders') != sla['numerator']):
        return _unknown('consistent_partner_history')
    missing = ['service_equivalence', 'future_performance']
    if method == 'COD':
        missing.extend(['delivery_routes', 'delivery_fee_vnd'])
    return dict(status='partial', source='channel_baseline', basis='own_observed_orders',
                order_count=metrics['order_count']['value'], due_orders=sla['denominator'],
                full_on_time_orders=sla['numerator'], missing=missing)


def _contract(ctx, topic, method, ordinary, replay, policy):
    result = dict(status='verified', source=PARTNER_SOURCE, count=ordinary['count'], terms=[], missing=[])
    for term, count in sorted(replay['terms'].items(), key=lambda item: (item[0].effective_from, item[0].rail_code)):
        row = dict(effective_from=term.effective_from.isoformat(),
                   effective_to=term.effective_to.isoformat() if term.effective_to else None, count=count)
        if method == 'CARD':
            row['rail'] = term.rail_code
        if topic == 'processing_fee':
            row.update({k: getattr(term, k) for k in _RATES})
        elif topic == 'remittance_terms':
            row.update(cutoff_hour=term.cutoff_hour, sla_business_days=(
                ctx.policy.cod_sla_business_days if method == 'COD' else term.sla_business_days))
        result['terms'].append(row)
    if topic == 'processing_fee':
        result.update(pricing_basis=_REPLAY, base_vnd=ordinary['base_vnd'], processing_fee_vnd=replay['fee'],
                      scope='cod_collection_fee' if method == 'COD' else 'payment_processing_fee')
        if method == 'COD':
            result.update(delivery_fee_vnd=None, excluded=['delivery_fee_vnd'])
    elif topic == 'remittance_terms':
        term = next(iter(replay['terms']))
        grace = ctx.policy.grace(term.provider_code, method)
        result.update(clock=replay['clocks'], grace_business_days=grace,
                      schedule_source='docs/reconciliation-rules.md', grace_source='reference/sla_policies.csv',
                      **replay['schedule'])
        if grace is None:
            result.update(status='partial', missing=['grace_business_days'])
    else:
        # A valid payment contract does not establish cancellation, liability or dispute clauses.
        result.update(status='partial', missing=['service_equivalence', 'exit_conditions'])
        if isinstance(policy, dict) and policy:
            result['case_policy'] = {k: policy[k] for k in ('checked', 'unavailable', 'no_verified_terms')
                                     if type(policy.get(k)) is int and policy[k] >= 0}
            paths = [dict(agreement_status=p['agreement_status'], count=p['count'],
                          deadline_state=p.get('deadline_state'), penalty_basis=p.get('penalty_basis'))
                     for p in policy.get('paths', ()) if isinstance(p, dict)
                     and type(p.get('count')) is int and p['count'] > 0
                     and p.get('agreement_status') in ('resolved', 'insufficient', 'conflict')
                     and p.get('deadline_state') in (None, 'open', 'past', 'unknown', 'not_applicable')
                     and p.get('penalty_basis') in (None, 'delivery', 'handover')]
            if paths:
                result['case_policy']['paths'] = paths
    return result


def answer(ctx, release, facts, questions) -> list[dict]:
    """Answer a batch against one released merchant snapshot. Never echo free-form model input."""
    if release.merchant_id != ctx.merchant_id or ctx.policy.merchant_id != ctx.merchant_id:
        raise PermissionError('policy outside merchant scope')
    versions = release.input_versions
    if (not release.may_activate or release.integrity.get('status') != 'passed'
            or versions.get('snapshot_digest') != ctx.snapshot.snapshot_digest
            or versions.get('policy_id') != ctx.policy.policy_id or versions.get('engine_version') != ctx.engine_version
            or release.as_of != ctx.as_of.isoformat()):
        raise ValueError('policy and channel release do not match')
    baseline = release.metrics['channel_baseline']
    channel, focus = facts.get('channel'), facts.get('focus') or {}
    method, incumbent = focus.get('method'), focus.get('partner')
    segments = [r for r in baseline['segments'] if r['channel'] == channel]
    summary = facts.get('channel_summary') or {}
    switches = summary.get('switches') or ()
    current = _one(segments, partner=incumbent, method=method)
    reported = _one(summary.get('partners') or (), partner=incumbent, method=method)
    valid = (current and reported and reported.get('order_count') == current['metrics']['order_count']['value']
             and facts.get('window') == baseline['window'])
    ordinary = current['ordinary_payouts'] if valid else {}
    ix = build_index(ctx.snapshot, frozenset(c.provider_code for c in ctx.policy.contracts),
                     ctx.engine_config) if valid else None
    orders = list(_orders(ctx, release, channel, method, incumbent, ix)) if valid else []
    known = {r['partner'] for r in segments}
    known.update(c.provider_code for c in ctx.policy.contracts if c.merchant_id == ctx.merchant_id)
    known.add('VPBANK')
    prices = {}

    def query(topic, partner):
        if not valid or not partner or not topic:
            return _unknown('matched_channel_scope')
        if topic == 'bank_capability':
            return (_bank(ctx, release, ix, facts, reported, channel, method)
                    if partner == 'VPBANK' else _unknown('bank_scope'))
        if topic == 'switch_cost':
            return _unknown('switching_cost_vnd', 'integration_cost_vnd')
        if topic == 'service_coverage':
            return _coverage(summary, segments, partner, method)
        for target in (incumbent, partner):
            if target not in prices:
                prices[target] = _replay(ctx, orders, method, incumbent, target, ordinary, switches,
                                         facts.get('fee_comparisons') or {})
            if not prices[target]:
                return _unknown('matched_effective_contract')
        policy = (facts.get('case_evidence') or {}).get('policy') if partner == incumbent else None
        return _contract(ctx, topic, method, ordinary, prices[partner], policy)

    results = []
    for q in questions:
        topic = q.get('topic') if q.get('topic') in TOPICS else None
        partner = q.get('partner') if isinstance(q.get('partner'), str) and q['partner'] in known else None
        results.append(dict(topic=topic, partner=partner, method=method if current else None, **query(topic, partner)))
    return results
