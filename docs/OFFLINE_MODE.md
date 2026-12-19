# 59 KING JARVIS — Offline Mode

Offline chat is implemented through a local Ollama service. JARVIS sends prompts
to `http://127.0.0.1:11434`; it does not send these offline-mode messages to a
cloud AI provider.

## Set up local chat

1. Install Ollama for Windows from the official Ollama website while online.
2. Open Command Prompt and download a small model once:
   `ollama pull qwen2.5:0.5b`
3. Start Ollama (the Windows app normally runs its local service automatically).
4. Open JARVIS → Advanced Features → Offline Mode.
5. Send a message in the JARVIS command box. Offline mode uses the local model
   `qwen2.5:0.5b` by default.

The first model download needs internet. After it is downloaded, local chat can
run without internet. On a 6 GB RAM PC, use a small quantized model; responses
may be slow. The Ollama app/service and model are separate from the JARVIS EXE.

## Offline voice input

Offline voice input uses Vosk and a local speech model. Install dependencies
from `requirements-jarvis.txt`, download a Vosk speech model while online, and
select its extracted folder the first time you press Voice while Offline Mode
is ON. The selected folder path is saved in JARVIS settings. Vosk model language
and accuracy depend on the model you download; choose one that supports the
language you speak. JARVIS voice output uses the installed Windows speech voice
through pyttsx3.

## Limits

- This is local-model chat, not an offline copy of ChatGPT/GPT-6.
- No internet search, cloud plugins, online updates, or online AI providers work
  while disconnected.
- The local AI does not automatically get unrestricted control of Windows.
- Ollama and its model are not bundled into the portable JARVIS package.
