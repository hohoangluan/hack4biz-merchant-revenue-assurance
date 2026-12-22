"""Every branch of the channel decision, on synthetic figures."""
import pytest

from backend.channel_review import templates
from backend.channel_review.economics import alternatives
from backend.channel_review.rules import candidates, decide, weak_point

RELEASE = 'REL-' + 'a' * 24


def value(n, **extra):
    return dict(value=n, **extra)


def segment(method='EWALLET', partner='MOMO', *, orders=8, sales=1_000_000, short=0, excess=0, exceptions=0, late=0,
            signal=None, switches=(), channel='WEB', fee=12_000):
    row = dict(channel=channel, method=method, partner=partner, transit_vnd=0, exposure_unknown_orders=0,
               timing=dict(due_orders=orders, first_late_orders=late), switches=list(switches),
               ordinary_payouts=dict(count=orders, base_vnd=sales, fee_vnd=fee),
               metrics=dict(sales_revenue_vnd=value(sales), order_count=value(orders), open_shortfall_vnd=value(short),
                            open_excess_vnd=value(excess),
                            exception_rate=value(None, numerator=exceptions, denominator=orders)))
    if signal:
        row.update(signal=signal, signals=[signal])
    return row


def signal(code='SHIPPING_OMITTED', dimension='merchant_cash_shortfall', amount=70_000):
    return dict(code=code, dimension=dimension, affected=2, total=8, events=2, event_unit='lô đối soát',
                amount_vnd=amount)


def switch(saving, **extra):
    return dict(from_partner='MOMO', to_partner='ZALOPAY', method='EWALLET', count=8, later_orders=0,
                saving_vnd=saving, from_fee_vnd=12_000, to_fee_vnd=12_000 - saving) | extra


def choose(rows, context=None, **economics):
    context = dict(context or {})
    if economics:
        context['economics'] = dict(release_id=RELEASE, **economics)
    scenarios = alternatives(rows, context, RELEASE)
    options = candidates(rows, context, scenarios=scenarios)
    return decide(options, scenarios), options, scenarios


ADD = dict(allow_new_channel=True)
DROP = dict(allow_drop=True, replacement_confirmed=True)
CHANGE = dict(allow_provider_change=True)


def test_each_change_wins_only_with_a_positive_net_benefit():
    assert choose([segment(switches=[switch(5000)])], CHANGE, switching_cost_vnd=4999, equivalent_service=True)[0] == 'change_provider'
    assert choose([segment(switches=[switch(5000)])], CHANGE, switching_cost_vnd=5000, equivalent_service=True)[0] == 'keep'
    demand = dict(unmet_demand_confirmed=True, incremental_margin_vnd=100)
    assert choose([segment()], ADD, added_cost_vnd=99, **demand)[0] == 'add'
    assert choose([segment()], ADD, added_cost_vnd=100, **demand)[0] == 'keep'
    exit_ = dict(exit_clear=True, avoidable_cost_vnd=100)
    assert choose([segment()], DROP, lost_margin_and_exit_cost_vnd=99, **exit_)[0] == 'drop'
    assert choose([segment()], DROP, lost_margin_and_exit_cost_vnd=100, **exit_)[0] == 'keep'


@pytest.mark.parametrize('context,economics', [
    ({}, dict(switching_cost_vnd=0, equivalent_service=True)),
    (dict(allow_provider_change=False), dict(switching_cost_vnd=0, equivalent_service=True)),
    (CHANGE, dict(switching_cost_vnd=0)),
    (CHANGE, dict(equivalent_service=True)),
    (dict(CHANGE, rejected_decisions=['change_provider']), dict(switching_cost_vnd=0, equivalent_service=True)),
])
def test_permission_service_and_price_are_all_required(context, economics):
    decision, options, _ = choose([segment(switches=[switch(5000)])], context, **economics)
    assert decision == 'keep' and options == ['keep']


def test_an_answer_for_an_earlier_release_never_prices_this_one():
    rows = [segment(switches=[switch(5000)])]
    context = dict(CHANGE, economics=dict(release_id='REL-old', switching_cost_vnd=0, equivalent_service=True))
    scenarios = alternatives(rows, context, RELEASE)
    assert decide(candidates(rows, context, scenarios=scenarios), scenarios) == 'keep'


BOTH = {**ADD, **DROP, **CHANGE}


@pytest.mark.parametrize('margin,avoided,saving,expected', [
    (100, 50, 80, 'add'), (50, 100, 80, 'drop'), (50, 80, 100, 'change_provider'),
    (100, 100, 100, 'add'), (90, 100, 100, 'change_provider'),
])
def test_best_net_benefit_wins_and_ties_prefer_the_reversible_change(margin, avoided, saving, expected):
    rows = [segment(switches=[switch(saving + 10)])]
    decision, options, _ = choose(rows, BOTH, switching_cost_vnd=10, equivalent_service=True,
                                  unmet_demand_confirmed=True, incremental_margin_vnd=margin + 10, added_cost_vnd=10,
                                  exit_clear=True, avoidable_cost_vnd=avoided + 10, lost_margin_and_exit_cost_vnd=10)
    assert options == ['keep', 'change_provider', 'add', 'drop'] and decision == expected


def test_equal_net_prefers_the_smaller_outlay_whatever_the_option_order():
    rows = [segment(switches=[switch(110)])]
    _, options, scenarios = choose(rows, BOTH, switching_cost_vnd=10, equivalent_service=True, unmet_demand_confirmed=True,
                                   incremental_margin_vnd=600, added_cost_vnd=500)
    assert decide(options, scenarios) == decide(options[::-1], scenarios[::-1]) == 'change_provider'


def test_recurring_cause_is_fixed_inside_keep_unless_a_priced_change_wins():
    rows = [segment('CARD', 'ONEPAY', signal=signal(), short=70_000), segment(switches=[switch(5000)])]
    assert choose(rows)[0] == 'process_change'
    assert choose(rows, dict(allow_process_changes=False))[0] == 'keep'
    assert choose(rows, dict(rejected_decisions=['process_change']))[0] == 'keep'
    assert choose(rows, CHANGE, switching_cost_vnd=1, equivalent_service=True)[0] == 'change_provider'


def test_rejecting_every_option_leaves_no_decision():
    assert choose([segment(signal=signal())], dict(rejected_decisions=['keep']))[:2] == (None, [])


def test_weak_point_puts_customer_money_first_then_cash_then_quality():
    late, repeated = segment('CARD', 'ONEPAY', late=3), segment('COD', 'GHN', signal=signal(amount=0))
    wrong = segment('VIETQR', 'VIETQR', exceptions=1)
    small, big = segment('COD', 'JNT', short=1), segment('COD', 'GHN', short=9)
    extra = segment('QR_GATEWAY', 'VNPAY', excess=5)
    assert weak_point([late, small, big, extra]) == ('excess', extra, 5)
    assert weak_point([late, small, big]) == ('shortfall', big, 9)
    assert weak_point([wrong, repeated, late]) == ('late', late, 3)
    assert weak_point([wrong, repeated]) == ('recurring', repeated, 2)
    assert weak_point([segment(), wrong]) == ('exception', wrong, 1)
    dear = segment('CARD', 'ONEPAY', fee=99_000)
    assert weak_point([segment(), dear]) == ('none', dear, 0)


@pytest.mark.parametrize('rows,kind,part', [
    ([segment(excess=5000)], 'excess', '5.000 đ'), ([segment(short=7000)], 'shortfall', '7.000 đ'),
    ([segment(late=3)], 'late', '3/8 đơn'), ([segment(exceptions=1)], 'exception', '1/8 đơn'),
    ([segment()], 'none', 'báo giá'), ([segment(signal=signal('FEE_NOT_ACCRUED', 'accounting_adjustment'))],
                                       'recurring', 'Sổ chưa ghi phí MoMo'),
])
def test_keep_always_names_a_weak_point_an_action_a_condition_and_a_date(rows, kind, part):
    found, weak, amount = weak_point(rows)
    review = templates.keep_review(found, weak, amount, '2026-12-15')
    assert found == kind and part in review['weak_point'] and review['review_on'] == '2026-12-15'
    assert all(review[k].endswith('.') for k in ('weak_point', 'action', 'condition'))
    unknown = templates.keep_review(found, weak, amount, None)
    assert unknown['review_on'] is None and unknown['review_basis'] == 'Sau kỳ đối soát kế tiếp'


@pytest.mark.parametrize('method,partner,part', [
    ('COD', 'GHN', 'vận đơn cho GHN'), ('VIETQR', 'VIETQR', 'sao kê'), ('CASH', 'CASH', 'quỹ cuối ca'),
    ('unknown', 'unknown', 'Tìm chứng từ'), ('CARD', 'ONEPAY', 'OnePay để tra soát'),
])
def test_shortfall_action_goes_to_whoever_holds_the_evidence(method, partner, part):
    row = segment(method, partner, short=7000)
    review = templates.keep_review(*weak_point([row]), None)
    assert part in review['action'] and 'unknown' not in str(review)


@pytest.mark.parametrize('switches,context,economics,part', [
    ([], {}, {}, 'Chưa có báo giá nào'),
    ([switch(5000)], dict(allow_provider_change=False), {}, 'Bạn đã chọn chưa đổi'),
    ([switch(5000)], dict(rejected_decisions=['change_provider']), {}, 'Bạn đã chọn chưa đổi'),
    ([switch(-5)], CHANGE, {}, 'chưa có đối tác nào lợi hơn'),
    ([switch(5000)], CHANGE, {}, 'giữ lại thêm 5.000 đ. Chỉ đáng đổi khi chi phí chuyển đổi thấp hơn'),
    ([switch(5000)], CHANGE, {}, 'xin thêm báo giá VPBank trên chính'),
    ([switch(5000)], CHANGE, dict(switching_cost_vnd=9000), 'không bù được 9.000 đ'),
    ([switch(5000)], CHANGE, dict(switching_cost_vnd=10), 'chưa xác nhận đủ điều kiện'),
])
def test_keep_explains_why_a_change_is_not_proven(switches, context, economics, part):
    rows = [segment(switches=switches)]
    decision, _, scenarios = choose(rows, context, **economics)
    assert decision == 'keep' and part in templates.rationale(decision, scenarios, context, rows[0])


def test_owner_is_asked_only_for_answers_that_could_change_the_decision():
    rows = [segment(switches=[switch(5000)])]
    option = dict(status='incomplete')

    def ask(context, **economics):
        return templates.owner_questions(choose(rows, context, **economics)[2], context, rows[0], option)

    assert len(ask({})) == 2 and 'MoMo sang ZaloPay' in ask({})[0] and 'VPBank báo giá' in ask({})[1]
    assert ask(dict(allow_provider_change=False)) == []
    assert len(ask({}, switching_cost_vnd=1)) == 1
    assert len(ask(dict(allow_provider_change=False, allow_new_channel=True, allow_drop=True))) == 2
