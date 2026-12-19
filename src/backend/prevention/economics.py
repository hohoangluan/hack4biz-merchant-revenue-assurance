"""Compare one period at a time. Unknown costs are never treated as zero."""
from collections import defaultdict

from backend.financial_intelligence.forecast import clock_time, expected_components, payout_dates, primary_capture


def price_switches(ctx, release, index, segments):
    """Replay the same ordinary transactions under other same-method merchant contracts."""
    groups = defaultdict(list)
    for state in release.orders:
        facts = state.expected
        pay, ok = primary_capture(index, state.order_id)
        order = index.orders[state.order_id]
        if (len(ok) != 1 or (facts.contractual_net_vnd or 0) <= 0 or facts.assumptions or state.customer_refund_gross_vnd
                or order.get('cancelled_at') or order.get('fulfillment_status') == 'cancelled'
                or any(r.get('status') == 'completed' for r in index.refunds_by_order.get(state.order_id, ()))):
            continue
        groups[state.channel_code, pay.get('method_code'), pay.get('provider_code')].append((order, pay, facts))
    for segment in segments:
        channel, method, partner = (segment[k] for k in ('channel', 'method', 'partner'))
        orders = groups[channel, method, partner]
        if (method in {'CASH', 'ESCROW', 'unknown'} or not orders
                or len(orders) != segment.get('ordinary_payouts', {}).get('count')):
            continue
        providers = {c.provider_code for c in ctx.policy.contracts if c.method_code == method
                     and c.merchant_id == ctx.merchant_id} - {partner, 'VPBANK'}
        for other in sorted(providers):
            saving, terms = 0, set()
            for order, pay, facts in orders:
                stamp = clock_time(order, pay)[0]
                resolved = ctx.policy.resolve(ctx.merchant_id, other, method, stamp.date())
                terms_for_day = [c for c in resolved.candidates if method != 'CARD' or c.rail_code == facts.rail_code]
                if resolved.status != 'resolved' or len(terms_for_day) != 1:
                    break
                term = terms_for_day[0]
                if payout_dates(ctx.policy, pay, term, stamp)[0] > facts.expected_payout_date:
                    break
                terms.update((facts.contract_id, term.contract_id))
                saving += sum(expected_components(order, term, facts.paid_amount_vnd).values()) - facts.contractual_net_vnd
            else:
                segment.setdefault('switches', []).append(dict(
                    from_partner=partner, to_partner=other, method=method,
                    count=len(orders), contract_ids=sorted(terms), saving_vnd=saving))


def best_switch(segments):
    return max((s for row in segments for s in row.get('switches', [])), default=None,
               key=lambda s: (s['saving_vnd'], s['count'], s['method'], s['from_partner'], s['to_partner']))


def alternatives(segments, context, release_id=None):
    """Incremental contributions over this release's window, subject to the owner's constraints."""
    inputs = context.get('economics', {})
    if not release_id or inputs.get('release_id') != release_id:
        inputs = {}
    rejected = context.get('rejected_decisions', [])
    switch = best_switch(segments)
    clear = all(row.get('transit_vnd') == row.get('exposure_unknown_orders') == 0
                and row['metrics']['exception_rate']['numerator'] == 0
                and all(row['metrics'][k]['value'] == 0 for k in ('open_shortfall_vnd', 'open_excess_vnd'))
                and row['method'] != 'unknown' for row in segments)
    results = []

    def compare(key, label, gross, cost, allow, condition, checks):
        net = gross - cost if type(gross) is int and type(cost) is int else None
        permitted = key not in rejected and (not allow or context.get(allow) is True)
        eligible = permitted and checks and (key == 'keep' or (net is not None and net > 0))
        value = 'chưa đủ dữ liệu' if net is None else f'{net:,} đ'.replace(',', '.')
        basis = ' theo giả định của chủ cửa hàng' if net is not None and key != 'keep' else ''
        summary = f'{label} · Lợi ích ròng trong kỳ{basis} {value}. {condition}'
        if key in rejected or (allow and context.get(allow) is False):
            summary += ' Chủ cửa hàng đã loại phương án này.'
        results.append(dict(decision=key, owner_decides=True, eligible=bool(eligible), benefit_vnd=gross,
                            cost_vnd=cost, net_benefit_vnd=net, condition=condition, summary=summary,
                            basis='current_setup' if key == 'keep' else 'owner_scenario' if net is not None else 'incomplete'))

    compare('keep', 'Giữ hiện tại', 0, 0, None, 'Mốc so sánh. Chủ cửa hàng quyết định.', True)
    switch_condition = 'Cần báo giá tương đương, chi phí chuyển đổi và xác nhận khả năng nhận thanh toán.'
    if switch:
        amount = f"{switch['saving_vnd']:,}".replace(',', '.')
        switch_condition = (f"{switch['from_partner']} → {switch['to_partner']}, {switch['count']} đơn cùng cách thu. "
                            f"Chênh theo hợp đồng {amount} đ trước chi phí chuyển đổi và vận hành. "
                            "Chỉ thử nếu dịch vụ tương đương và còn lãi.")
    elif all(row['method'] == 'ESCROW' for row in segments):
        switch_condition = 'Không thể thay riêng cổng thanh toán do sàn giữ tiền.'
    compare('change_provider', 'Đổi đối tác', switch and switch['saving_vnd'], inputs.get('switching_cost_vnd'),
            'allow_provider_change', switch_condition, inputs.get('equivalent_service') is True)
    if switch:
        results[-1].update(switch)
    compare('add', 'Thêm cách thu', inputs.get('incremental_margin_vnd'), inputs.get('added_cost_vnd'),
            'allow_new_channel', 'Lãi từ nhu cầu mới phải vượt chi phí mở và vận hành. Loại khách chuyển nội bộ.',
            inputs.get('unmet_demand_confirmed') is True)
    compare('drop', 'Bỏ kênh', inputs.get('avoidable_cost_vnd'), inputs.get('lost_margin_and_exit_cost_vnd'),
            'allow_drop', 'Chi phí tiết kiệm phải vượt lãi mất và phí đóng. Cần phương án thay thế đã thử.'
            + ('' if clear else ' Còn khoản chờ, ngoại lệ hoặc dữ liệu chưa rõ.'),
            clear and context.get('replacement_confirmed') is True and inputs.get('exit_clear') is True)
    return results
