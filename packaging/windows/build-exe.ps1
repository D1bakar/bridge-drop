# Build the Windows exe + installer for the Microsoft Store (Win32) submission.
# Run on Windows from anywhere:
#   powershell -ExecutionPolicy Bypass -File packaging\windows\build-exe.ps1
#   powershell -File packaging\windows\build-exe.ps1 -SkipInstaller

param([switch]$SkipInstaller)

$ErrorActionPreference = "Stop"
Set-Location (Resolve-Path "$PSScriptRoot\..\..")

$Version = (Get-Content VERSION -Raw).Trim()
Write-Host "Bridge $Version - Windows build"

if (-not (Test-Path .venv-win)) {
  python -m venv .venv-win
}
& .venv-win\Scripts\python -m pip install --quiet --upgrade pip
& .venv-win\Scripts\pip install --quiet -r backend\requirements.txt pyinstaller

& .venv-win\Scripts\pyinstaller packaging\windows\bridge.spec --noconfirm --clean
if ($LASTEXITCODE -ne 0) { throw "PyInstaller failed" }
Write-Host "Exe: dist\Bridge.exe"

if ($SkipInstaller) { return }

$iscc = "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe"
if (-not (Test-Path $iscc)) {
  throw "Inno Setup 6 not found. Install it from https://jrsoftware.org/isdl.php or pass -SkipInstaller."
}
& $iscc "/DAppVersion=$Version" packaging\windows\bridge.iss
if ($LASTEXITCODE -ne 0) { throw "Inno Setup failed" }
Write-Host "Installer: dist\BridgeSetup.exe - upload this in Partner Center."
