"""Backend API against a real database service over HTTP (ephemeral ports, temporary SQLite file)."""
from __future__ import annotations

import json
import threading
import urllib.error
import urllib.request

import pytest

from backend.api.db_client import DatabaseClient
from backend.api.pipeline import DEFAULT_DATASET
from backend.api.server import FinoraApi, serve
from database.server import serve as serve_database


def _start(httpd):
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{httpd.server_address[1]}"


def _stop(httpd):
    httpd.shutdown()
    httpd.server_close()


def get(base, path, method="GET"):
    req = urllib.request.Request(base + path, method=method)
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            return resp.status, json.loads(resp.read())
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read())


@pytest.fixture(scope="module")
def stack(tmp_path_factory):
    if not DEFAULT_DATASET.exists():
        pytest.skip("BTC dataset is not present")
    db = serve_database(0, tmp_path_factory.mktemp("db") / "finora.sqlite", quiet=True)
    db_url = _start(db)
    api = FinoraApi(DatabaseClient(db_url), featured=("MCH-018", "MCH-011"))
    first = api.sync()
    web = serve(api, 0, quiet=True)
    yield {"api": api, "url": _start(web), "db_url": db_url, "first": first}
    _stop(web)
    _stop(db)
    db.store.close()


def test_first_sync_computes_and_persists_every_merchant(stack):
    assert stack["first"] == {"mode": "computed", "merchants": 40, "new_snapshots": 40, "integrity_failures": []}
    client = DatabaseClient(stack["db_url"])
    views = client.list_views()
    assert len(views) == 40
    rel = client.get_release(next(v["release_id"] for v in views if v["merchant_id"] == "MCH-018"))
    assert rel["merchant_id"] == "MCH-018" and rel["payload"]["release_id"] == rel["release_id"]
    # a restarted backend loads the stored views instead of recomputing
    again = FinoraApi(client, featured=("MCH-018", "MCH-011"))
    assert again.sync() == {"mode": "loaded", "merchants": 40}
    assert again.merchants() == stack["api"].merchants()


def test_health_and_merchant_directory(stack):
    status, health = get(stack["url"], "/api/health")
    assert status == 200 and health["status"] == "ok" and health["database"] == "ok"
    status, body = get(stack["url"], "/api/merchants")
    ids = [m["id"] for m in body["merchants"]]
    assert status == 200 and len(ids) == 40 and ids[:2] == ["MCH-018", "MCH-011"]
    assert all(m["releaseId"].startswith("REL-") and m["name"] for m in body["merchants"])


def test_merchant_view_carries_engine_results(stack):
    status, view = get(stack["url"], "/api/merchants/MCH-018/view")
    assert status == 200 and view["schema"] == "finora-ui/2"
    assert list(view["stores"]) == ["MCH-018"] and "orders" not in view["stores"]["MCH-018"]
    assert view["stores"]["MCH-018"]["orderCount"] == 59
    assert {c["shop"] for c in view["cases"].values()} == {"MCH-018"}
    assert view["cases"]["ORD-00047"]["code"] == "COD_NOT_REMITTED"
    assert view["cases"]["ORD-00047"]["amount"] == 418460
    assert view["cases"]["ORD-02186"]["code"] == "IN_TRANSIT"
    assert len(view["directory"]) == 40
    assert get(stack["url"], "/api/merchants/MCH-999/view")[0] == 404


def test_orders_cover_every_order_with_search_filter_and_paging(stack):
    url = stack["url"]
    status, all_rows = get(url, "/api/merchants/MCH-018/orders?size=200")
    assert status == 200 and all_rows["total"] == 59 and len(all_rows["rows"]) == 59
    assert len({r["id"] for r in all_rows["rows"]}) == 59
    page2 = get(url, "/api/merchants/MCH-018/orders?size=20&page=2")[1]
    assert (page2["page"], page2["pages"], len(page2["rows"])) == (2, 3, 20)
    assert page2["rows"] == all_rows["rows"][20:40]
    hit = get(url, "/api/merchants/MCH-018/orders?q=ord-00047")[1]["rows"]
    assert [(r["id"], r["moneyState"], r["caseId"], r["payable"]) for r in hit] == [
        ("ORD-00047", "short", "ORD-00047", 436000)]
    cased = get(url, "/api/merchants/MCH-018/orders?state=case&size=200")[1]
    assert cased["total"] == 14 and all(r["caseId"] for r in cased["rows"])
    transit = get(url, "/api/merchants/MCH-018/orders?state=in_transit&size=200")[1]
    assert {r["primaryCode"] for r in transit["rows"]} == {"IN_TRANSIT"}
    assert get(url, "/api/merchants/MCH-018/orders?page=x")[0] == 400


def test_orders_never_expose_buyer_fields(stack):
    rows = get(stack["url"], "/api/merchants/MCH-011/orders?size=200")[1]["rows"]
    assert rows and set(rows[0]) == {"id", "date", "time", "summary", "method", "payable", "moneyState", "booksState",
                                     "primaryCode", "received", "caseId"}


def test_unknown_routes_and_methods(stack):
    assert get(stack["url"], "/api/nope")[0] == 404
    assert get(stack["url"], "/api/merchants", method="POST")[0] == 405


def test_database_down_gives_503_not_a_crash():
    api = FinoraApi(DatabaseClient("http://127.0.0.1:9", timeout=2))
    web = serve(api, 0, quiet=True)
    url = _start(web)
    try:
        status, body = get(url, "/api/merchants")
        assert status == 503 and body["error"] == "database unavailable"
        status, health = get(url, "/api/health")
        assert status == 200 and health["database"] == "unavailable" and health["status"] == "degraded"
    finally:
        _stop(web)
