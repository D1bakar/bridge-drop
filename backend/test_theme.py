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


def test_dark_mode_repaints_hardcoded_light_surfaces():
    # apple.css/home.css hardcode light surfaces (#f4f4f4 cards, light glass
    # dock, light text halo). Dark must override them or text disappears.
    css = client.get("/css/theme.css").text
    assert "#302e2c" in css
    assert "rgba(38, 37, 35, var(--glass-alpha))" in css
    assert "rgba(38, 37, 35, 0.8)" in css  # inverted tab label halo
    assert "rgba(0, 0, 0, 0.45)" in css  # inverted body sheen


def test_every_page_loads_theme_and_dark_chrome():
    for page in ("/", "/send.html", "/history.html", "/pair.html", "/settings.html"):
        html = client.get(page).text
        assert "css/theme.css" in html, page
        assert 'media="(prefers-color-scheme: dark)"' in html, page
