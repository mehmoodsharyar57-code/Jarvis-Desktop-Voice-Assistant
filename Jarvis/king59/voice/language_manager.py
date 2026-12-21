"""Language selection and speech routing helpers for JARVIS.

This module provides deterministic language preferences and locale mapping.
Speech recognition and speech synthesis engines consume the returned locale.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Language:
    code: str
    name: str
    speech_locale: str
    stt_hint: str


LANGUAGES = {
    "ur": Language("ur", "Urdu", "ur-PK", "ur"),
    "pa": Language("pa", "Punjabi", "pa-IN", "pa"),
    "en": Language("en", "English", "en-US", "en"),
    "hi": Language("hi", "Hindi", "hi-IN", "hi"),
    "ar": Language("ar", "Arabic", "ar-SA", "ar"),
    "fr": Language("fr", "French", "fr-FR", "fr"),
    "de": Language("de", "German", "de-DE", "de"),
    "es": Language("es", "Spanish", "es-ES", "es"),
    "tr": Language("tr", "Turkish", "tr-TR", "tr"),
}


def get_language(code: str) -> Language:
    """Return a supported language or raise a helpful ValueError."""
    key = (code or "").strip().lower().split("-")[0]
    try:
        return LANGUAGES[key]
    except KeyError as exc:
        raise ValueError(f"Unsupported language code: {code}") from exc


def choose_language(
    detected_code: str | None,
    preferred_code: str = "ur",
    auto_detect: bool = True,
) -> Language:
    """Choose detected language when enabled, otherwise the user's preference."""
    if auto_detect and detected_code:
        try:
            return get_language(detected_code)
        except ValueError:
            pass
    return get_language(preferred_code)


def speech_settings(code: str) -> dict[str, str]:
    """Return consistent locale hints for STT and TTS adapters."""
    language = get_language(code)
    return {
        "language": language.code,
        "name": language.name,
        "stt_language": language.stt_hint,
        "tts_locale": language.speech_locale,
    }


def supported_languages() -> list[dict[str, str]]:
    """Return a stable list suitable for a language selector in the UI."""
    return [
        {"code": item.code, "name": item.name, "locale": item.speech_locale}
        for item in LANGUAGES.values()
    ]
