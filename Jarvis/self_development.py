"""Safe self-development planning for SHEHARYAR JARVIS AI — 59 KING Edition."""
from __future__ import annotations
from datetime import datetime
from pathlib import Path


class SelfDevelopment:
    """Scans local source and records AI upgrade plans; never overwrites code automatically."""
    def __init__(self, project_root=None):
        self.project_root = Path(project_root or Path(__file__).resolve().parent.parent)
        self.request_dir = Path.home() / "Documents" / "Jarvis-Feature-Requests"
        self.request_dir.mkdir(parents=True, exist_ok=True)

    def inspect_modules(self):
        files = []
        for folder in (self.project_root / "Jarvis",):
            if folder.exists():
                for path in folder.glob("*.py"):
                    try:
                        files.append({"file": str(path.relative_to(self.project_root)),
                                      "lines": len(path.read_text(encoding="utf-8", errors="replace").splitlines()),
                                      "bytes": path.stat().st_size})
                    except OSError:
                        continue
        return sorted(files, key=lambda x: x["file"].casefold())

    def save_upgrade_request(self, request):
        request = str(request).strip()
        if not request:
            raise ValueError("اپ گریڈ کی درخواست خالی ہے۔")
        files = self.inspect_modules()
        path = self.request_dir / ("self_development_" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".txt")
        lines = [
            "SHEHARYAR JARVIS AI — 59 KING EDITION",
            "SELF-DEVELOPMENT / AUTO-UPGRADE REQUEST",
            "Preserve every existing function. Never remove or silently replace existing features.",
            "Inspect current modules, identify bugs, propose new functions, prepare minimal code changes, tests, backup and rollback.",
            "Do not write into production source until the user approves the reviewed patch.",
            "",
            "USER REQUEST:",
            request,
            "",
            "PROJECT MODULE INVENTORY:"
        ]
        lines.extend(f"- {item['file']} | {item['lines']} lines | {item['bytes']} bytes" for item in files)
        path.write_text("\n".join(lines), encoding="utf-8")
        return path, files
