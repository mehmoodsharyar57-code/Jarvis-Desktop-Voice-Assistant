#define AppName "SHEHARYAR IDM - 59 KING Edition"
#define AppVersion "0.1.0"
#define AppExe "SHEHARYAR-IDM-59-KING.exe"

[Setup]
AppId={{6D1B7C80-4D82-4C4A-9A77-59A1D00D5910}
AppName={#AppName}
AppVersion={#AppVersion}
DefaultDirName={autopf}\SHEHARYAR IDM 59 KING
DefaultGroupName={#AppName}
OutputDir=..\..\..\release
OutputBaseFilename=SHEHARYAR-IDM-59-KING-Setup
Compression=lzma
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
UninstallDisplayIcon={app}\{#AppExe}

[Files]
Source: "dist\{#AppExe}"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\SHEHARYAR IDM 59 KING"; Filename: "{app}\{#AppExe}"
Name: "{autodesktop}\SHEHARYAR IDM 59 KING"; Filename: "{app}\{#AppExe}"

[Run]
Filename: "{app}\{#AppExe}"; Description: "Launch SHEHARYAR IDM"; Flags: postinstall nowait skipifsilent
