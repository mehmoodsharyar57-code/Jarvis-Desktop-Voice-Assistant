"""
JARVIS AI — 59 KING Ultimate Platform foundation.
Safe-by-default services for feature registry, backups, rollback, plugin manifests,
test execution and provider configuration. External integrations require credentials
and explicit user approval; this module does not execute generated code in-process.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import time
import uuid
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


@dataclass
class Feature:
    feature_id: str
    name: str
    description: str
    status: str = "planned"
    version: str = "1.0.0"
    enabled: bool = False


class FeatureRegistry:
    """Persistent feature inventory; registration never overwrites existing IDs."""
    def __init__(self, data_dir: str | Path = "data/ultimate"):
        self.root = Path(data_dir)
        self.root.mkdir(parents=True, exist_ok=True)
        self.path = self.root / "features.json"
        self.features: dict[str, Feature] = {}
        self.load()

    def load(self) -> None:
        if self.path.exists():
            raw = json.loads(self.path.read_text(encoding="utf-8"))
            self.features = {k: Feature(**v) for k, v in raw.items()}

    def save(self) -> None:
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps({k: asdict(v) for k, v in self.features.items()},
                                  indent=2, ensure_ascii=False), encoding="utf-8")
        tmp.replace(self.path)

    def register(self, feature: Feature) -> None:
        if feature.feature_id in self.features:
            raise ValueError(f"Feature already exists: {feature.feature_id}")
        self.features[feature.feature_id] = feature
        self.save()

    def set_status(self, feature_id: str, status: str, enabled: bool | None = None) -> None:
        if status not in {"planned", "scaffolded", "configured", "tested", "ready", "failed"}:
            raise ValueError("Invalid feature status")
        item = self.features[feature_id]
        item.status = status
        if enabled is not None:
            item.enabled = enabled
        self.save()

    def summary(self) -> dict[str, int]:
        result: dict[str, int] = {}
        for item in self.features.values():
            result[item.status] = result.get(item.status, 0) + 1
        return result


class BackupManager:
    """Create timestamped backups and restore only explicitly selected snapshots."""
    def __init__(self, backup_dir: str | Path = "backups"):
        self.root = Path(backup_dir)
        self.root.mkdir(parents=True, exist_ok=True)

    def create(self, source: str | Path) -> Path:
        src = Path(source).resolve()
        if not src.exists():
            raise FileNotFoundError(src)
        target = self.root / f"backup-{time.strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:6]}"
        if src.is_dir():
            shutil.copytree(src, target)
        else:
            target.mkdir()
            shutil.copy2(src, target / src.name)
        manifest = {"source": str(src), "created": time.time(),
                    "sha256": self._hash_tree(target)}
        (target / "backup-manifest.json").write_text(
            json.dumps(manifest, indent=2), encoding="utf-8")
        return target

    @staticmethod
    def _hash_tree(path: Path) -> str:
        digest = hashlib.sha256()
        for file in sorted(p for p in path.rglob("*") if p.is_file()):
            if file.name == "backup-manifest.json":
                continue
            digest.update(str(file.relative_to(path)).encode())
            digest.update(file.read_bytes())
        return digest.hexdigest()

    def restore(self, snapshot: str | Path, destination: str | Path) -> None:
        snap, dest = Path(snapshot).resolve(), Path(destination).resolve()
        if not snap.is_dir() or not (snap / "backup-manifest.json").is_file():
            raise ValueError("Not a valid JARVIS backup snapshot")
        if dest.exists():
            raise FileExistsError("Destination exists; restore to a new folder first")
        shutil.copytree(snap, dest, ignore=shutil.ignore_patterns("backup-manifest.json"))


class TestRunner:
    """Run an explicit test command with timeout; never run generated code implicitly."""
    def run(self, command: list[str], cwd: str | Path, timeout: int = 120) -> dict[str, Any]:
        if not command or timeout < 1 or timeout > 900:
            raise ValueError("Invalid test command or timeout")
        completed = subprocess.run(command, cwd=str(Path(cwd).resolve()),
                                   capture_output=True, text=True, timeout=timeout,
                                   shell=False)
        return {"passed": completed.returncode == 0,
                "returncode": completed.returncode,
                "stdout": completed.stdout[-12000:],
                "stderr": completed.stderr[-12000:]}


class PluginManifestValidator:
    """Validate metadata only. Installing/running plugins is a separate consented action."""
    REQUIRED = {"id", "name", "version", "entrypoint", "permissions"}

    def validate(self, manifest: dict[str, Any]) -> list[str]:
        errors = [f"Missing field: {key}" for key in self.REQUIRED if key not in manifest]
        if "permissions" in manifest and not isinstance(manifest["permissions"], list):
            errors.append("permissions must be a list")
        if "entrypoint" in manifest and not isinstance(manifest["entrypoint"], str):
            errors.append("entrypoint must be a string")
        return errors


class AIProviderConfig:
    """Store provider endpoint/model labels; keep API secrets outside this file."""
    def __init__(self, data_dir: str | Path = "data/ultimate"):
        self.root = Path(data_dir)
        self.root.mkdir(parents=True, exist_ok=True)
        self.path = self.root / "providers.json"

    def save_provider(self, provider_id: str, model: str, enabled: bool = False) -> None:
        data = json.loads(self.path.read_text(encoding="utf-8")) if self.path.exists() else {}
        data[provider_id] = {"model": model, "enabled": bool(enabled),
                             "secret_ref": "configure-in-os-keyring"}
        self.path.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def list_providers(self) -> dict[str, Any]:
        return json.loads(self.path.read_text(encoding="utf-8")) if self.path.exists() else {}


def create_platform_services(data_dir: str | Path = "data/ultimate") -> dict[str, Any]:
    """Factory used by the desktop UI or command layer."""
    return {
        "features": FeatureRegistry(data_dir),
        "backups": BackupManager(),
        "tests": TestRunner(),
        "plugins": PluginManifestValidator(),
        "providers": AIProviderConfig(data_dir),
    }
