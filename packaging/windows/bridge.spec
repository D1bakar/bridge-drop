# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for the Windows Bridge exe (Microsoft Store Win32 app).

Build from the repo root on Windows:

    .venv-win\\Scripts\\pyinstaller packaging\\windows\\bridge.spec --noconfirm

The exe bundles the FastAPI backend and the browser shell; launcher.py points
BRIDGE_WEB_ROOT at the bundled web/ folder and keeps user data in
%LOCALAPPDATA%\\Bridge instead of the read-only bundle.
"""

from pathlib import Path

ROOT = Path(SPECPATH).resolve().parent.parent

WEB_FILES = []
for name in ("index.html", "send.html", "history.html", "pair.html",
             "settings.html", "manifest.webmanifest", "sw.js"):
    WEB_FILES.append((str(ROOT / name), "web"))
for folder in ("css", "js", "icons"):
    for f in (ROOT / folder).rglob("*"):
        if f.is_file():
            WEB_FILES.append((str(f), f"web/{f.relative_to(ROOT).parent.as_posix()}"))

a = Analysis(
    [str(ROOT / "launcher.py")],
    pathex=[str(ROOT / "backend")],
    binaries=[],
    datas=WEB_FILES,
    hiddenimports=["app", "db"],
    hookspath=[],
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="Bridge",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
    icon=str(ROOT / "icons" / "bridge.ico"),
)
