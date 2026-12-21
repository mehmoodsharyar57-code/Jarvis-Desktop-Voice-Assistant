"""End-to-end photo import and image-to-3D generation orchestration."""
from __future__ import annotations

from pathlib import Path

from .avatar_profiles import AvatarLibrary, AvatarProfile, AvatarProfileError
from .meshy_client import MeshyClient


class AvatarPipeline:
    def __init__(self, library: AvatarLibrary, client: MeshyClient) -> None:
        self.library = library
        self.client = client

    def generate_avatar_from_photo(
        self, photo_path: str | Path, avatar_id: str, display_name: str,
        *, poll_seconds: float = 8.0, timeout_seconds: float = 900.0,
    ) -> AvatarProfile:
        imported = self.library.import_photo(photo_path, avatar_id, display_name)
        task_id = self.client.create_task(imported.source_image)
        model_path = self.client.wait_for_glb(
            task_id, self.library.models / f"{avatar_id}.glb",
            poll_seconds=poll_seconds, timeout_seconds=timeout_seconds,
        )
        updated = AvatarProfile(
            avatar_id=imported.avatar_id,
            display_name=imported.display_name,
            source_image=imported.source_image,
            model_path=str(model_path),
            generation_method="meshy-image-to-3d",
        )
        data = self.library._load()
        data[avatar_id] = {
            "avatar_id": updated.avatar_id,
            "display_name": updated.display_name,
            "source_image": updated.source_image,
            "model_path": updated.model_path,
            "generation_method": updated.generation_method,
        }
        self.library._save(data)
        return updated
