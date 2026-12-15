"""Transfer lifecycle: failures leave nothing resumable, cancels clean up."""

import db
from fastapi.testclient import TestClient

from app import UPLOAD_ROOT, app

client = TestClient(app, client=("127.0.0.1", 50000))


def _wipe():
    with db.connect() as conn:
        for table in ("chunked", "transfers", "snippets", "pair_codes"):
            conn.execute(f"DELETE FROM {table}")
        conn.commit()


def setup_function(_):
    _wipe()
    db.set_setting("auto_accept", "1")


def teardown_function(_):
    _wipe()
    db.set_setting("auto_accept", "1")
    for p in UPLOAD_ROOT.glob(".up-*.part"):
        p.unlink(missing_ok=True)
    for name in ("bad.bin", "cancel.bin"):
        (UPLOAD_ROOT / name).unlink(missing_ok=True)


def _put(uid, data, offset=0):
    return client.put(f"/v1/uploads/{uid}/chunk", params={"offset": offset},
                      content=data,
                      headers={"Content-Type": "application/octet-stream"})


def _make_pending(name="cancel.bin", data=b"waiting bytes"):
    db.set_setting("auto_accept", "0")
    code = client.post("/v1/pair/code").json()["code"]
    uid = client.post("/v1/uploads/init", params={"code": code},
                      json={"name": name, "size": len(data)}).json()["uploadId"]
    assert _put(uid, data).status_code == 200
    out = client.post(f"/v1/uploads/{uid}/complete", json={}).json()
    assert out["pending"] is True
    return uid, out["id"]


def test_hash_mismatch_drops_the_staged_bytes():
    data = b"corrupt me"
    uid = client.post("/v1/uploads/init", json={
        "name": "bad.bin", "size": len(data), "client_key": "k1"}).json()["uploadId"]
    assert _put(uid, data).status_code == 200
    assert client.post(f"/v1/uploads/{uid}/complete",
                       json={"sha256": "0" * 64}).status_code == 422
    st = client.get(f"/v1/uploads/{uid}/status").json()
    assert st["status"] == "failed" and st["offset"] == 0
    # A retry must start fresh, not resume the same corrupt bytes.
    again = client.post("/v1/uploads/init", json={
        "name": "bad.bin", "size": len(data), "client_key": "k1"}).json()
    assert again["uploadId"] != uid and again["resumed"] is False
    client.delete(f"/v1/uploads/{again['uploadId']}")


def test_cancel_pending_marks_the_feed_row_cancelled():
    uid, tid = _make_pending()
    assert client.delete(f"/v1/uploads/{uid}").status_code == 200
    row = next(i for i in client.get("/v1/feed").json()["items"] if i["id"] == tid)
    assert row["status"] == "cancelled"


def test_deleting_a_pending_row_discards_the_staged_file():
    uid, tid = _make_pending()
    part = UPLOAD_ROOT / f".up-{uid}.part"
    assert part.exists()
    assert client.delete(f"/v1/feed/file/{tid}").status_code == 200
    assert not part.exists()


def test_feed_search_treats_like_wildcards_literally():
    client.post("/v1/snippets", json={"body": "100% done"})
    client.post("/v1/snippets", json={"body": "1000 done"})
    items = client.get("/v1/feed", params={"q": "100%"}).json()["items"]
    bodies = [i["body"] for i in items if i["type"] == "snippet"]
    assert bodies == ["100% done"]
