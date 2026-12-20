# SHEHARYAR JARVIS AI — 59 KING Edition (Windows PC)

A native Windows desktop assistant, not a mobile app. Built with Python and Tkinter.

## Current implemented prototype
- Desktop dashboard and command console
- Typed commands to open files/folders and common Windows applications
- Optional speech input and spoken replies (microphone/audio dependencies required)
- English/Urdu command phrases for common local actions
- System health and network status
- Battery and Wi-Fi status
- Screenshot capture
- Voice/command history stored in the user's AppData folder
- Smart ZIP backup of a selected folder
- Duplicate file scan (read-only; never deletes files)
- AI provider/model/base-URL settings using an OpenAI-compatible chat-completions endpoint
- Offline local command handling when no AI key is configured
- Self-development safety: review-first proposals; no silent self-modifying code

## Run from source
1. Install Python 3.11 on Windows 10/11.
2. Open this folder in PowerShell.
3. Run: `python -m pip install -r requirements.txt`
4. Run: `python main.py`

If microphone support fails, install a compatible PyAudio wheel for your Python version. Text commands remain available.

## Build
Run `build_windows.ps1` or use the GitHub Actions workflow. The workflow publishes:
- Installer EXE
- Portable ZIP (unzip and run; no installation)
- Standalone EXE artifact

## Safety
JARVIS does not silently delete files, change security settings, or execute arbitrary AI-generated code. Sensitive actions must require explicit confirmation. API keys are stored in the current Windows user's AppData settings file; use a dedicated key and never publish it.

## Feature count
This repository contains a growing feature catalogue. A feature is counted as implemented only after its code path and Windows build are tested; planned entries are labelled separately.
