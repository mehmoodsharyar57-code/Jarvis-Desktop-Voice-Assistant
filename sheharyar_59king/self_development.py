"""Approval-gated self-development for SHEHARYAR JARVIS AI — 59 KING Edition.

JARVIS may prepare an update proposal, run validation, and apply it only after
explicit user approval. It never edits the running source tree directly, never
executes arbitrary generated code, and keeps a hashed backup before applying.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Iterable, Optional


@dataclass
class UpdateProposal:
    proposal_id: str
    title: str
    description: str
    patch_file: str
    created_at: float
    status: str = "awaiting_approval"


class SelfDevelopment:
    def __init__(self, project_root: str | Path, data_dir: str | Path = "data/self_development"):
        self.root = Path(project_root).resolve()
        self.data = Path(data_dir).resolve()
        self.proposals = self.data / "proposals"
        self.backups = self.data / "backups"
        self.proposals.mkdir(parents=True, exist_ok=True)
        self.backups.mkdir(parents=True, exist_ok=True)

    def _safe_target(self, relative: str) -> Path:
        target = (self.root / relative).resolve()
        if self.root not in target.parents and target != self.root:
            raise ValueError("Project path is outside the JARVIS directory")
        if target.suffix.lower() not in {".py", ".json", ".md", ".txt", ".yml", ".yaml", ".toml"}:
            raise ValueError("This update manager does not modify this file type")
        return target

    def prepare_file_update(self, relative_path: str, new_content: str,
                            title: str, description: str) -> UpdateProposal:
        target = self._safe_target(relative_path)
        if not target.is_file():
            raise FileNotFoundError(relative_path)
        proposal_id = f"update-{int(time.time())}-{hashlib.sha256(new_content.encode()).hexdigest()[:8]}"
        patch = self.proposals / f"{proposal_id}.json"
        payload = {
            "target": relative_path,
            "original_sha256": self._hash(target),
            "new_content": new_content,
            "title": title,
            "description": description,
        }
        patch.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        return UpdateProposal(proposal_id, title, description, str(patch), time.time())

    @staticmethod
    def _hash(path: Path) -> str:
        h = hashlib.sha256()
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                h.update(chunk)
        return h.hexdigest()

    def inspect(self, proposal_id: str) -> dict:
        path = self.proposals / f"{proposal_id}.json"
        if not path.is_file():
            raise FileNotFoundError(proposal_id)
        payload = json.loads(path.read_text(encoding="utf-8"))
        target = self._safe_target(payload["target"])
        old = target.read_text(encoding="utf-8")
        new = payload["new_content"]
        return {
            "proposal_id": proposal_id,
            "target": payload["target"],
            "title": payload["title"],
            "description": payload["description"],
            "old_lines": len(old.splitlines()),
            "new_lines": len(new.splitlines()),
            "diff_preview": self._make_diff(old, new),
            "requires_user_approval": True,
        }

    @staticmethod
    def _make_diff(old: str, new: str) -> str:
        import difflib
        return "".join(difflib.unified_diff(
            old.splitlines(True), new.splitlines(True),
            fromfile="current", tofile="proposed", n=3
        ))[:30000]

    def validate(self, proposal_id: str) -> tuple[bool, str]:
        payload = self._load(proposal_id)
        target = self._safe_target(payload["target"])
        if target.suffix == ".py":
            with tempfile.NamedTemporaryFile("w", suffix=".py", encoding="utf-8", delete=False) as f:
                f.write(payload["new_content"])
                temp_path = Path(f.name)
            try:
                check = subprocess.run(
                    [sys.executable, "-m", "py_compile", str(temp_path)],
                    capture_output=True, text=True, timeout=20
                )
                return check.returncode == 0, check.stderr or "Python syntax check passed"
            finally:
                temp_path.unlink(missing_ok=True)
        if target.suffix == ".json":
            try:
                json.loads(payload["new_content"])
                return True, "JSON validation passed"
            except json.JSONDecodeError as exc:
                return False, str(exc)
        return True, "Basic file validation passed; project tests are still required"

    def apply(self, proposal_id: str, user_approved: bool = False) -> str:
        if user_approved is not True:
            raise PermissionError("Explicit user approval is required before applying an update")
        payload = self._load(proposal_id)
        target = self._safe_target(payload["target"])
        if self._hash(target) != payload["original_sha256"]:
            raise RuntimeError("The original file changed after proposal creation; refusing to overwrite")
        ok, report = self.validate(proposal_id)
        if not ok:
            raise RuntimeError(f"Update validation failed: {report}")
        stamp = time.strftime("%Y%m%d-%H%M%S")
        backup = self.backups / f"{stamp}-{target.name}.bak"
        shutil.copy2(target, backup)
        backup_hash = self._hash(backup)
        if backup_hash != payload["original_sha256"]:
            backup.unlink(missing_ok=True)
            raise RuntimeError("Backup verification failed; update cancelled")
        staged = target.with_name(target.name + ".jarvis-staged")
        staged.write_text(payload["new_content"], encoding="utf-8")
        if target.suffix == ".py":
            check = subprocess.run([sys.executable, "-m", "py_compile", str(staged)],
                                   capture_output=True, text=True, timeout=20)
            if check.returncode:
                staged.unlink(missing_ok=True)
                raise RuntimeError(check.stderr)
        staged.replace(target)
        payload["status"] = "applied"
        payload["backup"] = str(backup)
        (self.proposals / f"{proposal_id}.json").write_text(
            json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        return str(backup)

    def rollback(self, backup_path: str, user_approved: bool = False) -> None:
        if user_approved is not True:
            raise PermissionError("Explicit user approval is required before rollback")
        backup = Path(backup_path).resolve()
        if self.backups not in backup.parents or not backup.is_file():
            raise ValueError("Backup file is not in the managed backup directory")
        target = self.root / backup.name.split("-", 2)[-1].removesuffix(".bak")
        target = target.resolve()
        if self.root not in target.parents:
            raise ValueError("Invalid rollback target")
        temp = target.with_name(target.name + ".rollback-staged")
        shutil.copy2(backup, temp)
        if self._hash(temp) != self._hash(backup):
            temp.unlink(missing_ok=True)
            raise RuntimeError("Rollback verification failed")
        temp.replace(target)

    def _load(self, proposal_id: str) -> dict:
        path = self.proposals / f"{proposal_id}.json"
        if not path.is_file():
            raise FileNotFoundError(proposal_id)
        return json.loads(path.read_text(encoding="utf-8"))
