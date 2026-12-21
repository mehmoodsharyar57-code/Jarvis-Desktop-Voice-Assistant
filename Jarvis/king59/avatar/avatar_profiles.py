"""Avatar source catalog and safe image import validation."""
from __future__ import annotations

import json
import mimetypes
import re
from dataclasses import asdict, dataclass
from pathlib import Path


SUPPORTED_IMAGE_TYPES = {".png", ".jpg", ".jpeg", ".webp"}
MAX_IMAGE_BYTES = 20 * 1024 * 1024


@dataclass(frozen=True)
class AvatarProfile:
    avatar_id: str
    display_name: str
    source_image: str
    model_path: str = ""
    generation_method: str = "pending"


class AvatarProfileError(ValueError):
    """Raised for invalid avatar imports or profile data."""


class AvatarLibrary:
    """Maintain named avatar profiles without pretending to generate 3D assets."""

    def __init__(self, root: str | Path) -> None:
        self.root = Path(root)
        self.images = self.root / "images"
        self.models = self.root / "models"
        self.index = self.root / "avatars.json"
        self.images.mkdir(parents=True, exist_ok=True)
        self.models.mkdir(parents=True, exist_ok=True)

    def import_photo(self, photo_path: str | Path, avatar_id: str,
                     display_name: str) -> AvatarProfile:
        source = Path(photo_path).expanduser().resolve()
        if not source.is_file():
            raise AvatarProfileError("Selected photo does not exist.")
        if source.suffix.lower() not in SUPPORTED_IMAGE_TYPES:
            raise AvatarProfileError("Use PNG, JPG, JPEG, or WEBP images.")
        if source.stat().st_size > MAX_IMAGE_BYTES:
            raise AvatarProfileError("Image exceeds the 20 MB import limit.")
        if not re.fullmatch(r"[A-Za-z0-9_-]{3,64}", avatar_id):
            raise AvatarProfileError("Avatar ID must be 3-64 safe characters.")
        if not display_name.strip():
            raise AvatarProfileError("Avatar name is required.")
        target = self.images / f"{avatar_id}{source.suffix.lower()}"
        target.write_bytes(source.read_bytes())
        profile = AvatarProfile(avatar_id, display_name.strip(), str(target))
        data = self._load()
        data[avatar_id] = asdict(profile)
        self._save(data)
        return profile

    def _load(self) -> dict:
        if not self.index.exists():
            return {}
        try:
            data = json.loads(self.index.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise AvatarProfileError("Avatar index is unreadable.") from exc
        if not isinstance(data, dict):
            raise AvatarProfileError("Avatar index has an invalid format.")
        return data

    def _save(self, data: dict) -> None:
        temp = self.index.with_suffix(".json.tmp")
        temp.write_text(json.dumps(data, ensure_ascii=False, indent=2),
                        encoding="utf-8")
        temp.replace(self.index)

    def list_profiles(self) -> list[AvatarProfile]:
        return [AvatarProfile(**item) for item in self._load().values()]

    def get(self, avatar_id: str) -> AvatarProfile:
        try:
            return AvatarProfile(**self._load()[avatar_id])
        except KeyError as exc:
            raise AvatarProfileError("Avatar profile was not found.") from exc
