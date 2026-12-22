"""Read-only checks of the submitted BRD, its Markdown reader, deck-v2 and prompt document."""
from decimal import Decimal
from hashlib import sha256
import html
from pathlib import Path
import re
from runpy import run_path
import sys
from zipfile import ZipFile

sys.stdout.reconfigure(encoding='utf-8')  # Vietnamese text also prints when Windows pipes the output
DOCS = Path(__file__).resolve().parents[1] / 'docs'
SUB = DOCS / 'submission'
DECKS = tuple(SUB / 'deck-v2' / f'finora-deck-v2{suffix}.html' for suffix in ('',))
brd = run_path(str(Path(__file__).with_name('sync_brd.py')))
SURVEY = {'Khó đối chiếu doanh thu hai sàn': 'khó đối chiếu doanh thu Shopee, TikTok',
          'Thiếu chứng từ từ sàn': 'thiếu chứng từ từ sàn',
          'Thiếu quy trình kiểm soát hoàn': 'thiếu quy trình kiểm soát hoàn trả'}


def survey(text):
    """Read the three published rates of source [14]. The short body and Appendix F both quote them and must agree."""
    paragraphs = [s for s in text.splitlines() if 'Trong 80 doanh nghiệp' in s and '[14]' in s]
    rows = {}
    for label, phrase in SURVEY.items():
        literal, = {tuple(re.findall(r'(\d+(?:,\d+)?)% ' + re.escape(phrase), s)) for s in paragraphs}
        literal, = literal
        rows[label] = Decimal(literal.replace(',', '.'))
        if not 0 < rows[label] <= 100:
            raise ValueError(f'Invalid survey rate for {label}')
    return rows


def thresholds(text):
    """Read the pilot gate: working-time reduction and share of freed hours reused, in percent."""
    assert 'Độ đúng và tỷ lệ bàn giao đúng lần đầu không giảm' in text and 'Thiếu lô' in text
    assert 'Một lỗi nghiêm trọng thì dừng nhánh' in text
    gate, = set(re.findall(r'giảm trung vị phút/100 đơn ít nhất (\d+)%[^,]*, dùng lại ít nhất (\d+)%', text))
    return tuple(map(int, gate))


def bank_npv(text):
    """The three scenarios in million VND, low to high. Every table that quotes them must agree."""
    rows = {tuple(cell.strip() for cell in line.split('|')[2:5]) for line in text.splitlines()
            if re.match(r'\| (?:NPV(?: của VPBank|, triệu đồng)|Giá trị hiện tại ròng \(NPV\)[^|]*) \|', line)}
    (low, base, high), = rows
    return low, base, high


def deck_text(source):
    source = re.sub(r'<(style|script)\b.*?</\1>|data:[^"\')]+', '', source, flags=re.S)
    return source, re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', source)))


def check_deck(source, rates, npv):
    """The deck quotes one survey rate, three bank NPVs, the pilot size and the measured AI result from the BRD."""
    source, text = deck_text(source)
    assert len(re.findall(r'<section\b', source)) == 10, 'Expected 10 slides'
    assert f"{int(rates['Khó đối chiếu doanh thu hai sàn'])}%" in text, 'Survey rate'
    text = text.replace('.', ',').replace('-', '−')  # English and Vietnamese swap the two separators
    for figure in (*(value.replace('.', ',') for value in npv), '35/38', '42/42', '12/12'):
        assert figure in text, figure


def decision(gate, reduction, reuse, accuracy_change, *, safe=True, adequate=True):
    if not safe:
        return 'dừng'
    if not adequate:
        return 'chưa kết luận'
    if reduction < gate[0] or reuse < gate[1] or accuracy_change < 0:
        return 'chưa đạt'
    return 'tiếp tục kiểm chứng'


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
    versions = [('investigation', 11), ('lesson', 3), ('memory', 1), ('recovery', 6), ('note', 2)]
    for agent, version in versions:
        prompt = load_prompt(agent, version)
        if agent == 'recovery':
            prompt = board_prompt(prompt)
        fingerprint = sha256(prompt.system.encode()).hexdigest()
        assert f'| {agent} {prompt.prompt_version} | `{fingerprint}` |' in text, agent
    assert sha256(_PROMPT.encode()).hexdigest() in text, 'contract_reader'
    print(f'Mục 8 · {len(versions)} system prompts + contract_reader OK')


def check():
    check_prompts()
    with ZipFile(SUB / 'finora-brd.docx') as word:
        core = word.read('docProps/core.xml').decode('utf-8')
    editor = re.search(r'<cp:lastModifiedBy>(.*?)</cp:lastModifiedBy>', core)
    assert editor is None or editor[1] in ('', 'Finora'), 'Remove the personal name from the Word metadata'
    markdown = (DOCS / 'brd/brd.md').read_text(encoding='utf8')
    assert markdown == brd['export'](), 'brd.md differs from finora-brd.docx, run scripts/sync_brd.py'
    gate, rates, npv = thresholds(markdown), survey(markdown), bank_npv(markdown)
    assert gate == (20, 50) and decision(gate, 19, 60, 0) == 'chưa đạt'
    for deck in DECKS:
        check_deck(deck.read_text(encoding='utf8'), rates, npv)
    print('BRD · Word khớp Markdown · thử nghiệm 19% / 60% / giữ nguyên → chưa đạt')
    print('Slide · bản tiếng Anh, 10 trang, số liệu khớp BRD')


if __name__ == '__main__':
    check()
