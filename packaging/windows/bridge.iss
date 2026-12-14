; Inno Setup script for the Bridge installer uploaded to Partner Center.
; Build:  ISCC.exe /DAppVersion=<version> packaging\windows\bridge.iss
; Needs:  dist\Bridge.exe from packaging\windows\bridge.spec

#ifndef AppVersion
  #define AppVersion "0.1.0"
#endif

[Setup]
AppId={{7E9C2F4A-6B3D-4C8E-9F21-2A1B3C4D5E6F}
AppName=Bridge
AppVersion={#AppVersion}
AppPublisher=Bridge
DefaultDirName={autopf}\Bridge
DefaultGroupName=Bridge
UninstallDisplayIcon={app}\Bridge.exe
OutputDir=..\..\dist
OutputBaseFilename=BridgeSetup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
PrivilegesRequired=lowest
DisableProgramGroupPage=yes

[Files]
Source: "..\..\dist\Bridge.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\Bridge"; Filename: "{app}\Bridge.exe"
Name: "{autodesktop}\Bridge"; Filename: "{app}\Bridge.exe"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; Flags: unchecked

[Run]
Filename: "{app}\Bridge.exe"; Description: "Start Bridge"; Flags: nowait postinstall skipifsilent
