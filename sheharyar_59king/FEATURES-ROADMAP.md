# SHEHARYAR JARVIS AI — 59 KING Edition

## Build baseline
This is a new isolated build line. It does not overwrite the upstream `main` branch.

## Requested feature groups
- Browser automation: forms, keyboard input, page text extraction, scroll, back/forward, waits, screenshots, background browser lifecycle.
- Windows control: launch apps/folders, screenshots, OCR, process listing, text entry, keyboard shortcuts, mouse click/scroll, Settings, copy/move files.
- Customization: themes, logo, animations, full dashboard settings.
- Safety: automatic and scheduled backups, verified rollback, permission-gated camera backup, voice authentication and permission controls.
- Advanced tools: app builder, EXE builder, portable ZIP builder, offline local AI, scheduler, multitasking, notifications, clipboard, screen recording, natural-language file search.
- Self-development: propose new features, generate changes in a staging area, run tests, create backup/rollback point, request approval before applying privileged or destructive changes.
- AI provider manager: OpenAI/ChatGPT, Gemini, Groq, Anthropic/Claude, Ollama local, Nova/custom OpenAI-compatible endpoints, and plugin connectors where credentials and supported APIs exist.
- Reactor UI: central animated red/orange circular reactor with voice-reactive waveform; dark red Iron-Man-inspired control dashboard.
- Live monitoring and daily activity history.

## Safety and implementation notes
- API keys must be stored locally and never committed to Git.
- Camera, microphone, screen recording, file writes, shutdown/restart, and self-modifying code require explicit user permission.
- The app must not claim a provider or hardware sensor is connected unless a real adapter reports success.
- Offline mode depends on a locally installed Ollama model and available system resources.
- GPU/VRAM readings are hardware/driver dependent and may be unavailable on some PCs.

## Status
The first desktop shell and reactor visualization are committed in this branch. The provider controls, system metrics, automation adapters, tests, and packaging are staged for subsequent implementation. This is not yet the completed 114-function release.
