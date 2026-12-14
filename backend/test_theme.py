"""Theme layer: dark mode is a strict token inversion, motion respects the user."""

from pathlib import Path

from fastapi.testclient import TestClient

from app import app

ROOT = Path(__file__).resolve().parent.parent
client = TestClient(app, client=("127.0.0.1", 50000))


def test_theme_css_served_and_inverts_tokens():
    css = client.get("/css/theme.css").text
    assert "prefers-color-scheme: dark" in css
    assert "--color-canvas: #262523" in css
    assert "--color-ink: #ececec" in css
    assert "prefers-reduced-motion" in css


def test_tokens_stay_verbatim():
    # Dark overrides live in theme.css; the source-of-truth token file is untouched.
    tokens = (ROOT / "css" / "tokens.css").read_text()
    assert "prefers-color-scheme" not in tokens


def test_every_page_loads_theme_and_dark_chrome():
    for page in ("/", "/send.html", "/history.html", "/pair.html", "/settings.html"):
        html = client.get(page).text
        assert "css/theme.css" in html, page
        assert 'media="(prefers-color-scheme: dark)"' in html, page
