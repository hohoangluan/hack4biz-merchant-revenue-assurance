"""Contract filing uses only PDF text and the selected merchant's eligible terms."""
from base64 import b64encode
from dataclasses import replace
from datetime import date
from hashlib import sha256
from io import BytesIO
import json

import pytest
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

from backend.policy_intake.intake import match_document, safe_title
from backend.policy_catalog import ContractTerm, documents


MID = 'MCH-011'
SHOP = ContractTerm('CTR-0128', MID, 'SHOPEE', 'SHOPEE', 'ESCROW', date(2026, 1, 1), None,
                    0, 0, 850, 150, 0, 2, 17)
GHN = replace(SHOP, contract_id='CTR-0125', provider_code='GHN', method_code='COD', rail_code='COD')
CARD = replace(SHOP, contract_id='CTR-0122', provider_code='ONEPAY', method_code='CARD', rail_code='CARD_DOM')
CARDS = [CARD, replace(CARD, contract_id='CTR-0123', rail_code='CARD_INT')]
OTHER = replace(SHOP, contract_id='CTR-0999', merchant_id='MCH-018')
CONTRACTS = [SHOP, GHN, *CARDS, OTHER]


def match(*pages, contracts=CONTRACTS):
    return match_document(dict(pages=[dict(text=p, method='native') if isinstance(p, str) else p for p in pages]),
                          contracts, merchant_id=MID)


def test_real_pdf_is_read_once_and_its_filename_cannot_choose_another_contract():
    writer = PdfWriter()
    page = writer.add_blank_page(600, 800)
    font = DictionaryObject({NameObject('/Type'): NameObject('/Font'), NameObject('/Subtype'): NameObject('/Type1'),
                             NameObject('/BaseFont'): NameObject('/Helvetica')})
    page[NameObject('/Resources')] = DictionaryObject({NameObject('/Font'): DictionaryObject({NameObject('/F1'): font})})
    layer = DecodedStreamObject()
    layer.set_data(b'BT /F1 12 Tf 20 700 Td (Services agreement - Shopee CTR-0128. Effective from 2026-01-01.) Tj ET')
    page[NameObject('/Contents')] = writer._add_object(layer)
    output = BytesIO()
    writer.write(output)
    doc = documents.read_contract(dict(format='pdf', source_kind='private_contract',
                                       content=b64encode(output.getvalue()).decode()))
    result = match_document(doc, {c.contract_id: c for c in CONTRACTS}, merchant_id=MID)
    assert result['contract_id'] == SHOP.contract_id and result['match_basis'] == 'contract_id'
    assert result['candidate_ids'] == [SHOP.contract_id]
    assert safe_title('GHN.pdf', doc['sha256'], date.today()) == 'GHN'


def test_exact_identifier_disambiguates_the_same_provider_and_ignores_running_headers():
    result = match('OnePay. Hợp đồng ctr-0122.', 'CTR-0122')
    assert result['contract_id'] == CARD.contract_id
    assert match('OnePay')['candidate_ids'] == ['CTR-0122', 'CTR-0123']
    assert match('OnePay')['contract_id'] is None
    assert match('CTR-0128', contracts=[SHOP, SHOP])['contract_id'] is None


@pytest.mark.parametrize('text,expected', [
    ('Hợp đồng Shopee Việt Nam', SHOP.contract_id), ('GHN Express', GHN.contract_id),
    ('GIAO HÀNG NHANH', GHN.contract_id),
])
def test_unique_partner_in_the_selected_shop(text, expected):
    result = match(text)
    assert result['contract_id'] == expected and result['match_basis'] == 'provider'


@pytest.mark.parametrize('pages', [
    ['CTR-0999 Shopee'], ['CTR-0128', 'CTR-0999'], ['CTR-0128', 'CTR-0125'],
    ['CTR-0128', 'Đối tác GHN'], ['CTR-0128 Viettel Post'], ['Shopee GHN'],
    ['CTR-0128', 'MCH-018'], ['CTR-0128-01 Shopee'], ['CTR-0128X Shopee'],
    ['CTR-0I28 Shopee'], ['ShopeeFood'], ['Shopee Food'], ['user@shopee.vn'],
    ['Dịch vụ thu hộ COD'], ['CTR-0128', ''], [dict(text='CTR-0128', method='ocr', confidence=0.54)],
    [dict(text='CTR-0128', method='native', incomplete=True)],
])
def test_conflicts_ambiguous_or_unreadable_sources_stay_unmatched_and_scoped(pages):
    result = match(*pages)
    assert result['contract_id'] is None and result['match_basis'] == 'unmatched' and result['reason']
    assert result['candidate_ids'] and set(result['candidate_ids']) <= {c.contract_id for c in CONTRACTS[:-1]}
    assert OTHER.contract_id not in json.dumps(result)


def test_only_foreign_contracts_yield_no_candidates():
    assert match('Shopee', contracts=[OTHER])['candidate_ids'] == []


@pytest.mark.parametrize('name', ['Hợp đồng Shopee 2026', 'Phụ lục đối soát - GHN', 'J&T Express', 'CTR-0128'])
def test_ordinary_filename_is_preserved(name):
    assert safe_title(name + '.PDF', 'a' * 64, date(2026, 12, 19)) == name


@pytest.mark.parametrize('name', [
    'Hợp_đồng_Nguyễn_Văn_An.pdf', 'Hợp đồng Alice Smith.pdf', 'hop-dong-0901234567.pdf',
    'a@example.test.pdf', 'stk_1234_5678_9101.pdf', '../Shopee.pdf', 'a\\GHN.pdf',
    '<script>.pdf', 'Hợp đồng\u202eabc.pdf', None, 1234, '.pdf', 'x' * 200 + '.pdf',
])
def test_private_or_invalid_filename_has_a_safe_stable_fallback(name):
    digest = sha256(b'pdf').hexdigest()
    assert safe_title(name, digest, date(2026, 12, 19)) == f'Hợp đồng 19-12-2026 · {digest[:8]}'
