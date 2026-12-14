"""Text grid: token rhythm, inset codes, locked 34px large title."""

from fastapi.testclient import TestClient

from app import app

client = TestClient(app, client=("127.0.0.1", 50000))


def test_meta_and_section_rhythm():
    home_css = client.get("/css/home.css").text
    assert "p.recent-meta" in home_css
    pages_css = client.get("/css/pages.css").text
    assert "main > section:not([class])" in pages_css
    assert "#claim-block .pair-code" in pages_css


def test_large_title_locked():
    apple = client.get("/css/apple.css").text
    assert ".page-heading" in apple
    pages = client.get("/css/pages.css").text
    assert "clamp(40px, 13vw, 64px)" not in pages


def test_one_text_column():
    home = client.get("/css/home.css").text
    assert "section > .pill" in home
    apple = client.get("/css/apple.css").text
    assert "margin: 0 15px" in apple


def test_text_positions():
    apple = client.get("/css/apple.css").text
    assert "bottom: calc(96px + env(safe-area-inset-bottom))" in apple
    pages = client.get("/css/pages.css").text
    assert "margin-top: 48px" not in pages
    assert "font-size: 28px" in pages


def test_box_rows_aligned():
    home = client.get("/css/home.css").text
    assert ".recent-side" in home
    assert "min-width: 80px" in home
    assert "justify-content: flex-start" in home
    feed = client.get("/js/feed.js").text
    assert "recent-side" in feed
    assert "recent-side" in client.get("/js/mock.js").text
