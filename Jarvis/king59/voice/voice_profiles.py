"""Consent-gated voice profile records.

This module stores profile metadata only. It deliberately does not extract or
synthesize a person's voice from a reference recording. A real cloning provider
must be configured separately and must verify authorization before enrollment.
"""
from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class VoiceProfile:
    profile_id: str
    display_name: str
    provider: str
    provider_voice_id: str
    language: str
    consent_confirmed: bool
    consent_note: str


class VoiceProfileError(ValueError):
    """Raised when a voice profile is invalid or lacks authorization."""


class VoiceProfileStore:
    """Manage local metadata for user-owned or explicitly authorized voices."""

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def _load(self) -> dict[str, dict[str, Any]]:
        if not self.path.exists():
            return {}
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise VoiceProfileError("Voice profile file is unreadable.") from exc
        if not isinstance(data, dict):
            raise VoiceProfileError("Voice profile file has an invalid format.")
        return data

    def _save(self, data: dict[str, dict[str, Any]]) -> None:
        temporary = self.path.with_suffix(self.path.suffix + ".tmp")
        temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2),
                             encoding="utf-8")
        temporary.replace(self.path)

    def add(self, profile: VoiceProfile) -> None:
        if not profile.consent_confirmed:
            raise VoiceProfileError(
                "Voice enrollment requires confirmation that the speaker owns "
                "the voice or has explicitly authorized its use."
            )
        if not re.fullmatch(r"[A-Za-z0-9_-]{3,64}", profile.profile_id):
            raise VoiceProfileError("Profile ID must be 3-64 safe characters.")
        if not profile.display_name.strip() or not profile.provider.strip():
            raise VoiceProfileError("A display name and provider are required.")
        if not profile.provider_voice_id.strip():
            raise VoiceProfileError("A provider voice ID is required.")
        if not profile.consent_note.strip():
            raise VoiceProfileError("A consent record is required.")
        data = self._load()
        data[profile.profile_id] = asdict(profile)
        self._save(data)

    def list_profiles(self) -> list[VoiceProfile]:
        return [VoiceProfile(**item) for item in self._load().values()]

    def get(self, profile_id: str) -> VoiceProfile:
        try:
            return VoiceProfile(**self._load()[profile_id])
        except KeyError as exc:
            raise VoiceProfileError("Voice profile was not found.") from exc

    def remove(self, profile_id: str) -> bool:
        data = self._load()
        if profile_id not in data:
            return False
        del data[profile_id]
        self._save(data)
        return True
