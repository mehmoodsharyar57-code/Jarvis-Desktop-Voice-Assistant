"""Meshy image-to-3D API client.

Requires a Meshy API key supplied by the user at runtime. The client submits
an uploaded reference image as a data URI, polls the task, and downloads the
generated GLB. It does not claim success until a GLB file is saved.
"""
from __future__ import annotations

import base64
import json
import mimetypes
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any


class AvatarGenerationError(RuntimeError):
    pass


class MeshyClient:
    BASE_URL = "https://api.meshy.ai/openapi/v1"

    def __init__(self, api_key: str, timeout: float = 60.0) -> None:
        if not api_key.strip():
            raise ValueError("Meshy API key is required.")
        self.api_key = api_key.strip()
        self.timeout = timeout

    def _request(self, url: str, method: str = "GET",
                 payload: dict[str, Any] | None = None) -> dict[str, Any]:
        body = None if payload is None else json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            url, data=body, method=method,
            headers={"Authorization": "Bearer " + self.api_key,
                     "Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as response:
                data = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:1200]
            raise AvatarGenerationError(f"Meshy HTTP {exc.code}: {detail}") from exc
        except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError) as exc:
            raise AvatarGenerationError(f"Meshy request failed: {exc}") from exc
        if not isinstance(data, dict):
            raise AvatarGenerationError("Meshy returned an unexpected response.")
        return data

    @staticmethod
    def _image_data_uri(photo_path: str | Path) -> str:
        path = Path(photo_path).expanduser().resolve()
        if not path.is_file():
            raise AvatarGenerationError("Reference image was not found.")
        mime = mimetypes.guess_type(path.name)[0]
        if mime not in {"image/png", "image/jpeg", "image/webp"}:
            raise AvatarGenerationError("Use a PNG, JPEG, or WEBP reference image.")
        if path.stat().st_size > 20 * 1024 * 1024:
            raise AvatarGenerationError("Reference image exceeds 20 MB.")
        encoded = base64.b64encode(path.read_bytes()).decode("ascii")
        return f"data:{mime};base64,{encoded}"

    def create_task(self, photo_path: str | Path, *, enable_pbr: bool = True) -> str:
        result = self._request(
            self.BASE_URL + "/image-to-3d", "POST",
            {"image_url": self._image_data_uri(photo_path),
             "enable_pbr": enable_pbr},
        )
        task_id = result.get("result")
        if not isinstance(task_id, str) or not task_id:
            raise AvatarGenerationError("Meshy did not return a task ID.")
        return task_id

    def get_task(self, task_id: str) -> dict[str, Any]:
        if not task_id or "/" in task_id:
            raise ValueError("Invalid Meshy task ID.")
        return self._request(self.BASE_URL + "/image-to-3d/" + task_id)

    def wait_for_glb(self, task_id: str, output_path: str | Path,
                     *, poll_seconds: float = 8.0,
                     timeout_seconds: float = 900.0) -> Path:
        deadline = time.monotonic() + timeout_seconds
        while time.monotonic() < deadline:
            task = self.get_task(task_id)
            status = str(task.get("status", "")).upper()
            if status == "SUCCEEDED":
                model_urls = task.get("model_urls") or {}
                glb_url = model_urls.get("glb")
                if not isinstance(glb_url, str) or not glb_url.startswith("https://"):
                    raise AvatarGenerationError("Meshy task succeeded without a GLB URL.")
                destination = Path(output_path).expanduser().resolve()
                destination.parent.mkdir(parents=True, exist_ok=True)
                request = urllib.request.Request(glb_url, headers={"User-Agent": "59KING-JARVIS"})
                try:
                    with urllib.request.urlopen(request, timeout=self.timeout) as response:
                        content = response.read()
                except (urllib.error.URLError, TimeoutError, OSError) as exc:
                    raise AvatarGenerationError(f"Could not download generated GLB: {exc}") from exc
                if len(content) < 16 or content[:4] != b"glTF":
                    raise AvatarGenerationError("Downloaded model is not a valid GLB file.")
                destination.write_bytes(content)
                return destination
            if status in {"FAILED", "CANCELED", "CANCELLED"}:
                raise AvatarGenerationError(
                    str(task.get("task_error") or task.get("message") or
                        f"Meshy task ended with status {status}")
                )
            time.sleep(max(1.0, poll_seconds))
        raise AvatarGenerationError("Timed out waiting for Meshy 3D generation.")
