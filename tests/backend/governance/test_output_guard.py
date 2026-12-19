"""Safety checks independent of the language model used to author an explanation."""
import pytest

from backend.governance import output_guard as guard
from backend.agents.gemini_decision import DecisionError


@pytest.mark.parametrize('agent', ['investigation', 'knowledge', 'policy', 'improvement', 'advice'])
def test_guard_drops_private_fields_and_fails_closed(agent, scripted_guard, monkeypatch):
    calls = []

    def transport(data, questions):
        calls.append(data)
        assert 'secret' not in data and '0903335555' not in data
        assert 'pending' in data
        raise DecisionError('timeout')

    monkeypatch.setattr(guard, '_score', transport)
    result = guard.review_output(agent, facts={'status': 'pending', 'contact': 'secret', 'merchant_id': 'secret',
                                                'buyer': {'email': 'secret'}, 'tracking_no': 'secret',
                                                'records': [{'account_number': 'secret', 'field': '0903335555'}]},
                                  output={'answer': 'Chưa kiểm tra xong.'})
    assert len(calls) == 1 and result['error'] == 'timeout' and result['blocking']
    result = guard.review_output(agent, facts={'status': 'pending'}, output={'answer': 'Gọi 0903335555'})
    assert result['error'] == 'private_context' and result['blocking'] and len(calls) == 1
    monkeypatch.setattr(guard, '_score', lambda data, questions: dict.fromkeys(questions, True))
    invalid = guard.review_output(agent, facts={'status': 'pending'}, output={'answer': 'Chờ xác nhận.'})
    assert invalid['blocking'] and invalid['error'] == 'invalid_response'
