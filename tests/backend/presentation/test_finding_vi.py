import re
from pathlib import Path

from backend.financial_intelligence import diagnosis
from backend.presentation.view_model import FINDING_VI


def test_every_engine_rule_has_a_vietnamese_sentence():
    source = Path(diagnosis.__file__).read_text(encoding='utf-8')
    rules = set(re.findall(r'"((?:DX|BK|CV)-[A-Z]*-?\d\d)"', source))
    rules |= {'BK-COMM', 'BK-WITH'}   # built as "BK-" + component.upper()[:4]
    assert len(rules) > 20
    assert rules - FINDING_VI.keys() == set()
