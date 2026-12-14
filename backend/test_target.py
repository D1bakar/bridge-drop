"""Send to a specific device: it waits for that device, and only it can accept."""

import db
from fastapi.testclient import TestClient

from app import UPLOAD_ROOT, app

pc = TestClient(app, client=("127.0.0.1", 50000))
phone = TestClient(app, client=("192.168.1.50", 50000))
other = TestClient(app, client=("192.168.1.60", 50000))


def _wipe():
    with db.connect() as conn:
        conn.execute("DELETE FROM devices")
        conn.execute("DELETE FROM pair_codes")
        conn.execute("DELETE FROM chunked")
        conn.execute("DELETE FROM transfers")
        conn.execute("DELETE FROM presence")
        conn.commit()


def setup_function(_):
    _wipe()


def teardown_function(_):
    _wipe()
    for c in (phone, other):
        c.headers.pop("X-Device-Token", None)
    for p in UPLOAD_ROOT.glob(".up-*.part"):
        p.unlink(missing_ok=True)
    for name in ("t.bin", "t (1).bin", "t (2).bin"):
        (UPLOAD_ROOT / name).unlink(missing_ok=True)


def _pair(c, name):
    code = pc.post("/v1/pair/code").json()["code"]
    claim = c.post("/v1/pair/claim", json={
        "code": code, "name": name, "platform": "Android"}).json()
    c.headers["X-Device-Token"] = claim["deviceToken"]
    return claim["deviceId"]


def _pending_to(target_id, name="t.bin", data=b"airdrop me"):
    uid = pc.post("/v1/uploads/init", json={
        "name": name, "size": len(data), "target_id": target_id}).json()["uploadId"]
    put = pc.put(f"/v1/uploads/{uid}/chunk", params={"offset": 0}, content=data)
    assert put.status_code == 200
    out = pc.post(f"/v1/uploads/{uid}/complete").json()
    assert out["pending"] is True
    return out["id"]


def test_targeted_send_waits_for_target_accept():
    did = _pair(phone, "Pixel")
    tid = _pending_to(did)
    pend = phone.get("/v1/pending").json()["items"]
    assert [p["name"] for p in pend] == ["t.bin"]
    assert pend[0]["id"] == tid
    assert pend[0]["sender"] == db.get_setting("device_name", "My PC")
    # the PC is not prompted for a phone-targeted file, but can see it in History
    assert pc.get("/v1/pending").json()["items"] == []
    assert any(i["id"] == tid and i["status"] == "pending"
               for i in pc.get("/v1/feed").json()["items"])
    acc = phone.post(f"/v1/feed/accept/{tid}").json()
    assert acc["name"] == "t.bin"
    assert (UPLOAD_ROOT / "t.bin").exists()
    assert phone.get("/v1/pending").json()["items"] == []


def test_other_device_cannot_accept_or_decline():
    did = _pair(phone, "Pixel")
    _pair(other, "iPhone")
    tid = _pending_to(did)
    assert other.post(f"/v1/feed/accept/{tid}").status_code == 403
    assert other.post(f"/v1/feed/decline/{tid}").status_code == 403
    # the target still owns it afterwards
    assert phone.post(f"/v1/feed/decline/{tid}").json()["declined"] is True


def test_feed_is_scoped_for_phones():
    _pair(phone, "Pixel")
    _pair(other, "iPhone")
    with db.connect() as conn:
        target = conn.execute("SELECT id FROM devices WHERE name='Pixel'").fetchone()["id"]
    _pending_to(target)
    assert any(i["name"] == "t.bin" for i in phone.get("/v1/feed").json()["items"])
    assert not any(i["name"] == "t.bin" for i in other.get("/v1/feed").json()["items"])
    assert any(i["name"] == "t.bin" for i in pc.get("/v1/feed").json()["items"])


def test_unknown_target_rejected():
    r = pc.post("/v1/uploads/init", json={"name": "x.bin", "size": 1, "target_id": "nope"})
    assert r.status_code == 422
