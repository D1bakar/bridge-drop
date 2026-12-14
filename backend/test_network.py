"""Bootstrap addresses: never loopback in a QR, list every reachable interface."""

from fastapi.testclient import TestClient

from app import app, get_lan_ip, local_addresses

client = TestClient(app, client=("127.0.0.1", 50000))


def test_local_addresses_are_reachable_ipv4():
    addrs = local_addresses()
    assert addrs, "expected at least one LAN address in this environment"
    for ip in addrs:
        assert len(ip.split(".")) == 4
        assert not ip.startswith(("127.", "169.254.", "0."))
    assert get_lan_ip() == addrs[0]


def test_info_lists_every_address():
    body = client.get("/v1/info").json()
    assert body["lan_urls"] and body["lan_url"].endswith(":8000/")
    assert body["lan_urls"][0] == body["lan_url"]
    assert all("127.0.0.1" not in u and "localhost" not in u for u in body["lan_urls"])


def test_loopback_host_never_leaks_into_the_pair_url():
    # Regression: opening Bridge at http://127.0.0.1:8000 made the QR point
    # the phone at itself.
    body = client.post("/v1/pair/code", headers={"host": "127.0.0.1:8000"}).json()
    assert "127.0.0.1" not in body["url"] and "localhost" not in body["url"]
    assert body["url"].startswith("http://")


def test_pair_url_keeps_a_reachable_host():
    body = client.post("/v1/pair/code", headers={"host": "192.168.43.7:8000"}).json()
    assert body["url"].startswith("http://192.168.43.7:8000/")


def test_qr_host_override_is_validated():
    code = client.post("/v1/pair/code").json()["code"]
    good = local_addresses()[0]
    assert client.get("/v1/pair/qr", params={"code": code, "host": good}).status_code == 200
    assert client.get("/v1/pair/qr",
                      params={"code": code, "host": "10.9.9.9"}).status_code == 422


def test_wsl_prefers_the_windows_host_address(monkeypatch):
    # Regression: on WSL the phone got the NAT address (172.x) and could not
    # reach it; the Windows host address is the one that works.
    import app as backend

    monkeypatch.setattr(backend, "is_wsl", lambda: True)
    monkeypatch.setattr(backend, "_windows_host_addresses", lambda: ["10.222.24.12"])
    addrs = backend.local_addresses()
    assert addrs[0] == "10.222.24.12"
    assert addrs.count("10.222.24.12") == 1
    body = client.get("/v1/info").json()
    assert body["lan_url"] == "http://10.222.24.12:8000/"
    assert body["lan_urls"][0] == "http://10.222.24.12:8000/"


def test_wsl_host_lookup_is_cached(monkeypatch):
    import app as backend

    calls = []

    class Result:
        stdout = "10.0.0.5\n"

    def fake_run(*args, **kwargs):
        calls.append(args)
        return Result()

    monkeypatch.setattr(backend, "_WSL_HOST_IPS", None)
    monkeypatch.setattr(backend.subprocess, "run", fake_run)
    assert backend._windows_host_addresses() == ["10.0.0.5"]
    assert backend._windows_host_addresses() == ["10.0.0.5"]
    assert len(calls) == 1
