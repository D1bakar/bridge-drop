"""First run: Home guides a new user, Settings offers install, copy stays plain."""

from pathlib import Path

from fastapi.testclient import TestClient

from app import app

ROOT = Path(__file__).resolve().parent.parent
client = TestClient(app, client=("127.0.0.1", 50000))


def test_home_guides_a_new_user():
    html = client.get("/").text
    assert 'id="nearby-list"' in html
    js = client.get("/js/presence.js").text
    assert "No devices nearby yet." in js
    assert "Pair a phone" in js


def test_pair_page_explains_the_phone_side():
    # A phone opening Pair without a scanned code used to fail silently.
    html = client.get("/pair.html").text
    assert 'id="claim-hint"' in html
    js = client.get("/js/pair-page.js").text
    assert "cannot show a code" in js
    assert "e.status === 401" in js


def test_settings_has_install_slot():
    html = client.get("/settings.html").text
    assert 'id="install-hint"' in html
    assert 'id="install-app"' in html


def test_pwa_wires_the_install_prompt():
    js = client.get("/js/pwa.js").text
    assert "beforeinstallprompt" in js
    assert "install-app" in js


def test_no_developer_jargon_in_user_copy():
    # Users should read "Bridge is offline", never ":8000" or "Mock".
    for f in (ROOT / "js").glob("*.js"):
        text = f.read_text(encoding="utf-8")
        assert ":8000 running" not in text, f
        assert "'Mock'" not in text, f
