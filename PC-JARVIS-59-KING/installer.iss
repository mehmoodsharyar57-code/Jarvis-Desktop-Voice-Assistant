[Setup]
AppId={{E27D0E7A-9C82-4D6A-A9B7-59KINGJARVIS0001}
AppName=SHEHARYAR JARVIS AI - 59 KING Edition
AppVersion=1.0.0
DefaultDirName={autopf}\SHEHARYAR JARVIS AI 59 KING
DefaultGroupName=SHEHARYAR JARVIS AI
OutputDir=release
OutputBaseFilename=SHEHARYAR-JARVIS-AI-59-KING-Setup
Compression=lzma
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64

[Files]
Source: "dist\SHEHARYAR-JARVIS-AI-59-KING.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\SHEHARYAR JARVIS AI"; Filename: "{app}\SHEHARYAR-JARVIS-AI-59-KING.exe"
Name: "{autodesktop}\SHEHARYAR JARVIS AI"; Filename: "{app}\SHEHARYAR-JARVIS-AI-59-KING.exe"

[Run]
Filename: "{app}\SHEHARYAR-JARVIS-AI-59-KING.exe"; Description: "Launch JARVIS"; Flags: postinstall nowait skipifsilent
