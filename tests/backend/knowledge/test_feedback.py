"""An accountant's verdict on an AI reading is remembered against the lessons that reading used."""
from datetime import datetime, timedelta, timezone

import pytest

from backend.governance.identity import Principal
from backend.knowledge import api as knowledge
from backend.shared_state.zones import InMemoryZoneStore

MID, SUBJECT = 'MCH-1', {'code': 'ENG_AMBIGUOUS_MATCH'}
PERSON = Principal('ACC', 'Kế toán', {MID: 'accountant'}, explicit=True)


@pytest.fixture
def lessons():
    store, items = InMemoryZoneStore(), []
    for text in ('Khách ghi "công trình Phú Hữu" là đơn mã CT08.', 'Khách ghi "giá đại lý" là đơn theo bảng giá BG02.'):
        draft = knowledge.submit_candidate(store, MID, dict(subject=SUBJECT, statement=text, source_refs=['case:A@1']), 'ACC')
        items.append(knowledge.confirm(store, PERSON, draft.item_id, draft.version, merchant_id=MID))
    return store, items


def review(store, item, case, outcome='confirmed', code=None, **report):
    at = datetime.now(timezone.utc).isoformat()
    said = dict(case_key=case, disposition=outcome, corrected_code=code, note='', actor='ACC', at=at,
                save_as_knowledge=False)
    said.update({key: report.pop(key) for key in ('evidence_status',) if key in report})
    return knowledge.record_review(store, MID, said, dict(dict(
        report_id='INV-1', source='ai', knowledge_used=[f'{item.item_id}@{item.version}'], proposed_hypotheses=[]), **report))


def found(store):
    return knowledge.search_knowledge(store, MID, SUBJECT, datetime.now(timezone.utc) + timedelta(minutes=1), 5)


def test_agreement_is_counted_once_per_case_and_ranks_the_lesson_first(lessons):
    store, items = lessons
    last = next(item for item in items if item.item_id == found(store)[-1]['item_id'])
    for case in ('C1', 'C1', 'C2'):
        assert review(store, last, case) == 'right'
    first = found(store)[0]
    assert (first['item_id'], first['confirmed_uses']) == (last.item_id, 2)
    assert knowledge.ai_record(store, MID) == dict(reviewed=2, right=2, right_with_lesson=2)


@pytest.mark.parametrize(('outcome', 'code'), [('corrected', 'PAYOUT_NETTING'), ('rejected', None)])
def test_a_wrong_reading_takes_its_lesson_out_of_use(lessons, outcome, code):
    store, (item, other) = lessons
    assert review(store, item, 'C1', outcome, code) == 'wrong'
    assert [row['item_id'] for row in found(store)] == [other.item_id]
    assert knowledge.ai_record(store, MID)['right'] == 0
    # A person checks the lesson again and confirms a clearer version. The old verdict stays with the old version.
    knowledge.revise(store, PERSON, item.item_id, item.version, {'statement': 'Khách ghi "công trình Phú Hữu" là đơn mã CT08.'},
                     merchant_id=MID)
    assert len(found(store)) == 2


def test_the_cause_an_accountant_chose_counts_as_right_when_the_ai_had_named_it(lessons):
    store, (item, _) = lessons
    named = [dict(code='PAYOUT_NETTING', statement='', refs=[])]
    assert review(store, item, 'C1', 'corrected', 'PAYOUT_NETTING', proposed_hypotheses=named) == 'right'
    assert len(found(store)) == 2


@pytest.mark.parametrize('report', [dict(source='fallback'), dict(evidence_status='reported_remittance'),
                                    dict(proposed_hypotheses=[dict(code='OTHER')])])
def test_a_review_that_says_nothing_about_the_reading_is_not_counted(lessons, report):
    store, (item, _) = lessons
    assert review(store, item, 'C1', **report) is None
    assert knowledge.ai_record(store, MID)['reviewed'] == 0


def ways(store, codes=('ENG_AMBIGUOUS_MATCH',)):
    return knowledge.proven_ways(store, MID, datetime.now(timezone.utc) + timedelta(minutes=1), codes)


def solved(*payments, field='source_text'):
    """A report that joined one credit to the given payments because a memo was read."""
    links = [dict(source='bank_statement:B-1', target=f'payments:{key}') for key in payments]
    return dict(cause_codes=['ENG_AMBIGUOUS_MATCH'], knowledge_used=[], trace=dict(proposed_links=[dict(
        links=links, support=[dict(ref='bank_statement:B-1', quote='tien vay va tui')], clues=['goods'])]), claims=[
            dict(ref='bank_statement:B-1', field=field, relation='mentions', value='tien vay va tui', stance='supporting'),
            dict(ref='ops_tickets:T-1', field='source_text', relation='mentions', value='khong lien quan', stance='supporting'),
            dict(ref='trace:1', field='actual_vnd', relation='eq', value=1, stance='supporting')])


def test_a_reading_the_accountant_accepts_is_offered_first_next_time_even_without_a_lesson(lessons):
    store, (item, _) = lessons
    for case in ('C1', 'C1', 'C2'):
        assert review(store, item, case, **solved('P-1', 'P-2')) == 'right'
    row, = ways(store)
    assert (row['shape'], row['right'], row['wrong']) == ('one_credit_many_orders', 2, 0)
    assert row['reads'] == ['goods'], 'the kind of sign, not the fields that happened to be read'
    assert 'vay' not in str(row) and 'P-1' not in str(row), 'no text or code of the old case is kept'
    assert ways(store, ('COD_NOT_REMITTED',)) == []


def test_a_way_that_is_rejected_as_often_as_accepted_is_no_longer_offered(lessons):
    store, (item, _) = lessons
    review(store, item, 'C1', **solved('P-1'))
    assert len(ways(store)) == 1
    review(store, item, 'C2', 'rejected', **solved('P-1'))
    assert ways(store) == []
    # The accountant looks again and agrees after all: the later review of the same case replaces the earlier one.
    review(store, item, 'C2', **solved('P-1'))
    assert ways(store)[0]['right'] == 2


def test_a_case_rightly_left_open_is_not_a_way_to_solve_the_next(lessons):
    store, (item, _) = lessons
    claims = [dict(ref='payments:P-1', field='status', relation='mentions')]
    codes = ('ENG_AMBIGUOUS_MATCH', 'DUPLICATE_CAPTURE')
    review(store, item, 'C1', cause_codes=codes[:1], ai_assessment='agrees', claims=claims)
    review(store, item, 'C2', cause_codes=codes[1:], ai_assessment='insufficient', claims=claims)
    assert ways(store, codes) == []
    review(store, item, 'C3', cause_codes=codes[1:], ai_assessment='agrees', claims=claims)
    assert [(row['code'], row['reads']) for row in ways(store, codes)] == [('DUPLICATE_CAPTURE', ['payments.status'])]
