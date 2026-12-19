import pytest


@pytest.fixture(autouse=True)
def review_scripted_output(request):
    if not request.node.name.startswith('test_live_'):
        request.getfixturevalue('scripted_guard')
