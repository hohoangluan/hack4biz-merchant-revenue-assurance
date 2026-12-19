"""Backend API against a real database service over HTTP (ephemeral ports, temporary SQLite file)."""
from __future__ import annotations

import json
import threading
import urllib.error
import urllib.request
from types import SimpleNamespace

import pytest

from backend.api.db_client import DatabaseClient
from backend.api.pipeline import DEFAULT_DATASET
from backend.api import routes as registry
from backend.api.server import FinoraApi, serve
from backend.contracts import ResolutionProposal
from backend.governance.approval import record_approval
from backend.shared_state.zones import ZoneStore
from database.server import serve as serve_database


def _start(httpd):
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{httpd.server_address[1]}"


def _stop(httpd):
    httpd.shutdown()
    httpd.server_close()


def get(base, path, method="GET"):
    req = urllib.request.Request(base + path, method=method, headers={"X-Finora-Principal": "ACC-LEHA"})
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            return resp.status, json.loads(resp.read())
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read())


@pytest.fixture(scope="module")
def stack(tmp_path_factory):
    if not DEFAULT_DATASET.exists():
        pytest.skip("BTC dataset is not present")
    db = serve_database(0, tmp_path_factory.mktemp("db") / "finora.sqlite", quiet=True, token='test-only')
    db_url = _start(db)
    api = FinoraApi(DatabaseClient(db_url, token='test-only'), featured=("MCH-018", "MCH-011"), account_stores=tuple(ACCOUNT_STORES))
    api.seed_identities()
    first = api.sync()
    web = serve(api, 0, quiet=True)
    yield {"api": api, "url": _start(web), "db_url": db_url, "first": first}
    _stop(web)
    _stop(db)
    db.store.close()


def test_first_sync_computes_and_persists_every_merchant(stack):
    assert stack["first"] == {"mode": "computed", "merchants": 40, "new_snapshots": 40, "integrity_failures": []}
    client = stack['api'].db
    views = client.list_views()
    assert len(views) == 40
    rel = client.get_release(next(v["release_id"] for v in views if v["merchant_id"] == "MCH-018"))
    assert rel["merchant_id"] == "MCH-018" and rel["payload"]["release_id"] == rel["release_id"]
    # a restarted backend loads the stored views instead of recomputing
    again = FinoraApi(client, featured=("MCH-018", "MCH-011"))
    assert again.sync() == {"mode": "loaded", "merchants": 40}
    assert again.merchants(again.principal("ACC-MAI")) == stack["api"].merchants(again.principal("ACC-MAI"))
    assert FinoraApi(client, demo=True).sync() == {"mode": "loaded", "merchants": 40}


def test_health_and_merchant_directory(stack):
    status, health = get(stack["url"], "/api/health")
    assert status == 200 and health["status"] == "ok" and health["database"] == "ok"
    status, body = get(stack["url"], "/api/merchants")
    ids = [m["id"] for m in body["merchants"]]
    assert status == 200 and len(ids) == len(ACCOUNT_STORES) and ids[:2] == ["MCH-018", "MCH-011"]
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
    assert [d["id"] for d in view["directory"]] == ["MCH-018", "MCH-011", "MCH-003", "MCH-005"]
    assert get(stack["url"], "/api/merchants/MCH-999/view")[0] == 403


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


def test_owner_drilldown_matches_both_the_channel_and_the_discrepancy(stack):
    path = "/api/merchants/MCH-011/orders?channel=TIKTOK&cause=CANCEL_NOT_REFUNDED"
    status, result = get(stack["url"], path)
    assert status == 200
    assert [row["id"] for row in result["rows"]] == ["ORD-00700"]
    for different in (path.replace("TIKTOK", "SHOPEE"),
                      path.replace("CANCEL_NOT_REFUNDED", "DUPLICATE_CAPTURE"),
                      path + "&q=ORD-00373"):
        assert get(stack["url"], different)[1]["total"] == 0


def test_orders_never_expose_buyer_fields(stack):
    rows = get(stack["url"], "/api/merchants/MCH-011/orders?size=200")[1]["rows"]
    assert rows and set(rows[0]) == {"id", "date", "time", "summary", "method", "payable", "moneyState", "booksState",
                                     "primaryCode", "received", "caseId", "contractual_net_vnd", "expected_payout_date"}
    ledger = get(stack["url"], "/api/merchants/MCH-011/orders?size=200&view=ledger")[1]
    assert ledger['release_id'] and [r['id'] for r in rows] == [r['id'] for r in ledger['rows']]
    extra = {'channel', 'verification', 'net_assumption', 'amount_at_stake_vnd', 'refund_due_vnd', 'books_gap_vnd'}
    assert all(set(row) == set(rows[0]) | extra for row in ledger['rows'])
    for sort, key in [('received','received'), ('expected','contractual_net_vnd'), ('books','books_gap_vnd')]:
        page = get(stack["url"], f"/api/merchants/MCH-011/orders?size=3&view=ledger&sort={sort}")[1]
        nums = [r[key] for r in ledger['rows'] if r[key] is not None]
        rank = abs if sort == 'books' else lambda n: n
        assert [rank(r[key]) for r in page['rows'] if r[key] is not None] == sorted(map(rank, nums), reverse=True)[:3]


def test_unknown_routes_and_methods(stack):
    assert get(stack["url"], "/api/nope")[0] == 404
    assert get(stack["url"], "/api/merchants", method="POST")[0] == 405


def test_database_down_gives_503_not_a_crash():
    api = FinoraApi(DatabaseClient("http://127.0.0.1:9", timeout=2))
    web = serve(api, 0, quiet=True)
    url = _start(web)
    try:
        status, body = get(url, "/api/merchants")
        assert status == 503 and body["error"] == "unavailable"
        status, health = get(url, "/api/health")
        assert status == 503 and api.health()["status"] == "degraded"
    finally:
        _stop(web)


def send(base, path, body, method="PUT", content_type="application/json"):
    req = urllib.request.Request(base + path, data=json.dumps(body).encode(), method=method,
                                 headers={"Content-Type": content_type, "X-Finora-Principal": "ACC-LEHA"})
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            return resp.status, json.loads(resp.read())
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read())


ACCOUNT_STORES = [("MCH-018", "owner"), ("MCH-011", "owner"), ("MCH-003", "manager"), ("MCH-005", "manager")]


def test_account_lists_owned_and_managed_stores(stack):
    status, body = get(stack["url"], "/api/account")
    assert status == 200 and body["account"]["id"] == "ACC-LEHA" and body["account"]["name"] == "Lê Hà"
    assert [(s["id"], s["access"]) for s in body["stores"]] == ACCOUNT_STORES
    assert all(s["name"] and s["location"] and s["releaseId"] for s in body["stores"])


def test_profile_carries_merchant_record_with_masked_account(stack):
    status, body = get(stack["url"], "/api/merchants/MCH-018/profile")
    assert status == 200 and body["access"] == "owner" and body["contactUpdatedAt"] is None
    p = body["profile"]
    assert (p["legalName"], p["tradeName"], p["businessType"], p["taxId"]) == (
        "Công ty TNHH Organic Góc Bếp", "Organic Góc Bếp", "company", "0401100018")
    assert p["vatRegistered"] is True and p["sizeBand"] == "small" and p["channels"] == ["POS", "WEB"]
    assert p["contactEmail"] == "finance18@merchant.example" and p["onboardedDate"] == "2025-08-30"
    assert p["bank"] == {"name": "TPBank", "accountLast4": "9514", "accountName": "CONG TY TNHH ORGANIC GOC BEP",
                         "currency": "VND", "openingDate": "2026-08-31", "openingBalance": 146600000}
    assert "880000179514" not in json.dumps(body)
    momo = [c for c in p["contracts"] if c["provider"] == "MOMO"]
    assert [(c["percentBps"], c["from"]) for c in momo] == [(150, "2026-10-15")]   # only the term in force


def test_contact_update_overrides_display_and_validates(stack):
    url = stack["url"]
    path = "/api/merchants/MCH-003/contact"
    good = {"contactEmail": "  ke.toan@merchant.example ", "address": " Số 1 <b>, TP. Hồ Chí Minh "}
    status, body = send(url, path, good)
    assert status == 200 and body["contactUpdatedAt"]
    assert body["profile"]["contactEmail"] == "ke.toan@merchant.example"
    assert body["profile"]["address"] == "Số 1 <b>, TP. Hồ Chí Minh"
    assert get(url, "/api/merchants/MCH-003/profile")[1] == body
    for bad in ({"contactEmail": "không-phải-email", "address": "x"}, {"contactEmail": "a@b.vn", "address": "  "},
                {"contactEmail": "a@b.vn", "address": "x" * 201}, {"contactEmail": "a@b.vn", "address": "a\nb"},
                {"contactEmail": "a@b.vn"}, {"contactEmail": 5, "address": "x"},
                {"contactEmail": "a@b.vn", "address": "x", "taxId": "1"}):
        assert send(url, path, bad)[0] == 400, bad
    assert send(url, path, good, content_type="text/plain")[0] == 415
    assert get(url, "/api/merchants/MCH-003/profile")[1] == body
    # a restarted backend keeps the edit and the account
    again = FinoraApi(stack['api'].db)
    again.sync()
    assert again.profile("MCH-003", again.principal("ACC-LEHA")) == body
    assert [(s["id"], s["access"]) for s in again.account(again.principal("ACC-LEHA"))["stores"]] == ACCOUNT_STORES


def test_stores_outside_the_account_are_refused(stack):
    url = stack["url"]
    assert get(url, "/api/merchants/MCH-002/profile")[0] == 403
    assert send(url, "/api/merchants/MCH-002/contact", {"contactEmail": "a@b.vn", "address": "x"})[0] == 403
    assert get(url, "/api/merchants/MCH-999/profile")[0] == 403
    assert get(url, "/api/merchants/MCH-003/contact")[0] == 405


def test_demo_principals_and_scoped_legacy_reads(stack):
    url = stack['url']
    status, body = get(url, '/api/principals')
    assert status == 200
    assert {item['account_id']: item['role'] for item in body['accounts']} == {
        'ACC-LEHA': 'owner', 'ACC-MAI': 'accountant', 'ACC-KHOA': 'accountant',
    }
    request = urllib.request.Request(url + '/api/account', headers={'X-Finora-Principal': 'ACC-MAI'})
    with urllib.request.urlopen(request, timeout=10) as response:
        account = json.load(response)
    assert account['role'] == 'accountant' and account['principal']['account_id'] == 'ACC-MAI'
    assert [(store['id'], store['access']) for store in account['stores']] == [
        (merchant, 'accountant') for merchant, _ in ACCOUNT_STORES]
    for route in ('view', 'orders', 'profile'):
        assert get(url, f'/api/merchants/MCH-002/{route}')[0] == 403
    request = urllib.request.Request(url + '/api/account', headers={'X-Finora-Principal': 'not-a-principal'})
    with pytest.raises(urllib.error.HTTPError, match='401'):
        urllib.request.urlopen(request, timeout=10)


def test_discovered_post_enforces_body_limit_and_maps_stale_approval_to_409(stack, monkeypatch):
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'off')  # This test creates raw, unreviewed Z5 fixtures.
    api = stack['api']
    store = ZoneStore(api.db)
    mid, case_key = 'MCH-018', 'ORD-P0-HTTP'
    for version in (1, 2):
        proposal = ResolutionProposal('PROP-P0-HTTP', case_key, version, 'claim_cod', 'claim', None,
                                      '', [], 'carrier', [], 500, 'net', 1, [], {}, None, 'fallback', ['claim_cod'])
        fixture = dict(proposal.to_dict(), release_id=api.binding(mid)[1].release_id)
        store.put('Z5', 'proposal', mid, case_key, fixture, 'recovery', version - 1)

    def approve(match, query, body, principal):
        return record_approval(store, mid, principal, case_key, body['version'], 'approve').to_dict()

    discover, import_module = registry.iter_modules, registry.import_module
    monkeypatch.setattr(registry, 'iter_modules', lambda path: [*discover(path),
                                                               SimpleNamespace(name='p0_test', ispkg=False)])
    monkeypatch.setattr(registry, 'import_module', lambda name: (
        SimpleNamespace(routes=lambda api: [('POST', r'/api/p0-test/approve', approve)])
        if name.endswith('.p0_test') else import_module(name)))
    web = serve(api, 0, quiet=True)
    url = _start(web)

    def post(version, size):
        body = json.dumps({'version': version}).encode().ljust(size, b' ')
        request = urllib.request.Request(url + '/api/p0-test/approve', data=body, headers={
            'Content-Type': 'application/json', 'X-Finora-Principal': 'ACC-MAI'})
        try:
            with urllib.request.urlopen(request, timeout=10) as response:
                return response.status, json.load(response)
        except urllib.error.HTTPError as error:
            return error.code, json.load(error)

    try:
        assert post(1, 64 * 1024)[0] == 409
        assert post(2, 64 * 1024 + 1)[0] == 413
        status, result = post(2, 64 * 1024)
        assert (status, result['actor'], result['proposal_version']) == (200, 'ACC-MAI', 2)
    finally:
        _stop(web)


def test_views_without_profile_are_recomputed(stack, tmp_path):
    db = serve_database(0, tmp_path / "old.sqlite", quiet=True, token='test-only')
    client = DatabaseClient(_start(db), token='test-only')
    try:
        payload = stack['api'].db.get_view("MCH-018")["payload"]
        payload["store"].pop("profile")
        client.put_view("MCH-018", {"release_id": payload["release_id"], "snapshot_digest": "old",
                                    "engine_version": payload["engine_version"], "payload": payload})
        assert FinoraApi(client).sync()["mode"] == "computed"
        assert client.get_view("MCH-018")["payload"]["store"]["profile"]["taxId"] == "0401100018"
    finally:
        _stop(db)
        db.store.close()
