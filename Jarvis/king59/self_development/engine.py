"""Guarded, one-command self-development workflow for JARVIS.

The AI may propose source changes, but changes are staged, backed up, tested,
and only installed after explicit approval. Files outside the project and
secret/configuration files are never writable through this engine.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

DENIED_PARTS = {".git", ".venv", "venv", "__pycache__", "node_modules",
                "dist", "build", "secrets", "credentials"}
DENIED_NAMES = {".env", ".env.local", "settings.json", "secrets.json",
                "credentials.json"}


@dataclass
class DevelopmentReport:
    status: str
    summary: str
    changed_files: list[str]
    backup_dir: str = ""
    test_output: str = ""


class SelfDevelopmentEngine:
    """Plan -> validate -> backup -> test -> approval -> apply -> verify."""

    def __init__(self, project_root: str | Path):
        self.root = Path(project_root).resolve()
        if not self.root.is_dir():
            raise ValueError("JARVIS project directory does not exist.")

    def _safe_path(self, relative: str) -> Path:
        candidate = (self.root / relative).resolve()
        if self.root not in candidate.parents:
            raise ValueError(f"Path escapes project: {relative}")
        if candidate.name.lower() in DENIED_NAMES:
            raise ValueError(f"Protected file cannot be changed: {relative}")
        if any(part.lower() in DENIED_PARTS for part in candidate.parts):
            raise ValueError(f"Protected directory cannot be changed: {relative}")
        if candidate.suffix.lower() not in {".py", ".md", ".txt", ".toml", ".yml", ".yaml", ".json"}:
            raise ValueError(f"Unsupported source/config file type: {relative}")
        return candidate

    @staticmethod
    def _parse_plan(answer: str) -> dict:
        text = answer.strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[1].rsplit("```", 1)[0].strip()
        plan = json.loads(text)
        if not isinstance(plan, dict) or not isinstance(plan.get("files"), dict):
            raise ValueError("AI plan must be JSON with a files object.")
        if not plan["files"] or len(plan["files"]) > 20:
            raise ValueError("A change plan must contain 1–20 files.")
        for name, body in plan["files"].items():
            if not isinstance(name, str) or not isinstance(body, str):
                raise ValueError("Every file path and content must be text.")
        return plan

    def propose(self, request: str, router) -> dict:
        """Generate a bounded proposal without changing any project file."""
        if not request.strip():
            raise ValueError("Please describe the change you want.")
        inventory = []
        for path in self.root.rglob("*.py"):
            if any(part in DENIED_PARTS for part in path.parts):
                continue
            inventory.append(str(path.relative_to(self.root)))
        prompt = (
            "You are the JARVIS self-development coding agent. Return ONLY valid JSON: "
            '{"summary":"...","files":{"relative/path.py":"complete file content"}}. '
            "Preserve existing features and interfaces. Never write secrets or files "
            "outside the project. Keep changes minimal and testable.\n"
            f"Project Python files: {inventory[:180]}\nUser request: {request}"
        )
        plan = self._parse_plan(router.chat(prompt, [], allow_offline=False).text)
        for name in plan["files"]:
            self._safe_path(name)
        return plan

    def apply_plan(self, plan: dict, *, approved: bool = False,
                   test_command: list[str] | None = None) -> DevelopmentReport:
        """Apply the exact reviewed plan only after approval, then test or rollback."""
        if not approved:
            return DevelopmentReport("approval_required",
                str(plan.get("summary", "Review required.")), list(plan.get("files", {})))
        if not isinstance(plan, dict) or not isinstance(plan.get("files"), dict):
            raise ValueError("Invalid development plan.")
        targets = {name: self._safe_path(name) for name in plan["files"]}
        if not targets or len(targets) > 20:
            raise ValueError("Plan must contain 1–20 source files.")
        backup = self.root / ".jarvis_backups" / time.strftime("%Y%m%d-%H%M%S-%f")
        backup.mkdir(parents=True, exist_ok=False)
        existed = {}
        for name, target in targets.items():
            existed[name] = target.exists()
            if target.exists():
                saved = backup / name
                saved.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(target, saved)
        try:
            for name, target in targets.items():
                body = plan["files"][name]
                if not isinstance(body, str):
                    raise ValueError("File contents must be text.")
                target.parent.mkdir(parents=True, exist_ok=True)
                temp = target.with_suffix(target.suffix + ".jarvis-tmp")
                temp.write_text(body, encoding="utf-8")
                temp.replace(target)
            command = test_command or [
                sys.executable, "-m", "compileall", "-q",
                str(self.root / "Jarvis"), str(self.root / "tests")
            ]
            check = subprocess.run(command, cwd=self.root, capture_output=True,
                text=True, timeout=300, check=False)
            output = (check.stdout + "\n" + check.stderr).strip()[-12000:]
            if check.returncode:
                raise RuntimeError("Validation failed: " + output)
            return DevelopmentReport("applied", str(plan.get("summary", "Applied.")),
                list(targets), str(backup), output)
        except Exception as exc:
            for name, target in targets.items():
                if existed[name]:
                    saved = backup / name
                    if saved.exists():
                        target.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(saved, target)
                else:
                    target.unlink(missing_ok=True)
            return DevelopmentReport("rolled_back",
                f"Change failed and was rolled back: {exc}", list(targets),
                str(backup), str(exc))
