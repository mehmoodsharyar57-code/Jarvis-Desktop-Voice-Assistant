"""59 KING JARVIS practical automation services.

Safe-by-default utilities: user-selected file copy, system diagnostics, direct-URL
downloads, browser opening, and staged self-development proposals. This module
does not bypass website access controls or silently execute generated code.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import socket
import time
import urllib.request
import webbrowser
from pathlib import Path
from urllib.parse import urlparse


class FileTransfer:
    """Copy user-selected files to an explicitly selected removable-drive folder."""
    @staticmethod
    def copy_file(source: str | Path, destination_folder: str | Path) -> Path:
        src = Path(source).expanduser().resolve()
        dst_dir = Path(destination_folder).expanduser().resolve()
        if not src.is_file():
            raise FileNotFoundError(str(src))
        if not dst_dir.is_dir():
            raise NotADirectoryError(str(dst_dir))
        target = dst_dir / src.name
        if target.exists():
            raise FileExistsError(str(target))
        shutil.copy2(src, target)
        if src.stat().st_size != target.stat().st_size:
            target.unlink(missing_ok=True)
            raise IOError("Copied file size verification failed")
        return target


class SystemDiagnostics:
    """Read-only system health snapshot; psutil is optional."""
    def snapshot(self) -> dict:
        result = {
            "platform": os.name,
            "hostname": socket.gethostname(),
            "python": os.sys.version.split()[0],
            "timestamp": time.time(),
        }
        try:
            import psutil
            result.update({
                "cpu_percent": psutil.cpu_percent(interval=0.5),
                "ram_percent": psutil.virtual_memory().percent,
                "ram_available_bytes": psutil.virtual_memory().available,
                "disk": {
                    str(p.mountpoint): {
                        "total": psutil.disk_usage(p.mountpoint).total,
                        "free": psutil.disk_usage(p.mountpoint).free,
                        "percent": psutil.disk_usage(p.mountpoint).percent,
                    }
                    for p in psutil.disk_partitions(all=False)
                    if p.fstype
                },
                "top_processes": sorted(
                    [{"name": p.info.get("name"), "pid": p.info.get("pid"),
                      "memory_percent": round(p.info.get("memory_percent") or 0, 2),
                      "cpu_percent": round(p.info.get("cpu_percent") or 0, 2)}
                     for p in psutil.process_iter(["name", "pid", "memory_percent", "cpu_percent"])],
                    key=lambda x: x["memory_percent"], reverse=True
                )[:10],
            })
        except ImportError:
            result["note"] = "Install psutil for CPU, RAM, disk and process metrics."
        return result


class DirectMediaDownloader:
    """Download a direct HTTP(S) file URL; does not extract streams from video pages."""
    @staticmethod
    def download(url: str, destination: str | Path, timeout: int = 30) -> Path:
        parsed = urlparse(url.strip())
        if parsed.scheme not in {"http", "https"} or not parsed.hostname:
            raise ValueError("A direct HTTP or HTTPS file URL is required.")
        host = parsed.hostname.casefold()
        if host in {"youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be"}:
            raise ValueError("Video-page extraction is not supported. Use the platform's official download/export option or a direct authorized file URL.")
        dest = Path(destination).expanduser().resolve()
        dest.parent.mkdir(parents=True, exist_ok=True)
        if dest.exists():
            raise FileExistsError(str(dest))
        request = urllib.request.Request(url, headers={"User-Agent": "59-KING-JARVIS/1.0"})
        temp = dest.with_name(dest.name + ".part")
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response, temp.open("wb") as out:
                content_type = response.headers.get("Content-Type", "").lower()
                if "text/html" in content_type:
                    raise ValueError("The URL returned a web page, not a direct media/file download.")
                total = 0
                while True:
                    chunk = response.read(1024 * 256)
                    if not chunk:
                        break
                    total += len(chunk)
                    if total > 2 * 1024 * 1024 * 1024:
                        raise ValueError("Download exceeds the 2 GB safety limit.")
                    out.write(chunk)
            if total == 0:
                raise IOError("The downloaded file is empty.")
            temp.replace(dest)
            return dest
        except Exception:
            temp.unlink(missing_ok=True)
            raise


class BrowserLauncher:
    @staticmethod
    def open_website(url: str) -> bool:
        parsed = urlparse(url.strip())
        if parsed.scheme not in {"http", "https"} or not parsed.hostname:
            raise ValueError("Enter a valid HTTP or HTTPS website URL.")
        return bool(webbrowser.open(url.strip()))


class SelfDevelopmentStager:
    """Stage code proposals; apply only an explicitly approved, hash-checked patch."""
    def __init__(self, project_root: str | Path, staging_dir: str | Path | None = None):
        self.root = Path(project_root).resolve()
        self.staging = Path(staging_dir or (self.root / ".jarvis_staging")).resolve()
        self.staging.mkdir(parents=True, exist_ok=True)

    def stage(self, relative_path: str, proposed_content: str, reason: str) -> Path:
        target = (self.root / relative_path).resolve()
        if self.root not in target.parents or target.suffix not in {".py", ".json", ".txt", ".md"}:
            raise ValueError("Proposal target must be a supported file inside the project.")
        proposal = {
            "relative_path": str(target.relative_to(self.root)),
            "reason": str(reason)[:1000],
            "expected_sha256": hashlib.sha256(target.read_bytes()).hexdigest() if target.is_file() else None,
            "content": proposed_content,
            "created_at": time.time(),
            "status": "awaiting_explicit_approval",
        }
        path = self.staging / ("proposal-" + str(int(time.time() * 1000)) + ".json")
        path.write_text(json.dumps(proposal, ensure_ascii=False, indent=2), encoding="utf-8")
        return path

    def apply_approved(self, proposal_path: str | Path, approved: bool) -> Path:
        if approved is not True:
            raise PermissionError("Explicit approval is required.")
        proposal = json.loads(Path(proposal_path).read_text(encoding="utf-8"))
        if proposal.get("status") != "awaiting_explicit_approval":
            raise ValueError("Proposal is not awaiting approval.")
        target = (self.root / proposal["relative_path"]).resolve()
        if self.root not in target.parents:
            raise ValueError("Target escaped project directory.")
        current_hash = hashlib.sha256(target.read_bytes()).hexdigest() if target.is_file() else None
        if current_hash != proposal.get("expected_sha256"):
            raise RuntimeError("Target changed since proposal; refusing to overwrite.")
        if target.exists():
            backup = target.with_name(target.name + ".jarvis-prechange.bak")
            if backup.exists():
                raise FileExistsError(str(backup))
            shutil.copy2(target, backup)
        temp = target.with_name(target.name + ".jarvis-new")
        temp.write_text(proposal["content"], encoding="utf-8")
        temp.replace(target)
        proposal["status"] = "applied_with_backup" if target.exists() else "applied"
        Path(proposal_path).write_text(json.dumps(proposal, ensure_ascii=False, indent=2), encoding="utf-8")
        return target
