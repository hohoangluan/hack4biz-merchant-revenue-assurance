import csv

import pytest

from backend.api.pipeline import DEFAULT_DATASET
from backend.policy_catalog.actions import actions_for, get_action
from backend.policy_catalog.parameters import PARAMETERS, get_parameter
from backend.policy_catalog.partners import load_partner_profiles
from backend.policy_catalog.playbooks import get_playbook, load_playbooks
from backend.policy_catalog.vpbank import load_vpbank_profiles


@pytest.fixture(scope='module')
def dataset():
    if not DEFAULT_DATASET.is_dir():
        pytest.skip('BTC dataset is not present')
    return DEFAULT_DATASET


def test_action_codes_filter_by_rail_and_channel():
    assert {item.action_kind for item in actions_for('IN_TRANSIT')} == {'wait_and_recheck', 'no_action'}
    assert get_action('claim_cod').amount_basis == 'net'
    assert get_action('refund_customer').amount_basis == 'gross'
    assert get_action('correct_books').involves_books
    assert get_action('chargeback_response') not in actions_for('CHARGEBACK', rail='MOMO')
    assert get_action('investigate_pos') not in actions_for('FALSE_PAYMENT_SUCCESS', channel='WEB')


def test_playbooks_cover_sandbox_codes_and_keep_danger_guards(dataset):
    with (dataset / 'reference/root_causes.csv').open(encoding='utf-8-sig', newline='') as stream:
        rows = {row['root_cause_code']: row for row in csv.DictReader(stream)}
    playbooks = load_playbooks(dataset)
    assert set(playbooks) == {*rows, 'ENG_BOOKS_MISMATCH'}  # The engine names one books cause the catalog lacks.
    for code, playbook in playbooks.items():
        assert code not in rows or playbook['default_action_vi'] == rows[code]['default_action_vi']
        assert playbook['steps'] and all(step['action_code'] in playbook['action_codes'] for step in playbook['steps'])
    cod = get_playbook('COD_NOT_REMITTED', dataset=dataset)
    assert cod['responsible_party'] == 'carrier_ops'
    assert 'tracking_no' in cod['evidence_checklist']
    assert 'engine_past_due' in cod['preconditions']
    assert get_playbook('TRANSFER_UNMATCHED', dataset=dataset)['prohibitions'] == ('no_double_collection',)
    assert get_playbook('CHARGEBACK', dataset=dataset)['deadline'] == 'acquirer_response_deadline'


def test_partner_profiles_use_sandbox_contract_types_not_market_terms(dataset):
    profiles = load_partner_profiles(dataset)
    cod = next(item for item in profiles.values() if item.partner_type == 'COD')
    assert cod.claim_unit == 'carrier_expected_remit_date' and 'tracking_no' in cod.required_ids
    assert cod.claim_window == 'unknown' and cod.source == 'reference/merchant_provider_contracts.csv'


def test_vpbank_snapshot_is_dated_and_never_guesses_fees(dataset):
    profiles = load_vpbank_profiles(dataset)
    assert set(profiles) == {'MerchantQR', 'POS/SmartPOS', 'SoftPOS', 'EcomPay'}
    assert all(profile['as_of'] == '2026-12-07' and profile['fee'] == 'unknown' for profile in profiles.values())
    assert all(profile['source'].endswith('vpbank-merchant-services-snapshot.md') for profile in profiles.values())
    assert profiles['MerchantQR']['methods'] == ('VIETQR', 'TRANSFER')


def test_parameter_values_have_provenance():
    expected = {'recurring_min_cases': 2, 'recurring_window_days': 30, 'concentration_min_n': 10,
                'major_amount_vnd': 1_000_000, 'history_cutoff': '2026-10-31',
                'similar_case_k': 5, 'annual_cost_of_capital': 0.12}
    assert {name: get_parameter(name) for name in expected} == expected
    assert all(set(entry) == {'value', 'rationale', 'source'} and entry['rationale'] and entry['source']
               for entry in PARAMETERS.values())
