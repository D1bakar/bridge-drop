"""First run: Home guides a new user, Settings offers install, copy stays plain."""

from pathlib import Path

from fastapi.testclient import TestClient

from app import app

ROOT = Path(__file__).resolve().parent.parent
client = TestClient(app, client=("127.0.0.1", 50000))


def test_home_has_first_run_onboarding():
    html = client.get("/").text
    assert 'id="onboarding"' in html
    assert "js/onboarding.js" in html
    assert 'href="pair.html"' in html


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
