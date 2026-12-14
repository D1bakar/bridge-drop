"""Nearby presence: live devices see each other, stale rows expire, strangers stay out."""

import time

import db
from fastapi.testclient import TestClient

from app import app

pc = TestClient(app, client=("127.0.0.1", 50000))
phone = TestClient(app, client=("192.168.1.50", 50000))


def _wipe():
    with db.connect() as conn:
        conn.execute("DELETE FROM presence")
        conn.execute("DELETE FROM devices")
        conn.execute("DELETE FROM pair_codes")
        conn.commit()


def setup_function(_):
    _wipe()


def teardown_function(_):
    _wipe()
    phone.headers.pop("X-Device-Token", None)


def _pair_phone(name="Pixel"):
    code = pc.post("/v1/pair/code").json()["code"]
    claim = phone.post("/v1/pair/claim", json={
        "code": code, "name": name, "platform": "Android"})
    return claim.json()["deviceToken"]


def test_pc_and_phone_see_each_other():
    phone.headers["X-Device-Token"] = _pair_phone()
    pc.post("/v1/presence", json={})
    out = phone.post("/v1/presence", json={}).json()
    pc_peers = [p for p in out["peers"] if p["kind"] == "pc"]
    assert pc_peers and pc_peers[0]["name"] == "My PC"
    assert all(p["id"] != out["self"]["id"] for p in out["peers"])

    view = pc.get("/v1/presence").json()["peers"]
    assert [p["name"] for p in view] == ["Pixel"]
    assert view[0]["kind"] == "phone"
    assert view[0]["platform"] == "Android"


def test_presence_expires_after_ttl():
    phone.headers["X-Device-Token"] = _pair_phone()
    phone.post("/v1/presence", json={})
    with db.connect() as conn:
        conn.execute("UPDATE presence SET last_seen=?", (time.time() - 3600,))
        conn.commit()
    assert pc.get("/v1/presence").json()["peers"] == []


def test_unpaired_lan_device_cannot_check_in():
    assert phone.post("/v1/presence", json={}).status_code == 401
    assert phone.get("/v1/presence").status_code == 401


def test_guest_with_a_live_code_can_check_in():
    code = pc.post("/v1/pair/code").json()["code"]
    out = phone.post("/v1/presence", params={"code": code}, json={"platform": "iOS"})
    assert out.status_code == 200
    assert out.json()["self"]["kind"] == "guest"
    assert out.json()["self"]["platform"] == "iOS"
    assert [p["kind"] for p in pc.get("/v1/presence").json()["peers"]] == ["guest"]


def test_repeated_beats_do_not_duplicate_rows():
    pc.post("/v1/presence", json={})
    pc.post("/v1/presence", json={})
    with db.connect() as conn:
        n = conn.execute("SELECT COUNT(*) AS n FROM presence WHERE peer_id='local'").fetchone()["n"]
    assert n == 1
