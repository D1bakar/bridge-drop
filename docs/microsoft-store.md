# Shipping Bridge in the Microsoft Store

Route: **Win32 app (EXE installer)**. The Store accepts desktop installers, and
this keeps the whole product intact - Python server, browser UI and all - with
no Python install needed by the user.

## What is already prepared here

| File | Purpose |
|---|---|
| `launcher.py` | Entry point: picks a free port, points the backend at the bundled UI and `%LOCALAPPDATA%\Bridge`, opens the browser, runs the server |
| `packaging/windows/bridge.spec` | PyInstaller one-file build (backend + web shell + icon) |
| `packaging/windows/bridge.iss` | Inno Setup installer (`BridgeSetup.exe`) |
| `packaging/windows/build-exe.ps1` | One command to build both on Windows |
| `packaging/store/listing.md` | Store listing copy ready to paste |
| `PRIVACY.md` | Privacy policy (the Store requires a URL to one) |

## What only you can do

These need your Microsoft account and a Windows machine - I cannot do them
from this Linux session:

1. **A Windows build machine.** Build and smoke-test `BridgeSetup.exe` there.
2. **Microsoft account + Partner Center developer account.** An individual
   account has a one-time registration fee (currently around US$19). Enroll at
   https://partner.microsoft.com/dashboard.
3. **Code signing (recommended).** The Store will deliver your installer, but
   SmartScreen on a fresh download warns about unsigned exes. A code-signing
   certificate (or Azure Trusted Signing) removes that warning.
4. **Submission and agreements.** Only the account owner can accept the
   Store's terms and click Submit.

## 1. Build the installer (Windows)

```powershell
git clone https://github.com/D1bakar/bridge-drop
cd bridge-drop
powershell -ExecutionPolicy Bypass -File packaging\windows\build-exe.ps1
```

Outputs:

- `dist\Bridge.exe` - the app (double-click to test it)
- `dist\BridgeSetup.exe` - what you upload to the Store

Test on a clean Windows VM or another PC: install, launch, open
`http://127.0.0.1:8000/`, pair a phone on the same Wi-Fi, send a file.

## 2. Create the Store app in Partner Center

1. **Apps and games → New product → App** (Win32 app submission).
2. Reserve the name **Bridge** (or a variant if taken).
3. Fill the submission:

| Field | Value |
|---|---|
| Pricing | Free |
| Category | Utilities & tools → File management |
| Package | Upload `dist\BridgeSetup.exe` |
| Privacy policy URL | A public URL to `PRIVACY.md` (GitHub Pages or the raw GitHub URL) |
| Support | https://github.com/D1bakar/bridge-drop/issues |
| Age rating | IARC questionnaire - no user-generated public content, no ads, no purchases |
| Screenshots | At least one 1366×768+ PNG/JPG of the real UI (Home, Send, History, Pair) |
| Store logo | 300×300 PNG |

4. Paste the listing copy from `packaging/store/listing.md`.
5. Submit for certification. Typical review is a few days; the Store emails
   you with any certification report.

## 3. Updates

Bump `VERSION`, rebuild, and upload a new installer in Partner Center. Store
users get the update through the Store; direct users reinstall.

## Notes and gotchas

- **Keep `console=True` for now.** The launcher prints the URLs and keeps the
  server alive; a windowed exe with no tray icon would be impossible to stop.
  A tray mode is a follow-up (pystray) - worth doing before a public launch.
- The app listens on all interfaces so the phone can reach it; Windows Firewall
  prompts once on first run. Users must allow it on a Private network.
- The Store certification kit will flag crashes. The app is plain Python, so
  test the frozen exe thoroughly: a missing hidden import shows up only there.
- The Vercel demo is unrelated to this package - do not submit the demo as the
  app.
