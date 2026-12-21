# 59 KING Avatar and Voice Studio

The main JARVIS window now exposes **Avatar & Voice Studio**.

- Photo-to-3D generation uses the Meshy image-to-3D API and saves a validated GLB.
- Authorized reference-audio voice enrollment uses ElevenLabs and requires an explicit UI confirmation.
- Speech synthesis can generate audio from the selected voice ID.
- Provider API keys are entered into the studio at runtime and are not written to the repository.

The generated GLB and MP3 are saved under the current Windows user's
`%APPDATA%/SheharyarJarvis` directory.

This integration does not yet implement a real-time 3D renderer, rigging,
viseme/lip-sync animation, always-on live voice conversation, or a transparent
floating desktop character. Those features must not be described as complete.
