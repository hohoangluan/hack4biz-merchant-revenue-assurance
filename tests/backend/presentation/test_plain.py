import re
from types import SimpleNamespace

from backend.common.paths import DEFAULT_DATASET
from backend.policy_catalog.partners import _PROCESS
from backend.policy_catalog.playbooks import load_playbooks
from backend.presentation.plain import FIELD_VI, humanize, knowledge_view

CAUSES = {'COD_NOT_REMITTED': SimpleNamespace(name_vi='COD chưa nộp', default_action_vi='Yêu cầu bảng kê.')}
MACHINE = re.compile(r'[a-z]+_[a-z_]+|[A-Z]+_[A-Z_]+|Playbook|Sandbox|bps|SLA|Observed|unknown')


def item(statement, subject, tier='policy', **extra):
    return dict(statement=statement, subject=subject, tier=tier, **extra)


def test_every_evidence_and_partner_field_has_a_plain_name():
    used = {name for row in load_playbooks(DEFAULT_DATASET).values() for name in row['evidence_checklist']}
    used |= {name for fields, _ in _PROCESS.values() for name in fields}
    assert used - FIELD_VI.keys() == set()


def test_knowledge_templates_read_as_plain_vietnamese():
    rows = [
        item('GHN/COD/COD: payout T+7 business days, cutoff 17:00 local; fee 150 bps + 11000 VND, commission 0 bps, '
             'payment fee 0 bps, withholding 0 bps. SLA grace: 1 business days.',
             {'partner': 'GHN', 'method': 'COD', 'rail': 'COD'}),
        item('Sandbox partner process: expected_settlement; reference fields: provider_txn_id, bank_reference. '
             'Claim window: unknown; response expectation: unknown.',
             {'partner': 'ONEPAY', 'method': 'CARD', 'rail': 'CARD_DOM', 'topic': 'partner_process'}),
        item('Playbook COD_NOT_REMITTED: Simulate a request. Evidence: tracking_no.', {'code': 'COD_NOT_REMITTED'}),
        item('Observed 0/1 verified independent receipts.', {'code': 'COD_NOT_REMITTED', 'partner': 'JNT'}, 'observed',
             sample_size=1, outcome_counts={}, median_arrival_business_days=None, can_suggest_wait=False,
             data_window={'through': '2026-12-02T23:59:59+07:00'}),
    ]
    seen = [knowledge_view(row, CAUSES) for row in rows]
    assert [row['group'] for row in seen] == ['terms', 'process', 'playbook', 'history']
    for row in seen:
        assert not MACHINE.search(row['statement_vi'] + ' ' + row['about_vi']), row
    assert '7 ngày làm việc' in seen[0]['statement_vi'] and '1,5% + 11.000đ' in seen[0]['statement_vi']


def test_human_written_notes_are_kept_and_codes_in_prose_are_named():
    note = knowledge_view(item('Gọi GHN trước 10h.', {'channel': 'COD'}, 'hypothesis'), CAUSES)
    assert note['statement_vi'] == 'Gọi GHN trước 10h.' and note['group'] == 'notes'
    assert humanize('Xem cod_shipments:SHP-1, remitted_at trống (COD_NOT_REMITTED).', CAUSES) == \
        'Xem vận đơn SHP-1, thời điểm chuyển tiền trống (COD chưa nộp).'
