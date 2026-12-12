import pytest

from .helpers import PKG, evaluate_package


def pytest_collection_modifyitems(config, items):
    if not PKG.is_dir():
        skip = pytest.mark.skip(reason="BTC dataset not present")
        for it in items:
            if "dataset" in it.keywords or "btc_releases" in getattr(it, "fixturenames", ()):
                it.add_marker(skip)


@pytest.fixture(scope="session")
def btc_releases():
    """All 40 merchant releases of the BTC package at the Appendix A cut-off (evaluated once)."""
    return evaluate_package(PKG)
