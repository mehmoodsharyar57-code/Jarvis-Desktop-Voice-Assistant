# 59 KING Avatar, Voice, Live Conversation and GitHub Status

## Implemented in this branch
- Photo selection and Meshy image-to-3D task submission.
- GLB download and validation, plus local avatar profile storage.
- User-authorized ElevenLabs voice enrollment and speech synthesis.
- A separate Panda3D floating/topmost GLB viewer entry point.
- Embedded GLB animation clips are played when the imported model contains them.
- A continuous microphone listening loop that routes recognized turns to the selected OpenAI/Gemini/Grok-compatible provider and speaks responses with the selected ElevenLabs voice.
- A GitHub REST client for token-based account connection and repository listing.
- Studio UI controls for photo-to-GLB, voice enrollment, live voice start/stop, opening the GLB viewer, and testing GitHub connection.

## Important limitations (not complete)
- The current live voice loop is continuous turn-taking (speech recognition -> AI chat completion -> ElevenLabs TTS). It is not native low-latency full-duplex Gemini Live / OpenAI Realtime / xAI Realtime streaming, and stop/interrupt is currently provided by the UI stop control.
- A generated GLB is not guaranteed to contain a skeleton or animation clips. The viewer plays embedded clips when present, but this code does not auto-rig static Meshy GLBs.
- Procedural face/eye/head/hand/leg animation, viseme-driven lip sync, speech waveform sync, and robust drag/resize controls are not yet implemented.
- The floating viewer is an undecorated always-on-top Panda3D window; desktop drag/resize and transparent cutout behavior still need implementation and Windows runtime verification.
- GitHub connection requires the user's own token. The client currently tests the account and lists repositories; repository code write/commit operations are not exposed in the Studio UI yet.
- Meshy, ElevenLabs, and cloud AI providers require user-supplied API credentials and may incur provider charges.

Do not describe the remaining items above as complete until implemented and tested.
