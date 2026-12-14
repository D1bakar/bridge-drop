"""Device info carries the pair hint: exact LAN URL the phone must open."""

from fastapi.testclient import TestClient

import app as backend_app

client = TestClient(backend_app.app, client=("127.0.0.1", 50000))


def test_health_endpoint():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"ok": True}


def test_info_has_lan_url():
    body = client.get("/v1/info").json()
    assert body["lan_url"].startswith("http://")
    assert body["lan_url"].endswith(":8000/")


def test_info_reports_host_platform():
    import platform

    body = client.get("/v1/info").json()
    expected = {"Darwin": "macOS", "Windows": "Windows", "Linux": "Linux"}.get(
        platform.system(), platform.system())
    assert body["platform"] == expected
