"""Unpaired LAN devices are strangers: pairing unlocks the API.

The PC itself reaches the server over loopback and needs no pairing. A phone
(other LAN address) must claim a one-time code once; its device token is the
pass afterwards.
"""

import db
from fastapi.testclient import TestClient

from app import app

pc = TestClient(app, client=("127.0.0.1", 50000))
phone = TestClient(app, client=("192.168.1.50", 50000))


def _wipe():
    with db.connect() as conn:
        conn.execute("DELETE FROM devices")
        conn.execute("DELETE FROM pair_codes")
        conn.commit()


def setup_function(_):
    _wipe()


def teardown_function(_):
    _wipe()
    phone.headers.pop("X-Device-Token", None)


def test_unpaired_lan_device_gets_401():
    for path in ("/v1/files", "/v1/feed", "/v1/settings", "/v1/devices", "/v1/snippets"):
        assert phone.get(path).status_code == 401, path
    assert phone.post("/v1/snippets", json={"body": "hi"}).status_code == 401
    assert phone.get("/v1/uploads/nope/status").status_code == 401
    # Discovery and the pair page itself stay reachable.
    assert phone.get("/v1/info").status_code == 200
    assert phone.get("/").status_code == 200
    # The PC owns the server: loopback needs no pairing.
    assert pc.get("/v1/files").status_code == 200


def test_preflight_reaches_cors_without_a_token():
    r = phone.options("/v1/files", headers={
        "Origin": "http://127.0.0.1:5500",
        "Access-Control-Request-Method": "GET",
    })
    assert r.status_code == 200


def test_live_code_is_a_guest_pass():
    code = pc.post("/v1/pair/code").json()["code"]
    assert phone.get("/v1/feed", params={"code": code}).status_code == 200


def test_claiming_a_code_unlocks_the_phone():
    code = pc.post("/v1/pair/code").json()["code"]
    claim = phone.post("/v1/pair/claim", json={"code": code, "name": "Pixel"})
    assert claim.status_code == 201
    phone.headers["X-Device-Token"] = claim.json()["deviceToken"]
    assert phone.get("/v1/feed").status_code == 200
    assert phone.get("/v1/settings").status_code == 200


def test_revoked_token_locks_the_phone_again():
    code = pc.post("/v1/pair/code").json()["code"]
    claim = phone.post("/v1/pair/claim", json={"code": code, "name": "Old Phone"})
    tok = claim.json()["deviceToken"]
    phone.headers["X-Device-Token"] = tok
    assert phone.get("/v1/feed").status_code == 200
    did = claim.json()["deviceId"]
    assert pc.delete(f"/v1/devices/{did}").status_code == 200
    assert phone.get("/v1/feed").status_code == 401


def test_vercel_demo_stays_open(monkeypatch):
    monkeypatch.setenv("VERCEL", "1")
    stranger = TestClient(app, client=("203.0.113.9", 50000))
    assert stranger.get("/v1/files").status_code == 200
