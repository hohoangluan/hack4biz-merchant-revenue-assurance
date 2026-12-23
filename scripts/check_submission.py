"""Read-only checks of the submitted BRD, its Markdown reader, deck-v2 and prompt document."""
from decimal import Decimal
from hashlib import sha256
import html
import json
from pathlib import Path
import re
from runpy import run_path
import sys
from zipfile import ZipFile

sys.stdout.reconfigure(encoding='utf-8')  # Vietnamese text also prints when Windows pipes the output
DOCS = Path(__file__).resolve().parents[1] / 'docs'
SUB = DOCS / 'submission'
DECKS = tuple(SUB / 'deck-v2' / f'finora-deck-v2{suffix}.html' for suffix in ('', '-vi'))
brd = run_path(str(Path(__file__).with_name('sync_brd.py')))
SURVEY = {'revenue': r'(?:checking|matching|reconciling) revenue from Shopee (?:and|or) TikTok',
          'documents': r'lacked (?:supporting documents from marketplaces|accounting documents for transactions on digital platforms)',
          'returns': 'lacked procedures for controlling returns and discounts'}


def survey(text):
    """Read the three published rates of source [14]. The short body and Appendix F both quote them and must agree."""
    paragraphs = [s for s in text.splitlines() if '80 small and medium-sized enterprises' in s and '[14]' in s]
    rows = {}
    for label, phrase in SURVEY.items():
        found = {tuple(re.findall(r'(\d+(?:\.\d+)?)% (?:had difficulty )?' + phrase, s)) for s in paragraphs}
        if len(found) != 1:
            raise ValueError(f'Survey rates differ or are missing: {label}')
        (literal,), = found
        rows[label] = Decimal(literal)
        if not 0 < rows[label] <= 100:
            raise ValueError(f'Invalid survey rate for {label}')
    return rows


def thresholds(text):
    """Read the pilot gate: working-time reduction and share of freed hours reused, in percent."""
    assert 'Accuracy and the first-time correct handoff rate do not fall' in text and 'too few batches' in text
    assert 'A serious error stops the affected workstream' in text
    gate, = set(re.findall(r'reduces median minutes/100 orders by at least (\d+)%, and at least (\d+)% of the hours', text))
    return tuple(map(int, gate))


def bank_npv(text):
    """The three scenarios in million VND, low to high. Every table that quotes them must agree."""
    rows = {tuple(cell.strip() for cell in line.split('|')[2:5]) for line in text.splitlines()
            if re.match(r'\| (?:VPBank’s NPV|NPV, VND million|Net present value \(NPV\)[^|]*) \|', line)}
    (low, base, high), = rows
    return low, base, high


def deck_text(source):
    source = re.sub(r'<(style|script)\b.*?</\1>|data:[^"\')]+', '', source, flags=re.S)
    return source, re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', source)))


def check_deck(source, rates, npv):
    """The deck quotes one survey rate and three bank NPVs from the BRD, and the live AI result of slide 6 from the saved runs."""
    source, text = deck_text(source)
    assert len(re.findall(r'<section\b', source)) == 10, 'Expected 10 slides'
    assert f"{int(rates['revenue'])}%" in text, 'Survey rate'
    text = text.replace('.', ',').replace('-', '−')  # English and Vietnamese swap the two separators
    for figure in (*(value.replace('.', ',') for value in npv), *live_figures()['<html lang="vi">' in source]):
        assert figure in text, figure


def live_figures():
    """What slides 6 and 7 may say, in English and in Vietnamese, read from the saved runs."""
    data = DOCS.parent / 'datasets'
    shown = json.loads((data / 'slide-case/results.json').read_text(encoding='utf-8'))
    outcomes = {case: [run['outcome'] for run in shown['runs'] if (run['case'], run['arm']) == (case, 'agent')] for case in ('S1', 'S2')}
    repeat = shown['repeat']
    assert outcomes == {case: ['correct'] * repeat for case in ('S1', 'S2')}, 'The slide 6 case changed'
    incidents = json.loads((data / 'incident-cases/results.json').read_text(encoding='utf-8'))['incident']
    assert {(case['runs'], case['correct']) for case in incidents['stable'].values()} == {(incidents['repeat'],) * 2}, 'Unstable incident'
    every, cases = incidents['repeat'], len(incidents['stable'])
    total = every * cases
    return ((f'right in {repeat} of {repeat} runs', f'left open, {repeat} of {repeat} runs', f'Right in {total} of {total} Runs',
             f'{cases} simulated cases, {every} live AI runs each'),
            (f'đúng cả {repeat}/{repeat} lượt', f'để ngỏ cả {repeat}/{repeat} lượt', f'Đúng {total}/{total} lượt chạy',
             f'{cases} ca mô phỏng, mỗi ca {every} lượt AI thật'))


def decision(gate, reduction, reuse, accuracy_change, *, safe=True, adequate=True):
    if not safe:
        return 'stop'
    if not adequate:
        return 'inconclusive'
    if reduction < gate[0] or reuse < gate[1] or accuracy_change < 0:
        return 'not met'
    return 'continue testing'


def check_prompts():
    """Compare the rendered system messages, including the board extension."""
    sys.path.insert(0, str(DOCS.parent / 'src'))
    try:
        from backend.agents.prompts import load_prompt
        from backend.agents.board import board_prompt
        from backend.policy_intake.contract_reader import _PROMPT
    finally:
        sys.path.pop(0)
    text = (SUB / 'prompt-engineering.md').read_text(encoding='utf-8')
    versions = [('investigation', 12), ('lesson', 3), ('memory', 1), ('recovery', 6), ('note', 2)]
    for agent, version in versions:
        prompt = load_prompt(agent, version)
        if agent == 'recovery':
            prompt = board_prompt(prompt)
        fingerprint = sha256(prompt.system.encode()).hexdigest()
        assert f'| {agent} {prompt.prompt_version} | `{fingerprint}` |' in text, agent
    assert sha256(_PROMPT.encode()).hexdigest() in text, 'contract_reader'
    print(f'Item 8 · {len(versions)} system prompts + contract_reader OK')


def check():
    check_prompts()
    with ZipFile(SUB / 'finora-brd.docx') as word:
        core = word.read('docProps/core.xml').decode('utf-8')
    editor = re.search(r'<cp:lastModifiedBy>(.*?)</cp:lastModifiedBy>', core)
    assert editor is None or editor[1] in ('', 'Finora'), 'Remove the personal name from the Word metadata'
    markdown = (DOCS / 'brd/brd.md').read_text(encoding='utf8')
    assert markdown == brd['export'](), 'brd.md differs from finora-brd.docx, run scripts/sync_brd.py'
    gate, rates, npv = thresholds(markdown), survey(markdown), bank_npv(markdown)
    assert gate == (20, 50) and decision(gate, 19, 60, 0) == 'not met'
    for deck in DECKS:
        check_deck(deck.read_text(encoding='utf8'), rates, npv)
    print('BRD · Word matches Markdown · pilot at 19% / 60% / unchanged → not met')
    print('Slides · English and Vietnamese, 10 each, figures match the BRD')


if __name__ == '__main__':
    check()
