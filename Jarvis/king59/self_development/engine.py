"""Guarded self-development for JARVIS.

A request is analyzed into a bounded source patch. The caller must approve the
exact proposal before it is installed. Every target is backed up first; syntax
and the repository unit-test suite must pass or all changed files are restored.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

DENIED_PARTS = {".git", ".venv", "venv", "__pycache__", "node_modules",
                "dist", "build", "secrets", "credentials"}
DENIED_NAMES = {".env", ".env.local", "settings.json", "secrets.json",
                "credentials.json"}
ALLOWED_SUFFIXES = {".py", ".md", ".txt", ".toml", ".yml", ".yaml", ".json"}


@dataclass
class DevelopmentReport:
    status: str
    summary: str
    changed_files: list[str]
    backup_dir: str = ""
    test_output: str = ""


class SelfDevelopmentEngine:
    """Analyze -> propose -> approve -> backup -> apply -> test -> rollback."""

    def __init__(self, project_root: str | Path):
        self.root = Path(project_root).resolve()
        if not self.root.is_dir():
            raise ValueError("JARVIS project directory does not exist.")

    def _safe_path(self, relative: str) -> Path:
        if not isinstance(relative, str) or not relative or Path(relative).is_absolute():
            raise ValueError("A relative project path is required.")
        candidate = (self.root / relative).resolve()
        if candidate == self.root or self.root not in candidate.parents:
            raise ValueError(f"Path escapes project: {relative}")
        rel_parts = candidate.relative_to(self.root).parts
        if any(part.lower() in DENIED_PARTS for part in rel_parts):
            raise ValueError(f"Protected directory cannot be changed: {relative}")
        if candidate.name.lower() in DENIED_NAMES:
            raise ValueError(f"Protected file cannot be changed: {relative}")
        if candidate.suffix.lower() not in ALLOWED_SUFFIXES:
            raise ValueError(f"Unsupported source/config file type: {relative}")
        return candidate

    @staticmethod
    def _parse_plan(answer: str) -> dict:
        text = answer.strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[1].rsplit("```", 1)[0].strip()
        plan = json.loads(text)
        if not isinstance(plan, dict) or not isinstance(plan.get("files"), dict):
            raise ValueError('AI plan must be JSON with a "files" object.')
        if not plan["files"] or len(plan["files"]) > 20:
            raise ValueError("A change plan must contain 1–20 files.")
        for name, body in plan["files"].items():
            if not isinstance(name, str) or not isinstance(body, str):
                raise ValueError("Every file path and content must be text.")
        return plan

    def propose(self, request: str, router) -> dict:
        """Ask the configured model for a proposal; never write project files."""
        if not request or not request.strip():
            raise ValueError("Please describe the change you want.")
        inventory = []
        for path in self.root.rglob("*.py"):
            try:
                relative = path.relative_to(self.root)
            except ValueError:
                continue
            if any(part.lower() in DENIED_PARTS for part in relative.parts):
                continue
            inventory.append(str(relative))
        prompt = (
            "You are the JARVIS self-development coding agent. Inspect the project "
            "inventory and return ONLY valid JSON in this shape: "
            '{"summary":"what changes and why","files":{"relative/path.py":"complete file content"}}. '
            "Preserve all existing features and public interfaces. Keep the patch minimal. "
            "Do not write secrets, credentials, binaries, or files outside the project. "
            "Do not claim tests passed; the host will run them.\n"
            f"Project Python files: {inventory[:250]}\nUser request: {request}"
        )
        response = router.chat(prompt, [], allow_offline=False)
        plan = self._parse_plan(response.text)
        for name in plan["files"]:
            self._safe_path(name)
        return plan

    def develop(self, request: str, router, *, approved: bool = False) -> DevelopmentReport:
        """Single entry point: generate a proposal, then apply only if approved."""
        plan = self.propose(request, router)
        if not approved:
            return DevelopmentReport(
                "approval_required",
                str(plan.get("summary", "Review the proposed changes first.")),
                list(plan["files"]),
            )
        return self.apply_plan(plan, approved=True)

    def apply_plan(self, plan: dict, *, approved: bool = False,
                   test_command: list[str] | None = None) -> DevelopmentReport:
        """Apply the reviewed plan after approval; rollback on any validation error."""
        if not isinstance(plan, dict) or not isinstance(plan.get("files"), dict):
            raise ValueError("Invalid development plan.")
        if not approved:
            return DevelopmentReport("approval_required",
                str(plan.get("summary", "Review required.")), list(plan["files"]))
        if not plan["files"] or len(plan["files"]) > 20:
            raise ValueError("Plan must contain 1–20 source files.")

        targets = {name: self._safe_path(name) for name in plan["files"]}
        if any(not isinstance(body, str) for body in plan["files"].values()):
            raise ValueError("File contents must be text.")

        stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        backup = self.root / ".jarvis_backups" / stamp
        backup.mkdir(parents=True, exist_ok=False)
        existed: dict[str, bool] = {}
        for name, target in targets.items():
            existed[name] = target.is_file()
            if target.is_file():
                saved = backup / name
                saved.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(target, saved)

        try:
            for name, target in targets.items():
                target.parent.mkdir(parents=True, exist_ok=True)
                temp = target.with_name(target.name + ".jarvis-tmp")
                temp.write_text(plan["files"][name], encoding="utf-8")
                temp.replace(target)

            commands = [test_command] if test_command else [
                [sys.executable, "-m", "compileall", "-q", "Jarvis", "tests"],
                [sys.executable, "-m", "unittest", "discover", "-s", "tests",
                 "-p", "test_*.py", "-v"],
            ]
            outputs = []
            for command in commands:
                check = subprocess.run(command, cwd=self.root, capture_output=True,
                                       text=True, timeout=600, check=False)
                output = (check.stdout + "\n" + check.stderr).strip()
                outputs.append(output[-12000:])
                if check.returncode:
                    raise RuntimeError("Validation failed: " + output[-4000:])

            return DevelopmentReport("applied",
                str(plan.get("summary", "Changes applied and validations passed.")),
                list(targets), str(backup), "\n\n".join(outputs))
        except Exception as exc:
            rollback_errors = []
            for name, target in targets.items():
                try:
                    saved = backup / name
                    if existed[name] and saved.is_file():
                        target.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(saved, target)
                    elif not existed[name]:
                        target.unlink(missing_ok=True)
                except OSError as rollback_exc:
                    rollback_errors.append(f"{name}: {rollback_exc}")
            message = f"Validation failed; rollback attempted: {exc}"
            if rollback_errors:
                message += " | Rollback errors: " + "; ".join(rollback_errors)
            return DevelopmentReport("rolled_back", message, list(targets),
                                     str(backup), str(exc))
