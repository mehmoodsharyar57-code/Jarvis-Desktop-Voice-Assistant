# SHEHARYAR JARVIS AI — 59 KING Edition
## Mandatory product specification

This file is the authoritative scope for this build. The user is not asking for an existing 114-feature count to be repeated. The following requested capabilities must be implemented and tested as part of this new build.

### A. AI provider and plugin manager (mandatory)
- Startup provider selector: ChatGPT/OpenAI, Gemini, Groq, Claude/Anthropic, Ollama local, Nova and other custom providers.
- Add provider by selecting a built-in provider, entering its API key, or entering a compatible API endpoint URL and model name.
- Support custom plugin/connector registration with a name, endpoint/documentation URL, authentication method, and declared capabilities. A URL alone is not treated as a working AI integration; the app must validate supported API format and credentials.
- Per-provider connection test, status, model selection, default provider, fallback order, and error display.
- Never commit secrets. Store credentials in OS-protected credential storage where available; redact keys from logs.
- Ollama offline mode; online providers when internet and credentials are available.

### B. Conversation, voice, text and recording
- Text chat with conversation history and Urdu/English language handling.
- Voice input with microphone permission, listening indicator, speech-to-text, cancel/stop.
- JARVIS spoken responses with selectable voice, speed, volume, and a consistent JARVIS voice profile.
- Voice and text modes must both work.
- User-controlled audio recording with visible recording state, explicit start/stop, save location, and consent.
- Do not silently record microphone or system audio.

### C. Self-development (mandatory)
- Accept natural-language requests to add features, improve existing features, answer questions, diagnose faults, and propose updates.
- Generate code in an isolated staging/worktree, never overwrite working code directly.
- Create a full backup/restore point before applying changes.
- Run automated tests, static checks, and a smoke test; show a clear report.
- Show a diff and ask permission before installing or applying changes that affect system files, permissions, startup, security, or user data.
- Verified rollback to the last known-good build.
- No claim of autonomous self-upgrade until the build/test/apply/rollback pipeline actually succeeds.

### D. Browser automation
- Fill web forms; keyboard commands; read page text; scroll; back/forward; wait then continue; website screenshots; close selected background browser.
- Use an explicit browser session and visible permission/status. Do not bypass logins, CAPTCHAs, access controls, or site restrictions.

### E. Windows PC control (12 requested actions)
- Open programs and folders; screenshot; OCR; list running programs; type text; keyboard shortcuts; mouse click; mouse scroll; open Windows Settings; copy files; move files.
- Require confirmation for destructive, privileged, or irreversible actions. Restrict file operations to user-authorized paths.

### F. Personalization and interface
- Change theme, logo, animation, and full interface layout.
- Central circular red/orange reactor with waveform that responds to actual listening/thinking/speaking state and audio amplitude.
- Dark red/black futuristic dashboard based on the user's two visual references.
- Live CPU, RAM, GPU/VRAM when supported, disk, network throughput, and honest unavailable indicators.
- Daily activity log with timestamps, task outcomes, errors, and update history.

### G. Backup and security
- Automatic full backup; scheduled backup; verified rollback.
- Camera backup only after explicit camera permission and preview/confirmation.
- Voice authentication as an optional convenience factor, never the sole security control for sensitive operations.
- Granular permissions for microphone, camera, browser, screen, files, and system actions.

### H. Advanced tools
- AI App Builder; Windows EXE builder; portable ZIP builder; offline local AI; task scheduler; multitasking; smart notifications; clipboard manager; screen recording; natural-language AI file search.

### Acceptance criteria
A feature is only marked complete after implementation and a reproducible test. UI buttons or roadmap text do not count as implementation. Unsupported hardware/provider features must display unavailable with a reason, not fake values.
