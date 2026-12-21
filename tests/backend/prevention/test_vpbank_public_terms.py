"""Public merchant references are advisory and never populate a shop's actual offer."""
from copy import deepcopy
from urllib.parse import urlsplit

import pytest

from backend.common.paths import DEFAULT_DATASET
from backend.policy_catalog.vpbank import load_vpbank_profiles
from backend.presentation.owner import _bank_projection
from backend.prevention.vpbank import comparison, product_fit, public_terms


@pytest.fixture(scope='module')
def profiles():
    if not DEFAULT_DATASET.is_dir():
        pytest.skip('BTC dataset is not present')
    return load_vpbank_profiles(DEFAULT_DATASET)


def compare(profiles, channel, method, partner='INCUMBENT'):
    key, _ = product_fit(channel, method)
    rail = dict(channel=channel, method=method, partner=partner,
                metrics=dict(order_count=dict(value=8), effective_fee_bps=dict(value=120, sample_size=8),
                             settlement_business_days=dict(value=2, sample_size=8)),
                ordinary_payouts=dict(count=8, base_vnd=1_000_000, fee_vnd=12_000))
    return comparison(rail, 'keep', profiles.get(key))


@pytest.mark.parametrize('channel,product,page,domestic', [
    ('POS', 'POS/SmartPOS', 'page=1', '1,2–2,2%'),
    ('WEB', 'EcomPay', 'page=2', '1,4–1,6%'),
])
def test_public_card_tariff_is_scoped_to_product_and_not_an_offer(profiles, channel, product, page, domestic):
    raw = compare(profiles, channel, 'CARD')
    original = deepcopy(raw)
    view = _bank_projection(raw)
    assert raw == original and 'public_terms' not in raw
    assert raw['vpbank_fee_bps']['value'] is None and raw['vpbank_settlement_days']['value'] is None
    assert raw['top_choice'] is None and raw['ranking_status'] == 'insufficient_comparable_evidence'
    assert view['break_even']['basis'] == 'incumbent_contract' and view['break_even']['percent'] == 1.2
    assert view['product'] == product and view['status'] == 'incomplete'
    assert view['sources'] == [f"{profiles[product]['source']} ({profiles[product]['as_of']})"]
    terms = view['public_terms']
    link = urlsplit(terms['url'])
    assert (link.scheme, link.netloc, link.fragment) == ('https', 'www.vpbank.com.vn', page)
    assert terms['kind'] == 'tariff' and terms['effective_from'] == '2024-08-01'
    notes = ' '.join(terms['notes'])
    assert all(t in notes for t in ('triển khai mới', 'chưa gồm VAT', 'NAPAS 0,7%', domestic, '2,4–3,0%'))
    if channel == 'POS':
        assert all(t in notes for t in ('đã gồm VAT', '176.000 đ', '220.000 đ', 'miễn thuê'))
        assert 'MID' not in notes
    else:
        assert all(t in notes for t in ('1.500 đ', '3.000 đ', '10.000 giao dịch', '2.000 đ',
                                        'đúng ngưỡng', '700.000 đ/MID/tháng', 'token'))
        assert 'miễn thuê' not in notes


def test_qr_promotion_is_not_a_zero_fee_transfer_assumption(profiles):
    raw = compare(profiles, 'POS', 'VIETQR')
    terms = _bank_projection(raw)['public_terms']
    assert terms['kind'] == 'promotion' and '2026' in terms['title']
    assert terms['url'].startswith('https://www.vpbank.com.vn/uu-dai/sme/')
    assert 'Không mặc định áp dụng cho VietQR chuyển khoản' in ' '.join(terms['notes'])
    assert raw['vpbank_fee_bps']['value'] is None and raw['top_choice'] is None
    assert public_terms(dict(raw, status='no_direct_equivalent')) is None
    assert public_terms(dict(raw, sources=[])) is None


@pytest.mark.parametrize('channel,method', [
    ('WEB', 'COD'), ('TIKTOK', 'ESCROW'), ('WEB', 'EWALLET'), ('WEB', 'QR_GATEWAY'),
    ('POS', 'TRANSFER'), ('POS', 'EWALLET'), ('SOCIAL', 'CARD'),
])
def test_unrelated_methods_never_inherit_card_or_qr_terms(profiles, channel, method):
    raw = compare(profiles, channel, method)
    assert _bank_projection(raw)['public_terms'] is None
    assert public_terms(dict(raw, status='incomplete')) is None


def test_missing_evidence_cash_and_self_comparison(profiles):
    assert compare(profiles, 'POS', 'CASH') is None
    assert compare(profiles, 'WEB', 'CARD', partner='VPBANK') is None
    assert _bank_projection(compare({}, 'WEB', 'CARD'))['public_terms'] is None
    assert public_terms(dict(compare(profiles, 'WEB', 'CARD'), product='POS/SmartPOS')) is None


def test_shopee_can_show_separate_web_card_example_only(profiles):
    from backend.api.routes.prevention import _published
    alt = compare(profiles, 'SHOPEE', 'ESCROW', 'SHOPEE')
    raw = dict(vpbank_alternative=alt, release_id='current')
    ref = _bank_projection(alt)['fee_reference']
    assert _published(raw, 'current')['vpbank_alternative']['fee_reference'] == ref
    assert _published(dict(raw, freshness='needs_recheck'), 'current')['vpbank_alternative'] == alt
    assert _published(raw, 'newer')['vpbank_alternative'] == alt
    assert 'fee_reference' not in alt and alt['status'] == 'no_direct_equivalent'
    assert public_terms(alt) is None and 'break_even' not in alt
    assert ref['scope'] == 'web_card' and ref['url'].endswith('#page=2')
    assert ref['napas_bps'] == 70 and ref['napas_fixed_vnd'] == 1500
    assert ref['partner_example']['name'] == 'SePay' and ref['partner_example']['settlement'] == 'T+1'
    assert ref['international_bps'] == [140, 160] and ref['monthly_per_mid_vnd'] == 700000
    assert not any(alt[k]['value'] is not None for k in ('vpbank_fee_bps', 'vpbank_settlement_days'))
    assert _bank_projection(dict(alt, sources=[]))['fee_reference'] is None
    assert _bank_projection(dict(alt, product='POS/SmartPOS'))['fee_reference'] is None


def test_examples_separate_pos_and_qr(profiles):
    ref = _bank_projection(compare(profiles, 'POS', 'CARD'))['fee_reference']
    assert ref['scope'] == 'pos_card' and ref['napas_fixed_vnd'] == 0
    assert ref['rental_vnd']['SmartPOS'] == 220000 and 'partner_example' not in ref
    qr = _bank_projection(compare(profiles, 'WEB', 'COD'))['fee_reference']
    assert qr['scope'] == 'qr_payment' and qr['through'] == '2026-12-31'
    assert 'napas_bps' not in qr


def test_saved_response_tariff_snapshot_matches_api():
    from scripts.export_bank_references import TARGET, render
    assert TARGET.read_text(encoding='utf8') == render()
