"""ElevenLabs voice cloning and speech client with explicit consent gate."""
from __future__ import annotations

import json
import mimetypes
import urllib.error
import urllib.request
from pathlib import Path


class VoiceProviderError(RuntimeError):
    pass


class ElevenLabsClient:
    BASE_URL = "https://api.elevenlabs.io/v1"

    def __init__(self, api_key: str, timeout: float = 60.0) -> None:
        if not api_key.strip():
            raise ValueError("ElevenLabs API key is required.")
        self.api_key = api_key.strip()
        self.timeout = timeout

    def _call(self, url: str, method: str = "GET", body: bytes | None = None,
              content_type: str = "application/json") -> bytes:
        req = urllib.request.Request(
            url, data=body, method=method,
            headers={"xi-api-key": self.api_key, "Content-Type": content_type,
                     "Accept": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as response:
                return response.read()
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:1200]
            raise VoiceProviderError(f"ElevenLabs HTTP {exc.code}: {detail}") from exc
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            raise VoiceProviderError(f"ElevenLabs request failed: {exc}") from exc

    def clone_voice(self, name: str, audio_paths: list[str | Path], *,
                    speaker_authorized: bool,
                    consent_statement: str) -> str:
        """Create a voice clone only after the user confirms speaker authorization."""
        if not speaker_authorized or not consent_statement.strip():
            raise VoiceProviderError(
                "Voice cloning requires confirmation that the speaker owns the "
                "voice or explicitly authorized cloning."
            )
        if not name.strip() or not audio_paths:
            raise ValueError("A voice name and at least one reference audio file are required.")
        boundary = "----59KINGJARVISBOUNDARY7MA3"
        chunks: list[bytes] = []

        def field(key: str, value: str) -> None:
            chunks.extend([
                f"--{boundary}\r\n".encode(),
                f'Content-Disposition: form-data; name="{key}"\r\n\r\n'.encode(),
                value.encode("utf-8") + b"\r\n",
            ])

        field("name", name.strip())
        field("description", "User-authorized JARVIS voice profile")
        for index, audio_path in enumerate(audio_paths):
            path = Path(audio_path).expanduser().resolve()
            if not path.is_file():
                raise VoiceProviderError(f"Reference audio not found: {path.name}")
            if path.stat().st_size > 25 * 1024 * 1024:
                raise VoiceProviderError("Each reference audio file must be 25 MB or smaller.")
            mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
            chunks.extend([
                f"--{boundary}\r\n".encode(),
                (f'Content-Disposition: form-data; name="files"; filename="{path.name}"\r\n').encode(),
                f"Content-Type: {mime}\r\n\r\n".encode(),
                path.read_bytes() + b"\r\n",
            ])
        chunks.append(f"--{boundary}--\r\n".encode())
        raw = self._call(self.BASE_URL + "/voices/add", "POST",
                         b"".join(chunks), "multipart/form-data; boundary=" + boundary)
        try:
            result = json.loads(raw.decode("utf-8"))
            voice_id = result["voice_id"]
        except (json.JSONDecodeError, KeyError, TypeError) as exc:
            raise VoiceProviderError("Provider did not return a voice ID.") from exc
        if not isinstance(voice_id, str) or not voice_id:
            raise VoiceProviderError("Provider returned an invalid voice ID.")
        return voice_id

    def synthesize(self, voice_id: str, text: str, output_path: str | Path,
                   model_id: str = "eleven_multilingual_v2") -> Path:
        if not voice_id.strip() or not text.strip():
            raise ValueError("Voice ID and speech text are required.")
        payload = json.dumps({
            "text": text,
            "model_id": model_id,
            "voice_settings": {"stability": 0.5, "similarity_boost": 0.75},
        }).encode("utf-8")
        raw = self._call(
            self.BASE_URL + "/text-to-speech/" + voice_id,
            "POST", payload, "application/json",
        )
        if len(raw) < 128:
            raise VoiceProviderError("Provider returned an empty or invalid audio response.")
        destination = Path(output_path).expanduser().resolve()
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(raw)
        return destination
