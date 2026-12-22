"""Every cause and every change has complete, specific and grounded Vietnamese copy."""
import re

import pytest

from backend.channel_review import templates
from backend.channel_review.signals import _DIMENSIONS
from backend.policy_catalog.vpbank import load_vpbank_profiles, service_reference
from backend.channel_review.vpbank import comparison, product_fit
from test_rules import RELEASE, choose, segment, signal, switch

ACCOUNTANT = (*templates.PLAN_FIELDS, 'accountant')
RAILS = {'PAYOUT_NETTING': ('ESCROW', 'SHOPEE'), 'COD_NOT_REMITTED': ('COD', 'GHN'),
         'TRANSFER_UNMATCHED': ('TRANSFER', 'BANK_TRANSFER'), 'COMMISSION_NOT_ACCRUED': ('ESCROW', 'SHOPEEFOOD'),
         'WITHHOLDING_NOT_ACCRUED': ('ESCROW', 'TIKTOK'), 'PLATFORM_SUBSIDY_MISSING': ('ESCROW', 'SHOPEE')}


def assert_plain(text):
    """No unfilled slot, system code, emoji or wording that claims a result nobody measured."""
    assert text and not re.search(r'[{}_]|\bNone\b|unknown|[A-Z]{4,}_|—|;', text), text
    assert not re.search(r'cam kết tiết kiệm|chắc chắn lấy lại|đã thu hồi|đã tiết kiệm', text, re.I) and not re.search(r'\bAI\b', text), text
    assert text[0] == text[0].upper(), text


def test_every_recurring_cause_has_its_own_template():
    assert templates.CAUSES.keys() == _DIMENSIONS.keys()
    for field in ('title', 'owner', 'accountant', 'measure', 'tradeoff'):
        assert len({copy[field] for copy in templates.CAUSES.values()}) == len(_DIMENSIONS), field


@pytest.mark.parametrize('code', _DIMENSIONS)
def test_cause_plan_is_complete_and_uses_only_the_cohort_figures(code):
    row = segment(*RAILS.get(code, ('CARD', 'ONEPAY')))
    plan = templates.process_plan(row, signal(code, _DIMENSIONS[code], 70_000))
    assert plan.keys() == set(ACCOUNTANT)
    for field, text in plan.items():
        assert_plain(text)
        assert field in ('title', 'current_title') or text.endswith('.')
        assert set(re.findall(r'\d+(?:\.\d+)*', text)) <= {'2', '8', '70.000'}, (field, text)
    # The screen shows the figures beside the headlines.
    assert not re.search(r'\d', plan['title'] + plan['current_title'])
    assert '2/8' in plan['current'] and '70.000 đ' in plan['current_effect']
    assert len(plan['title']) <= 80 and len(plan['owner']) <= 260
    if _DIMENSIONS[code] == templates.BOOKS:
        # A bookkeeping gap is not lost cash and fixing it is not a saving.
        assert not re.search(r'nhận thiếu|mất tiền|tiết kiệm', ' '.join(plan.values()))


@pytest.mark.parametrize('decision,context,economics,amounts', [
    ('change_provider', dict(allow_provider_change=True), dict(switching_cost_vnd=1000, equivalent_service=True),
     {'4.000', '1.000', '5.000', '12.000', '7.000', '8'}),
    ('add', dict(allow_new_channel=True), dict(unmet_demand_confirmed=True, incremental_margin_vnd=9000,
                                              added_cost_vnd=2000), {'9.000', '2.000', '7.000', '1.000.000'}),
    ('drop', dict(allow_drop=True, replacement_confirmed=True),
     dict(exit_clear=True, avoidable_cost_vnd=9000, lost_margin_and_exit_cost_vnd=2000),
     {'9.000', '2.000', '7.000', '1.000.000'}),
])
def test_change_plans_present_the_owner_scenario_as_an_estimate(decision, context, economics, amounts):
    rows = [segment(switches=[switch(5000)])]
    chosen, _, scenarios = choose(rows, context, **economics)
    assert chosen == decision
    plan = templates.change_plan(rows, next(s for s in scenarios if s['decision'] == decision))
    assert plan.keys() == set(ACCOUNTANT)
    for text in plan.values():
        assert_plain(text)
        assert set(re.findall(r'\d+(?:\.\d+)*', text)) <= amounts, text
    assert 'ước tính' in plan['impact'] and not re.search(r'\d', plan['title'])
    reason = templates.rationale(decision, scenarios, context, rows[0])
    assert 'ước tính' in reason and str(scenarios[0]) not in reason


def note(channel, method, partner='ONEPAY', *, profiles, code=None, **fields):
    row = segment(method, partner, channel=channel)
    row['metrics'].update(effective_fee_bps=dict(value=None), settlement_business_days=dict(value=None))
    row.update(fields)
    option = comparison(row, 'keep', profiles.get(product_fit(channel, method)[0]))
    return templates.vpbank_note(row, option, service_reference(channel, method, profiles=profiles), code)


def test_every_channel_names_the_nearest_vpbank_option_or_why_there_is_none():
    profiles = load_vpbank_profiles()
    cases = [
        (('WEB', 'CARD'), 'EcomPay', 'Cần báo giá'), (('POS', 'CARD'), 'POS/SmartPOS', 'Cần báo giá'),
        (('POS', 'VIETQR', 'VIETQR'), 'MerchantQR', 'Cần báo giá'),
        (('POS', 'EWALLET', 'MOMO'), 'MerchantQR', 'khách phải chuyển khoản'),
        (('WEB', 'COD', 'GHN'), 'EcomPay', 'không có dịch vụ thay hãng thu hộ'),
        (('SOCIAL', 'COD', 'GHN'), 'MerchantQR', 'không có dịch vụ thay hãng thu hộ'),
        (('SHOPEE', 'ESCROW', 'SHOPEE'), 'EcomPay', 'không có dịch vụ thay việc sàn Shopee'),
        (('POS', 'CASH', 'CASH'), 'MerchantQR', 'Không có dịch vụ VPBank tương đương'),
        (('WEB', 'CARD', 'VPBANK'), 'VPBank', 'đang dùng VPBank'),
        (('POS', 'unknown', 'unknown'), 'VPBank', 'Chưa rõ cách thanh toán'),
    ]
    for rail, product, reason in cases:
        text = note(*rail, profiles=profiles)
        assert product in text and reason in text, text
        assert_plain(text)


def test_missing_price_or_profile_never_becomes_a_number():
    profiles = load_vpbank_profiles()
    paid = note('WEB', 'CARD', profiles=profiles, code='SHIPPING_OMITTED')
    # Only what the shop pays its current partner, from its own payouts.
    assert re.findall(r'\d[\d.,]*\d', paid) == ['12.000', '1.000.000', '1,20'] and 'phí giao hàng' in paid
    free = note('WEB', 'CARD', profiles=profiles, ordinary_payouts=dict(count=8, base_vnd=100, fee_vnd=0))
    unknown = note('WEB', 'CARD', profiles=profiles, ordinary_payouts={})
    unproven = note('WEB', 'CARD', profiles={})
    assert 'không mất phí' in free and 'Chưa đủ đơn' in unknown and 'Chưa có tài liệu' in unproven
    for text in (free, unknown, unproven):
        assert not re.search(r'\d', text) and 'báo giá' in text
