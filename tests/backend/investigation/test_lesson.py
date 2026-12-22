"""An accountant solves a case, says why, and the investigator can use the reason on the next one."""
import csv
import json
from datetime import datetime
from pathlib import Path

import pytest

from backend.agents.fake import ScriptedLLM
from backend.api.pipeline import run_pipeline
from backend.governance.identity import Principal
from backend.investigation import lesson
from backend.investigation.api import run_investigation
from backend.investigation.human import DISPOSITION_KIND
from backend.investigation.scope import CaseScope
from backend.knowledge import api as knowledge
from backend.shared_state.zones import InMemoryZoneStore

ROOT = Path(__file__).resolve().parents[3] / 'datasets/hard-cases'
AS_OF = datetime.fromisoformat('2026-12-02T23:59:59+07:00')

NOTE = 'BNK là của đơn Combo B, khách ghi nhuộm tóc là làm combo B, combo A chỉ gội với cắt, xem ghi chú đơn'
LESSON = 'Nội dung chuyển khoản ghi "nhuom toc" là trả cho đơn có ghi chú Combo B.'


@pytest.fixture(scope='module')
def shop():
    with (ROOT / 'answers.csv').open(encoding='utf-8-sig', newline='') as f:
        rows = {row['case_id']: row for row in csv.DictReader(f)}
    entry = run_pipeline(ROOT / 'package', AS_OF, {rows['L1a']['merchant_id']}).results[0]
    person = Principal('ACC-T', 'Kế toán thử', {entry.merchant_id: 'accountant'}, explicit=True)
    return rows, entry, person


def quote(ref, value):
    return dict(ref=ref, field='source_text', relation='mentions', value=value, stance='supporting', statement='Nội dung ghi.')


def link(found):
    return [dict(source=f'bank_statement:{credit}', target=f'payments:{payment}') for credit, payment in found]


def pairs(row):
    return [pair.split('>') for pair in row['answer'].split('|')]


def draft(**changes):
    return dict(dict(usable=True, statement=LESSON, ask='', same_as=None, conflicts_with=None, missed=''), **changes)


def solved(row, memo='nhuom toc'):
    return dict(claims=[quote(f'bank_statement:{pairs(row)[0][0]}', memo)], proposed_links=link(pairs(row)))


def teach(shop, store, *replies, note=NOTE, case='L1a', links=None, reach='shop', lesson_reply=None, person=None):
    rows, entry, accountant = shop
    llm = ScriptedLLM({'lesson': [lesson_reply or draft()], 'investigation': list(replies)}, model='cx/gpt-6.1-terra')
    return lesson.teach(store, entry.context, entry.release, rows[case]['order_id'], person or accountant, llm,
                        entry.context.as_of, note=note, links=link(pairs(rows[case])) if links is None else links,
                        reach=reach, mode='live')


def test_a_solved_case_becomes_a_lesson_for_the_next_one(shop):
    rows, entry, person = shop
    store = InMemoryZoneStore()
    result = teach(shop, store, solved(rows['L1a']))
    assert (result['status'], result['check']) == ('ready', 'solved')
    item, subject = result['item'], knowledge.case_subject(entry.context, entry.release, rows['L1b']['order_id'])
    assert item['statement'] == LESSON and item['status'] == 'pending'
    assert not knowledge.current_knowledge(store, entry.merchant_id, subject, entry.context.as_of, 5)

    knowledge.confirm(store, person, item['item_id'], item['version'], merchant_id=entry.merchant_id)
    llm = ScriptedLLM({'investigation': [solved(rows['L1b'])]}, model='cx/gpt-6.1-terra')
    report = run_investigation(store, entry.context, entry.release, rows['L1b']['order_id'], llm,
                               entry.context.as_of, mode='live')
    assert 'là trả cho đơn có ghi chú Combo B' in llm.calls[0]['messages'][0]['content'], 'data closed before the lesson must still see it'
    assert report.trace['proposed_links']


@pytest.mark.parametrize(('reply', 'status'), [
    (draft(usable=False, statement='', ask='Bạn thấy chữ gì trong nội dung chuyển khoản?'), 'needs_sign'),
    (draft(statement='Báo có BNK-700001 trả cho đơn này.'), 'needs_sign'),
    (draft(statement='Người A hay ghi "nhuom toc".'), 'needs_sign'),
])
def test_text_about_one_case_is_not_kept(shop, reply, status):
    store = InMemoryZoneStore()
    result = teach(shop, store, lesson_reply=reply)
    assert result['status'] == status and result['ask']
    assert not store.list('Z11', 'item', shop[1].merchant_id)


def test_a_lesson_that_does_not_reproduce_the_answer_is_not_kept(shop):
    store = InMemoryZoneStore()
    result = teach(shop, store, dict(claims=[quote(f"bank_statement:{pairs(shop[0]['L1a'])[0][0]}", 'nhuom toc')]))
    assert (result['status'], result['check']) == ('not_helpful', 'still_open')
    assert not store.list('Z11', 'item', shop[1].merchant_id)


def test_a_sign_nobody_wrote_falls_back_to_the_accountants_words(shop):
    store = InMemoryZoneStore()
    result = teach(shop, store, solved(shop[0]['L1a']), lesson_reply=draft(statement='Khách ghi "uon toc" là đơn Combo B.'))
    assert result['item']['statement'] == NOTE


@pytest.mark.parametrize(('field', 'status'), [('same_as', 'duplicate'), ('conflicts_with', 'conflict')])
def test_known_lessons_are_not_repeated_or_contradicted_silently(shop, field, status):
    rows, entry, person = shop
    store = InMemoryZoneStore()
    item = teach(shop, store, solved(rows['L1a']))['item']
    knowledge.confirm(store, person, item['item_id'], item['version'], merchant_id=entry.merchant_id)
    result = teach(shop, store, case='L1b', lesson_reply=draft(**{field: item['item_id']}))
    assert result['status'] == status and result['existing']['statement'] == LESSON
    assert len(store.list('Z11', 'item', entry.merchant_id)) == 1


def test_wrong_money_wrong_person_and_empty_reason_are_refused(shop):
    rows, entry, _ = shop
    store = InMemoryZoneStore()
    other = pairs(rows['L1b'])
    with pytest.raises(ValueError, match='Khoản|Tổng'):
        teach(shop, store, links=link([[pairs(rows['L1a'])[0][0], other[0][1]]]))
    with pytest.raises(ValueError, match='dấu hiệu'):
        teach(shop, store, note='ok')
    with pytest.raises(PermissionError):
        teach(shop, store, person=Principal('OWN-T', 'Chủ', {entry.merchant_id: 'owner'}, explicit=True))


def test_options_offer_only_free_money(shop):
    rows, entry, _ = shop
    found = lesson.options(CaseScope(entry.context, entry.release, rows['L1a']['order_id']))
    credit, payment = pairs(rows['L1a'])[0]
    assert f'bank_statement:{credit}' in {row['ref'] for row in found['credits']}
    assert found['payments'][0]['own'] and f'payments:{payment}' in {row['ref'] for row in found['payments']}


def test_a_withdrawn_lesson_stops_at_once(shop):
    rows, entry, person = shop
    store = InMemoryZoneStore()
    item = teach(shop, store, solved(rows['L1a']))['item']
    active = knowledge.confirm(store, person, item['item_id'], item['version'], merchant_id=entry.merchant_id)
    subject = knowledge.case_subject(entry.context, entry.release, rows['L1b']['order_id'])
    search = lambda: knowledge.current_knowledge(store, entry.merchant_id, subject, entry.context.as_of, 5)
    assert [row['item_id'] for row in search()] == [item['item_id']]
    knowledge.withdraw(store, person, active.item_id, active.version, merchant_id=entry.merchant_id)
    assert not search()


def test_a_corrected_cause_teaches_without_an_allocation(shop):
    rows, entry, _ = shop
    store, key = InMemoryZoneStore(), rows['L1a']['order_id']
    with pytest.raises(ValueError, match='Chọn khoản'):
        teach(shop, store, links=[])
    store.put('Z4b', DISPOSITION_KIND, entry.merchant_id, key, dict(
        case_key=key, disposition='rejected', corrected_code=None,
        note=NOTE, actor='ACC-T', at='2026-12-22T10:00:00+07:00', save_as_knowledge=False), 'investigation', 0)
    result = teach(shop, store, links=[])
    assert (result['status'], result['check']) == ('ready', 'unchecked')
    assert result['item']['subject'] == {'code': 'ENG_AMBIGUOUS_MATCH'}


def test_a_reading_the_accountant_confirmed_leads_the_next_briefing(shop):
    row = shop[0]['H04']
    entry = run_pipeline(ROOT / 'package', AS_OF, {row['merchant_id']}).results[0]
    store = InMemoryZoneStore()

    def read(order):
        llm = ScriptedLLM({'investigation': [solved(row, 'cho vo Người A')]}, model='cx/gpt-6.1-terra')
        report = run_investigation(store, entry.context, entry.release, order, llm, entry.context.as_of, mode='live', force=True)
        return report, llm.calls[0]['messages'][0]['content']

    report, system = read('ORD-70009')
    assert report.trace['proposed_links'][0]['clues'] == ['buyer_name'] and 'thử trước' not in system
    knowledge.record_review(store, entry.merchant_id, dict(
        case_key=report.case_key, disposition='confirmed', corrected_code=None, note='', actor='ACC-T',
        at=datetime.now().astimezone().isoformat(), save_as_knowledge=False), report.to_dict())
    _, system = read('ORD-70010')
    section = system.split('### Cách làm kế toán đã xác nhận đúng, thử trước')[1].split('###')[0]
    assert 'một báo có trả nhiều đơn: kế toán đồng ý 1/1 hồ sơ' in section and 'nhắc người mua của đơn' in section
    assert 'Người A' not in section and 'BNK' not in section


@pytest.mark.parametrize(('case', 'order', 'memo', 'clue'), [
    ('H02', 'ORD-70003', '07 va 09', 'order_code'), ('H04', 'ORD-70009', 'tien vay va tui', 'goods'),
    ('L3a', 'ORD-70085', 'chot live', None)])
def test_the_kind_of_sign_is_recognised_from_the_quote(shop, monkeypatch, case, order, memo, clue):
    monkeypatch.setattr(CaseScope, 'items_of', lambda *_: ['1 x Váy hoa nhí'])
    row = shop[0][case]
    entry = run_pipeline(ROOT / 'package', AS_OF, {row['merchant_id']}).results[0]
    llm = ScriptedLLM({'investigation': [solved(row, memo)]}, model='cx/gpt-6.1-terra')
    report = run_investigation(InMemoryZoneStore(), entry.context, entry.release, order, llm, entry.context.as_of, mode='live')
    assert report.trace['proposed_links'][0]['clues'] == ([clue] if clue else [])


def test_the_investigators_own_miss_is_compared_with_the_accountants_answer(shop):
    rows, entry, _ = shop
    store, key = InMemoryZoneStore(), rows['L1a']['order_id']
    open_case = ScriptedLLM({'investigation': [dict(claims=[quote(f"bank_statement:{pairs(rows['L1a'])[0][0]}", 'nhuom toc')])]},
                            model='cx/gpt-6.1-terra')
    before = run_investigation(store, entry.context, entry.release, key, open_case, entry.context.as_of, mode='live')
    assert before.source == 'ai' and not before.trace['proposed_links']
    rewrite = ScriptedLLM({'lesson': [draft(missed='AI thấy "nhuom toc" nhưng không biết đó là đơn Combo B.')],
                           'investigation': [solved(rows['L1a'])]}, model='cx/gpt-6.1-terra')
    result = lesson.teach(store, entry.context, entry.release, key, shop[2], rewrite, entry.context.as_of, note=NOTE,
                          links=link(pairs(rows['L1a'])), mode='live')
    sent = json.loads(rewrite.calls[0]['messages'][1]['content'])['earlier']
    assert sent['did'] == 'left the money open' and sent['reasoning']
    assert result['missed'].startswith('AI thấy')
