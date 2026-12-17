[Setup]
AppId={{B7D79A53-59A1-4E8A-9B35-59A1C0A05959}
AppName=SHEHARYAR JARVIS AI - 59 KING Edition
AppVersion=1.1.0
AppPublisher=59 KING
DefaultDirName={autopf}\SHEHARYAR JARVIS AI - 59 KING Edition
DefaultGroupName=SHEHARYAR JARVIS AI - 59 KING Edition
OutputDir=..\release
OutputBaseFilename=SHEHARYAR-JARVIS-AI-59-KING-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64
UninstallDisplayIcon={app}\SHEHARYAR-JARVIS-AI-59-KING.exe

[Files]
Source: "..\dist\SHEHARYAR-JARVIS-AI-59-KING.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\SHEHARYAR JARVIS AI - 59 KING Edition"; Filename: "{app}\SHEHARYAR-JARVIS-AI-59-KING.exe"
Name: "{autodesktop}\SHEHARYAR JARVIS AI - 59 KING Edition"; Filename: "{app}\SHEHARYAR-JARVIS-AI-59-KING.exe"

[Run]
Filename: "{app}\SHEHARYAR-JARVIS-AI-59-KING.exe"; Description: "Launch SHEHARYAR JARVIS AI"; Flags: postinstall nowait skipifsilent
