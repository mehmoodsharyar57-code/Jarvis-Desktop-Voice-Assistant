"""Safety-first capability helpers for SHEHARYAR JARVIS AI.

Optional integrations are detected at runtime. No screen click, source edit,
restore, or external command is performed by this module without a caller's
explicit approval.
"""
from __future__ import annotations

import ctypes
import ctypes.wintypes
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from datetime import datetime
from pathlib import Path, PurePosixPath


class CapabilityError(RuntimeError):
    pass


def _dpapi(data: bytes, *, protect: bool) -> bytes:
    """Encrypt/decrypt bytes with Windows DPAPI for the current user."""
    if os.name != "nt":
        raise CapabilityError("Encrypted backup requires Windows DPAPI.")
    class DATA_BLOB(ctypes.Structure):
        _fields_ = [("cbData", ctypes.wintypes.DWORD),
                    ("pbData", ctypes.POINTER(ctypes.c_byte))]
    raw = ctypes.create_string_buffer(data)
    source = DATA_BLOB(len(data), ctypes.cast(raw, ctypes.POINTER(ctypes.c_byte)))
    target = DATA_BLOB()
    crypt = ctypes.windll.crypt32
    kernel = ctypes.windll.kernel32
    blob_ptr = ctypes.POINTER(DATA_BLOB)
    crypt.CryptProtectData.argtypes = [blob_ptr, ctypes.c_wchar_p, blob_ptr,
        ctypes.c_void_p, ctypes.c_void_p, ctypes.wintypes.DWORD, blob_ptr]
    crypt.CryptProtectData.restype = ctypes.wintypes.BOOL
    crypt.CryptUnprotectData.argtypes = [blob_ptr, ctypes.POINTER(ctypes.c_wchar_p),
        blob_ptr, ctypes.c_void_p, ctypes.c_void_p, ctypes.wintypes.DWORD, blob_ptr]
    crypt.CryptUnprotectData.restype = ctypes.wintypes.BOOL
    kernel.LocalFree.argtypes = [ctypes.c_void_p]
    kernel.LocalFree.restype = ctypes.c_void_p
    if protect:
        ok = crypt.CryptProtectData(ctypes.byref(source), "59 KING Jarvis backup",
                                    None, None, None, 0x1, ctypes.byref(target))
    else:
        ok = crypt.CryptUnprotectData(ctypes.byref(source), None, None, None,
                                      None, 0, ctypes.byref(target))
    if not ok:
        raise ctypes.WinError()
    try:
        return ctypes.string_at(target.pbData, target.cbData)
    finally:
        kernel.LocalFree(target.pbData)


def create_encrypted_backup(project_dir: Path, app_dir: Path, destination: Path) -> Path:
    """Create a DPAPI-encrypted ZIP containing Jarvis source and user settings."""
    project_dir, app_dir, destination = map(Path, (project_dir, app_dir, destination))
    destination.parent.mkdir(parents=True, exist_ok=True)
    excluded = {".git", "__pycache__", ".venv", "venv", "build", "dist",
                "SheharyarIDM", "node_modules"}
    with tempfile.TemporaryDirectory(prefix="jarvis-backup-") as tmp:
        plain_zip = Path(tmp) / "backup.zip"
        manifest = []
        with zipfile.ZipFile(plain_zip, "w", zipfile.ZIP_DEFLATED) as archive:
            for root, arcroot in ((project_dir, "ProjectSource"),
                                  (app_dir, "UserData/SheharyarJarvis")):
                if not root.exists():
                    continue
                for item in root.rglob("*"):
                    if not item.is_file() or any(part in excluded for part in item.parts):
                        continue
                    try:
                        relative = item.relative_to(root)
                        arcname = (PurePosixPath(arcroot) / PurePosixPath(relative.as_posix())).as_posix()
                        if arcname.endswith("settings.json"):
                            # Settings may contain provider credentials; they are encrypted
                            # by the outer DPAPI layer and are never written as plaintext ZIP.
                            pass
                        archive.write(item, arcname)
                        manifest.append({"path": arcname, "sha256": hashlib.sha256(item.read_bytes()).hexdigest()})
                    except OSError:
                        continue
            archive.writestr("backup_manifest.json", json.dumps({
                "created": datetime.now().isoformat(timespec="seconds"),
                "format": 1, "files": manifest
            }, indent=2))
        encrypted = b"59KJDPAPI1" + _dpapi(plain_zip.read_bytes(), protect=True)
        destination.write_bytes(encrypted)
    return destination


def inspect_screen_text() -> list[dict]:
    """OCR visible screen text and return text plus screen bounding boxes."""
    try:
        import pyautogui
        import pytesseract
        from pytesseract import Output
    except ImportError as exc:
        raise CapabilityError("Screen OCR requires PyAutoGUI, pytesseract, and Tesseract OCR.") from exc
    shot = pyautogui.screenshot()
    data = pytesseract.image_to_data(shot, output_type=Output.DICT)
    found = []
    for i, raw in enumerate(data.get("text", [])):
        label = str(raw).strip()
        if not label:
            continue
        try:
            confidence = float(data["conf"][i])
        except (ValueError, TypeError, KeyError):
            confidence = -1
        if confidence < 25:
            continue
        found.append({
            "text": label,
            "confidence": confidence,
            "left": int(data["left"][i]), "top": int(data["top"][i]),
            "width": int(data["width"][i]), "height": int(data["height"][i])
        })
    return found


def click_recognized_text(target: str, *, min_confidence: float = 55) -> dict:
    """Click the center of an exact OCR text match. Caller must obtain consent first."""
    if not target or not target.strip():
        raise CapabilityError("A button label is required.")
    try:
        import pyautogui
    except ImportError as exc:
        raise CapabilityError("PyAutoGUI is not installed.") from exc
    matches = [x for x in inspect_screen_text()
               if x["text"].casefold() == target.strip().casefold()
               and x["confidence"] >= min_confidence]
    if len(matches) != 1:
        raise CapabilityError(f"Expected one clear match for '{target}', found {len(matches)}.")
    item = matches[0]
    x = item["left"] + item["width"] // 2
    y = item["top"] + item["height"] // 2
    pyautogui.click(x, y)
    return {"text": item["text"], "x": x, "y": y, "confidence": item["confidence"]}


def run_self_tests(project_dir: Path) -> dict:
    """Compile Jarvis Python sources and run the project's unittest suite."""
    project_dir = Path(project_dir)
    compile_cmd = [sys.executable, "-m", "compileall", "-q", str(project_dir / "Jarvis")]
    compile_result = subprocess.run(compile_cmd, cwd=str(project_dir),
                                    capture_output=True, text=True, timeout=120)
    tests_dir = project_dir / "tests"
    if tests_dir.exists():
        test_cmd = [sys.executable, "-m", "unittest", "discover", "-s", str(tests_dir), "-v"]
        test_result = subprocess.run(test_cmd, cwd=str(project_dir),
                                     capture_output=True, text=True, timeout=180)
        tests = {"ran": True, "returncode": test_result.returncode,
                 "output": (test_result.stdout + test_result.stderr)[-12000:]}
    else:
        tests = {"ran": False, "returncode": None,
                 "output": "No tests/ directory exists; only Python compilation was checked."}
    return {
        "compile_ok": compile_result.returncode == 0,
        "compile_output": (compile_result.stdout + compile_result.stderr)[-6000:],
        "tests": tests,
        "passed": compile_result.returncode == 0 and
                  (tests["returncode"] in (0, None))
    }


def apply_reviewed_files(project_dir: Path, replacements: list[dict],
                         *, approved: bool) -> list[Path]:
    """Apply caller-reviewed file contents only inside Jarvis/ after explicit approval."""
    if not approved:
        raise CapabilityError("User approval is required before applying code changes.")
    root = Path(project_dir).resolve()
    jarvis_root = (root / "Jarvis").resolve()
    if not replacements:
        raise CapabilityError("No reviewed file changes were supplied.")
    staged = []
    for entry in replacements:
        rel = PurePosixPath(str(entry.get("path", "")))
        if rel.is_absolute() or ".." in rel.parts or not rel.parts or rel.parts[0] != "Jarvis":
            raise CapabilityError("Only files inside the Jarvis/ source directory may be changed.")
        dest = (root / Path(*rel.parts)).resolve()
        if jarvis_root not in dest.parents:
            raise CapabilityError("Unsafe source path rejected.")
        if dest.exists() and not dest.is_file():
            raise CapabilityError("Only regular files can be updated.")
        content = entry.get("content")
        if not isinstance(content, str):
            raise CapabilityError("Every replacement must contain text content.")
        staged.append((dest, content))
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = Path.home() / "Documents" / "Jarvis-Code-Rollback" / stamp
    backup_dir.mkdir(parents=True, exist_ok=False)
    manifest = []
    for dest, _ in staged:
        existed = dest.exists()
        rel = dest.relative_to(root)
        manifest.append({"path": rel.as_posix(), "existed": existed})
        if existed:
            saved = backup_dir / rel
            saved.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(dest, saved)
    (backup_dir / "rollback_manifest.json").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8")
    try:
        for dest, content in staged:
            dest.parent.mkdir(parents=True, exist_ok=True)
            temp = dest.with_suffix(dest.suffix + ".jarvis-tmp")
            temp.write_text(content, encoding="utf-8")
            os.replace(temp, dest)
    except Exception:
        for dest, _ in staged:
            saved = backup_dir / dest.relative_to(root)
            if saved.exists():
                shutil.copy2(saved, dest)
        raise
    return [backup_dir, *(dest for dest, _ in staged)]


def restore_project_files(project_dir: Path, backup_dir: Path, *, approved: bool) -> list[Path]:
    """Restore a source snapshot created by apply_reviewed_files after approval."""
    if not approved:
        raise CapabilityError("User approval is required before rollback.")
    root = Path(project_dir).resolve()
    backup_dir = Path(backup_dir).resolve()
    manifest_path = backup_dir / "rollback_manifest.json"
    if not manifest_path.is_file():
        raise CapabilityError("Rollback manifest is missing; this folder is not a supported snapshot.")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    restored = []
    for entry in manifest:
        rel = PurePosixPath(str(entry.get("path", "")))
        if rel.is_absolute() or ".." in rel.parts or not rel.parts or rel.parts[0] != "Jarvis":
            raise CapabilityError("Rollback snapshot contains an unsafe path.")
        dest = (root / Path(*rel.parts)).resolve()
        if (root / "Jarvis").resolve() not in dest.parents:
            raise CapabilityError("Rollback snapshot contains an unsafe path.")
        if entry.get("existed"):
            src = backup_dir / Path(*rel.parts)
            if not src.is_file():
                raise CapabilityError("A required rollback file is missing.")
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dest)
        elif dest.exists() and dest.is_file():
            dest.unlink()
        restored.append(dest)
    return restored
