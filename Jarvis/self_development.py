"""Safe, approval-gated self-development for SHEHARYAR JARVIS AI.

Patch format: {"files": {"relative/path.py": "complete new UTF-8 file contents"}}
No shell commands, dynamic imports, or generated code are executed by this engine.
"""
from __future__ import annotations

import ast
import hashlib
import json
import os
import shutil
import tempfile
import zipfile
from datetime import datetime
from pathlib import Path

PROTECTED_PARTS = {".git", ".venv", "venv", "__pycache__", "build", "dist"}
ALLOWED_SUFFIXES = {".py", ".json", ".md", ".txt", ".toml", ".yml", ".yaml", ".iss"}


class SelfDevelopmentEngine:
    def __init__(self, project_root: Path | str):
        self.root = Path(project_root).resolve()
        if not self.root.is_dir():
            raise NotADirectoryError(str(self.root))
        self.backup_dir = self.root / "JarvisSelfDevelopmentBackups"

    def _safe_target(self, relative: str) -> Path:
        rel = Path(relative)
        if rel.is_absolute() or not rel.parts or any(p in ("..", ".") for p in rel.parts):
            raise ValueError(f"Unsafe project path: {relative}")
        if any(p in PROTECTED_PARTS for p in rel.parts):
            raise ValueError(f"Protected path: {relative}")
        if rel.suffix.lower() not in ALLOWED_SUFFIXES:
            raise ValueError(f"File type is not allowed: {relative}")
        target = (self.root / rel).resolve()
        if self.root not in target.parents:
            raise ValueError(f"Path escapes project root: {relative}")
        return target

    def analyze(self) -> dict:
        report = {"project": str(self.root), "created": datetime.now().isoformat(),
                  "python_files": 0, "syntax_errors": [], "todo_items": [],
                  "files": [], "sha256": {}}
        for path in self.root.rglob("*"):
            if not path.is_file() or any(part in PROTECTED_PARTS for part in path.relative_to(self.root).parts):
                continue
            rel = path.relative_to(self.root).as_posix()
            try:
                data = path.read_bytes()
            except OSError:
                continue
            digest = hashlib.sha256(data).hexdigest()
            report["files"].append(rel)
            report["sha256"][rel] = digest
            if path.suffix.lower() == ".py":
                report["python_files"] += 1
                try:
                    source = data.decode("utf-8")
                    ast.parse(source, filename=rel)
                    for number, line in enumerate(source.splitlines(), 1):
                        if any(tag in line for tag in ("TODO", "FIXME", "NotImplementedError")):
                            report["todo_items"].append({"file": rel, "line": number, "text": line.strip()[:240]})
                except (SyntaxError, UnicodeDecodeError) as exc:
                    report["syntax_errors"].append({"file": rel, "error": str(exc)})
        report["files"].sort()
        return report

    def create_backup(self) -> Path:
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        archive = self.backup_dir / f"jarvis_source_backup_{stamp}.zip"
        manifest = {}
        with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as zf:
            for path in self.root.rglob("*"):
                if not path.is_file() or archive == path or any(p in PROTECTED_PARTS for p in path.relative_to(self.root).parts):
                    continue
                rel = path.relative_to(self.root).as_posix()
                try:
                    data = path.read_bytes()
                    zf.writestr(rel, data)
                    manifest[rel] = hashlib.sha256(data).hexdigest()
                except OSError:
                    continue
            zf.writestr("_JARVIS_BACKUP_MANIFEST.json", json.dumps(manifest, indent=2))
        return archive

    def apply_patch(self, patch_file: Path | str, *, approved: bool = False) -> dict:
        if approved is not True:
            raise PermissionError("Explicit user approval is required before applying a patch.")
        patch_path = Path(patch_file)
        payload = json.loads(patch_path.read_text(encoding="utf-8"))
        files = payload.get("files") if isinstance(payload, dict) else None
        if not isinstance(files, dict) or not files:
            raise ValueError('Patch must contain a non-empty "files" object.')
        staged = {}
        for rel, text in files.items():
            if not isinstance(rel, str) or not isinstance(text, str):
                raise ValueError("Every patch entry must map a relative path to UTF-8 text.")
            target = self._safe_target(rel)
            if target.exists() and not target.is_file():
                raise ValueError(f"Target is not a file: {rel}")
            if target.suffix.lower() == ".py":
                ast.parse(text, filename=rel)
            staged[target] = text.encode("utf-8")
        backup = self.create_backup()
        originals = {p: (p.read_bytes() if p.exists() else None) for p in staged}
        written = []
        try:
            for target, data in staged.items():
                target.parent.mkdir(parents=True, exist_ok=True)
                fd, temp_name = tempfile.mkstemp(prefix=target.name + ".", suffix=".tmp", dir=str(target.parent))
                try:
                    with os.fdopen(fd, "wb") as stream:
                        stream.write(data)
                        stream.flush()
                        os.fsync(stream.fileno())
                    os.replace(temp_name, target)
                    written.append(target)
                finally:
                    if os.path.exists(temp_name):
                        os.unlink(temp_name)
            return {"success": True, "backup": str(backup),
                    "changed_files": [p.relative_to(self.root).as_posix() for p in written]}
        except Exception:
            for target, old in originals.items():
                try:
                    if old is None:
                        target.unlink(missing_ok=True)
                    else:
                        target.write_bytes(old)
                except OSError:
                    pass
            raise

    def rollback(self, backup_file: Path | str, *, approved: bool = False) -> list[str]:
        if approved is not True:
            raise PermissionError("Explicit user approval is required before rollback.")
        restored = []
        with zipfile.ZipFile(backup_file, "r") as zf:
            names = [n for n in zf.namelist() if not n.startswith("_") and not any(p in PROTECTED_PARTS for p in Path(n).parts)]
            # Preserve the current state before restoring the selected snapshot.
            self.create_backup()
            for name in names:
                target = self._safe_target(name)
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(zf.read(name))
                restored.append(name)
        return restored


class SelfDevelopmentWindow:
    """Small Tk UI for analysis, full backup, approved patch application and rollback."""
    def __init__(self, app):
        import tkinter as tk
        from tkinter import filedialog, messagebox, ttk
        self.tk, self.filedialog, self.messagebox, self.ttk = tk, filedialog, messagebox, ttk
        self.app = app
        self.project = Path(__file__).resolve().parent.parent
        self.engine = SelfDevelopmentEngine(self.project)
        self.win = tk.Toplevel(app)
        self.win.title("59 KING • Safe Self Development")
        self.win.geometry("760x560")
        self.win.configure(bg="#09080b")
        tk.Label(self.win, text="♛  SELF DEVELOPMENT • SAFE MODE", bg="#09080b",
                 fg="#f2bd55", font=("Segoe UI", 15, "bold")).pack(pady=12)
        tk.Label(self.win, text="جاروِس اپنے کوڈ کا جائزہ لے سکتا ہے، بیک اپ بنا سکتا ہے اور آپ کی منظوری سے JSON پیچ لاگو کر سکتا ہے۔",
                 bg="#09080b", fg="#e9dfcf", wraplength=700).pack(padx=16, pady=6)
        row = tk.Frame(self.win, bg="#09080b"); row.pack(fill="x", padx=16, pady=8)
        ttk.Button(row, text="Analyze Project", command=self.analyze).pack(side="left", padx=4)
        ttk.Button(row, text="Full Source Backup", command=self.backup).pack(side="left", padx=4)
        ttk.Button(row, text="Apply Approved Patch JSON", command=self.apply_patch).pack(side="left", padx=4)
        ttk.Button(row, text="Rollback from Backup ZIP", command=self.rollback).pack(side="left", padx=4)
        self.output = tk.Text(self.win, bg="#100b0e", fg="#f4e8d0", insertbackground="#f2bd55",
                              wrap="word", font=("Consolas", 9))
        self.output.pack(fill="both", expand=True, padx=16, pady=10)
        self.output.insert("end", "حفاظتی اصول:\n• ہر تبدیلی سے پہلے مکمل سورس بیک اپ\n• Python syntax validation\n• پیچ لاگو کرنے سے پہلے واضح اجازت\n• ناکامی پر اسی عمل کی تبدیلیاں واپس\n• شیل کمانڈ یا خودکار executable نہیں چلایا جاتا\n")

    def analyze(self):
        try:
            report = self.engine.analyze()
            path = self.project / "jarvis_self_development_report.json"
            path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
            self.output.insert("end", f"\nتجزیہ مکمل: {report['python_files']} Python فائلیں، {len(report['syntax_errors'])} syntax errors، {len(report['todo_items'])} TODO/FIXME۔\nرپورٹ: {path}\n")
            if report["syntax_errors"]:
                self.output.insert("end", json.dumps(report["syntax_errors"], ensure_ascii=False, indent=2) + "\n")
        except Exception as exc:
            self.messagebox.showerror("Analysis failed", str(exc), parent=self.win)

    def backup(self):
        try:
            path = self.engine.create_backup()
            self.output.insert("end", f"\nمکمل سورس بیک اپ محفوظ: {path}\n")
        except Exception as exc:
            self.messagebox.showerror("Backup failed", str(exc), parent=self.win)

    def apply_patch(self):
        path = self.filedialog.askopenfilename(title="Select approved patch JSON", filetypes=[("JSON files", "*.json")])
        if not path:
            return
        try:
            preview = json.loads(Path(path).read_text(encoding="utf-8"))
            files = preview.get("files", {})
            names = list(files) if isinstance(files, dict) else []
            if not names:
                raise ValueError('JSON میں "files" کے اندر فائلیں موجود نہیں۔')
            if not self.messagebox.askyesno("Final approval",
                    "یہ فائلیں تبدیل ہوں گی:\n\n" + "\n".join(names) +
                    "\n\nپہلے بیک اپ بنے گا۔ کیا آپ تبدیلی کی اجازت دیتے ہیں؟", parent=self.win):
                return
            result = self.engine.apply_patch(path, approved=True)
            self.output.insert("end", "\nپیچ کامیابی سے لاگو ہوا۔\n" + json.dumps(result, ensure_ascii=False, indent=2) + "\n")
            self.messagebox.showinfo("Patch applied", "تبدیلی لاگو ہو گئی۔ اب الگ سے tests چلائیں اور مسئلہ ہو تو rollback کریں۔", parent=self.win)
        except Exception as exc:
            self.messagebox.showerror("Patch rejected", str(exc), parent=self.win)

    def rollback(self):
        path = self.filedialog.askopenfilename(title="Select source backup ZIP", filetypes=[("ZIP backups", "*.zip")],
                                               initialdir=str(self.engine.backup_dir))
        if not path:
            return
        if not self.messagebox.askyesno("Confirm rollback",
                "منتخب بیک اپ سے پروجیکٹ فائلیں بحال ہوں گی۔ موجودہ حالت کا بیک اپ بھی پہلے بنے گا۔ جاری رکھیں؟",
                parent=self.win):
            return
        try:
            restored = self.engine.rollback(path, approved=True)
            self.output.insert("end", f"\nRollback مکمل: {len(restored)} فائلیں بحال ہوئیں۔\n")
        except Exception as exc:
            self.messagebox.showerror("Rollback failed", str(exc), parent=self.win)
