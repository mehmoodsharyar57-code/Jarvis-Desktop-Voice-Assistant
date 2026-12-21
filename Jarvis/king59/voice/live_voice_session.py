"""Continuous microphone conversation using configured AI chat + the selected JARVIS voice.

This is a turn-based live session: it keeps listening between turns, routes each
utterance to the selected AI provider, and speaks the reply with ElevenLabs.
It is not the providers' native low-latency Realtime/WebSocket protocol.
"""
from __future__ import annotations

import tempfile
import threading
import time
from pathlib import Path
from typing import Callable

from ..core.model_router import ModelRouter, ProviderConfig
from .elevenlabs_client import ElevenLabsClient


PROVIDER_ALIASES = {
    "openai / chatgpt": "openai",
    "chatgpt": "openai",
    "openai": "openai",
    "google gemini": "gemini",
    "gemini": "gemini",
    "grok": "grok",
    "claude ai": "claude",
    "claude": "claude",
    "deepseek": "deepseek",
}


class LiveVoiceSession:
    """Background microphone loop with interruptible JARVIS speech playback."""

    def __init__(
        self,
        *,
        provider: str,
        model: str,
        api_key: str,
        base_url: str,
        voice_api_key: str,
        voice_id: str,
        language: str = "ur-PK",
        on_status: Callable[[str], None] | None = None,
        on_text: Callable[[str, str], None] | None = None,
    ) -> None:
        self.provider_name = PROVIDER_ALIASES.get(provider.strip().lower(), provider.strip().lower())
        self.model = model.strip()
        self.api_key = api_key.strip()
        self.base_url = base_url.strip()
        self.voice_api_key = voice_api_key.strip()
        self.voice_id = voice_id.strip()
        self.language = language
        self.on_status = on_status or (lambda _message: None)
        self.on_text = on_text or (lambda _heard, _reply: None)
        self._stop = threading.Event()
        self._lock = threading.RLock()
        self._listener = None
        self._recognizer = None
        self._microphone = None
        self._worker: threading.Thread | None = None
        self._router = None
        self._history: list[dict[str, str]] = []
        self._pygame = None
        self._temp_audio: Path | None = None

    def _notify(self, message: str) -> None:
        try:
            self.on_status(message)
        except Exception:
            pass

    def start(self) -> None:
        if self._worker and self._worker.is_alive():
            return
        if not self.api_key or not self.model:
            raise ValueError("پہلے AI provider کی API key اور model درج کریں۔")
        if not self.voice_api_key or not self.voice_id:
            raise ValueError("JARVIS کی منتخب ElevenLabs voice key اور Voice ID درکار ہیں۔")
        try:
            import speech_recognition as sr
            import pygame
        except ImportError as exc:
            raise RuntimeError("Live Voice کے لیے SpeechRecognition اور pygame انسٹال کریں۔") from exc

        config = ProviderConfig(
            name=self.provider_name, model=self.model, api_key=self.api_key,
            base_url=self.base_url, enabled=True, timeout=50.0,
        )
        self._router = ModelRouter([config])
        self._recognizer = sr.Recognizer()
        self._microphone = sr.Microphone()
        self._pygame = pygame
        pygame.mixer.init()
        self._stop.clear()
        self._worker = threading.Thread(target=self._listen_loop, daemon=True)
        self._worker.start()
        self._notify("لائیو گفتگو شروع ہو گئی ہے۔ جاروِس سن رہا ہے۔")

    def _listen_loop(self) -> None:
        try:
            with self._microphone as source:
                self._recognizer.adjust_for_ambient_noise(source, duration=0.5)
            while not self._stop.is_set():
                self._notify("سن رہا ہوں…")
                try:
                    with self._microphone as source:
                        audio = self._recognizer.listen(source, timeout=2, phrase_time_limit=12)
                    if self._stop.is_set():
                        break
                    heard = self._recognizer.recognize_google(audio, language=self.language).strip()
                    if heard:
                        self._handle_utterance(heard)
                except Exception as exc:
                    name = type(exc).__name__
                    if name not in ("WaitTimeoutError", "UnknownValueError"):
                        self._notify("مائیک/آواز کا مسئلہ: " + str(exc))
        except Exception as exc:
            self._notify("مائیک شروع نہیں ہوا: " + str(exc))
        finally:
            self._notify("لائیو گفتگو بند ہے۔")

    def _handle_utterance(self, heard: str) -> None:
        if self._stop.is_set():
            return
        self._notify("آپ کی بات سمجھ رہا ہوں…")
        try:
            result = self._router.chat(heard, self._history[-12:], allow_offline=False)
            reply = result.text
            self._history.extend([
                {"role": "user", "content": heard},
                {"role": "assistant", "content": reply},
            ])
            self.on_text(heard, reply)
            if not self._stop.is_set():
                self._speak(reply)
        except Exception as exc:
            self._notify("AI گفتگو میں مسئلہ: " + str(exc))

    def _speak(self, text: str) -> None:
        from .elevenlabs_client import ElevenLabsClient
        self._notify("جاروِس جواب دے رہا ہے…")
        try:
            with tempfile.NamedTemporaryFile(prefix="jarvis-live-", suffix=".mp3", delete=False) as temp:
                self._temp_audio = Path(temp.name)
            ElevenLabsClient(self.voice_api_key).synthesize(
                self.voice_id, text, self._temp_audio
            )
            if self._stop.is_set():
                return
            self._pygame.mixer.music.load(str(self._temp_audio))
            self._pygame.mixer.music.play()
            while self._pygame.mixer.music.get_busy() and not self._stop.wait(0.08):
                pass
            if self._stop.is_set():
                self._pygame.mixer.music.stop()
        finally:
            if self._temp_audio:
                try:
                    self._temp_audio.unlink(missing_ok=True)
                except OSError:
                    pass
                self._temp_audio = None

    def stop(self) -> None:
        self._stop.set()
        try:
            if self._pygame:
                self._pygame.mixer.music.stop()
        except Exception:
            pass
        self._notify("گفتگو روک دی گئی ہے۔")
