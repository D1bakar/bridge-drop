"""Upload ids are owned: another paired device cannot drive them."""

import db
from fastapi.testclient import TestClient

from app import UPLOAD_ROOT, app

pc = TestClient(app, client=("127.0.0.1", 50000))
phone = TestClient(app, client=("192.168.1.50", 50000))
other = TestClient(app, client=("192.168.1.60", 50000))


def _wipe():
    with db.connect() as conn:
        for table in ("devices", "pair_codes", "chunked", "transfers", "presence"):
            conn.execute(f"DELETE FROM {table}")
        conn.commit()


def setup_function(_):
    _wipe()


def teardown_function(_):
    _wipe()
    for c in (phone, other):
        c.headers.pop("X-Device-Token", None)
    for p in UPLOAD_ROOT.glob(".up-*.part"):
        p.unlink(missing_ok=True)
    (UPLOAD_ROOT / "own.bin").unlink(missing_ok=True)


def _pair(c, name):
    code = pc.post("/v1/pair/code").json()["code"]
    claim = c.post("/v1/pair/claim", json={"code": code, "name": name}).json()
    c.headers["X-Device-Token"] = claim["deviceToken"]
    return claim["deviceId"]


def test_other_device_cannot_drive_my_upload():
    _pair(phone, "Pixel")
    _pair(other, "iPhone")
    data = b"mine mine mine"
    uid = phone.post("/v1/uploads/init", json={
        "name": "own.bin", "size": len(data)}).json()["uploadId"]
    assert phone.put(f"/v1/uploads/{uid}/chunk", params={"offset": 0},
                     content=data).status_code == 200

    assert other.get(f"/v1/uploads/{uid}/status").status_code == 403
    assert other.put(f"/v1/uploads/{uid}/chunk", params={"offset": len(data)},
                     content=b"x").status_code == 403
    assert other.post(f"/v1/uploads/{uid}/complete").status_code == 403
    assert other.delete(f"/v1/uploads/{uid}").status_code == 403

    # The PC owns the server and can still inspect it; the owner finishes it.
    assert pc.get(f"/v1/uploads/{uid}/status").json()["offset"] == len(data)
    assert phone.post(f"/v1/uploads/{uid}/complete").status_code == 200
