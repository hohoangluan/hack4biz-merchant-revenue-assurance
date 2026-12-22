"""A full memory is shortened only when code and Decision 2 agree that nothing was lost."""
import pytest

from backend.agents.fake import ScriptedLLM
from backend.agents.gemini_decision import DecisionError
from backend.knowledge import digest
from backend.shared_state.zones import InMemoryZoneStore

ITEMS = [dict(item_id=key, version=2, statement=text, confirmed_uses=uses) for key, text, uses in (
    ('K1', 'Khách của cửa hàng mình mà ghi "công trình Phú Hữu" thì đó là đơn mã CT08 nhé, xem ghi chú đơn.', 0),
    ('K2', 'Còn nếu khách ghi "công trình Phú Mỹ" thì đó là đơn mã CT05, cũng xem trong ghi chú đơn.', 1),
    ('K3', 'Khách ghi "giá đại lý" là đơn tính theo bảng giá BG02, trừ đơn sau 20 giờ.', 3))]
SHORT = [dict(ids=['K1', 'K2'], statement='Ghi chú đơn: "công trình Phú Hữu" mã CT08, "công trình Phú Mỹ" mã CT05.'),
         dict(ids=['K3'], statement='"giá đại lý": bảng giá BG02, trừ sau 20 giờ.')]
BUDGET = 200


@pytest.fixture(autouse=True)
def judge(monkeypatch):
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'enforce')
    scores = dict(meaning_changed=0.01, condition_lost=0.01)
    monkeypatch.setattr(digest, 'score_checks', lambda context, questions: scores)
    return scores


def lines(reply=SHORT, budget=BUDGET, store=None, llm=None):
    llm = llm or ScriptedLLM({'memory': [dict(lines=reply)]})
    return digest.memory_lines(store or InMemoryZoneStore(), 'M', ITEMS, llm, 'live', budget), llm


def test_lessons_that_fit_are_given_as_written_without_a_model_call():
    (kept, more), llm = lines(budget=1000)
    assert [row['ids'] for row in kept] == [['K3'], ['K2'], ['K1']] and more == 0 and not llm.calls


def test_a_checked_digest_is_used_and_kept_for_the_next_case():
    store = InMemoryZoneStore()
    (kept, more), llm = lines(store=store)
    assert more == 0 and [(row['ids'], row['confirmed_uses']) for row in kept] == [(['K3'], 3), (['K1', 'K2'], 1)]
    lines(store=store, llm=llm)
    assert len(llm.calls) == 1


@pytest.mark.parametrize('broken', [
    SHORT[:1],                                                                         # a lesson disappeared
    [SHORT[0], dict(ids=['K3'], statement='Đơn theo bảng giá BG02, trừ sau 20 giờ.')],       # its sign disappeared
    [SHORT[0], dict(ids=['K3'], statement='"giá đại lý": bảng giá BG02.')],             # its exception disappeared
    [SHORT[0], dict(ids=['K3'], statement='"giá đại lý", "giá sỉ": BG02, trừ 20 giờ.')],  # a sign was invented
    [dict(ids=['K1', 'K3'], statement=SHORT[0]['statement']), dict(ids=['K2'], statement=SHORT[1]['statement'])],
])
def test_a_digest_that_lost_or_moved_a_sign_is_dropped(broken):
    (kept, more), _ = lines(broken)
    assert [row['ids'] for row in kept] == [['K3'], ['K2']] and more == 1, 'the best proven lessons stay as written'


def test_a_digest_with_another_meaning_or_no_check_is_dropped(judge, monkeypatch):
    judge['meaning_changed'] = 0.9
    assert lines()[0][1] == 1

    def down(context, questions):
        raise DecisionError('timeout')
    monkeypatch.setattr(digest, 'score_checks', down)
    assert lines()[0][1] == 1
