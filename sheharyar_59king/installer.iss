[Setup]
AppId={{A6B81E0C-9F5E-4E76-9A3A-59A1A1E05959}
AppName=SHEHARYAR JARVIS AI - 59 KING Edition
AppVersion=0.1.0
DefaultDirName={autopf}\SHEHARYAR JARVIS AI 59 KING
DefaultGroupName=SHEHARYAR JARVIS AI - 59 KING Edition
OutputDir=..\dist
OutputBaseFilename=SHEHARYAR-JARVIS-AI-59-KING-Setup
SetupIconFile=
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Files]
Source: "..\dist\SHEHARYAR-JARVIS-AI-59-KING\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[Icons]
Name: "{group}\SHEHARYAR JARVIS AI - 59 KING Edition"; Filename: "{app}\SHEHARYAR-JARVIS-AI-59-KING.exe"
Name: "{autodesktop}\SHEHARYAR JARVIS AI - 59 KING Edition"; Filename: "{app}\SHEHARYAR-JARVIS-AI-59-KING.exe"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional icons:"
