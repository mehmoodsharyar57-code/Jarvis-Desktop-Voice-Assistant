"""Additive Windows helpers for SHEHARYAR JARVIS AI — 59 KING Edition."""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import time
from datetime import datetime
from pathlib import Path


class JarvisNewFeatures:
    """Ten additive local utilities. Each method fails safely and reports limitations."""
    def __init__(self, error_monitor=None, app_dir=None):
        self.app_dir = Path(app_dir or (Path(os.getenv("APPDATA", str(Path.home()))) / "SheharyarJarvis"))
        self.app_dir.mkdir(parents=True, exist_ok=True)
        self.error_monitor = error_monitor
        self.voice_history_path = self.app_dir / "voice_history.jsonl"

    def _log_error(self, source, exc):
        if self.error_monitor:
            try:
                self.error_monitor.record(source, exc)
            except Exception:
                pass

    # 91 — Smart App Launcher
    def launch_app(self, target: str):
        target = str(target).strip().strip('"')
        if not target:
            raise ValueError("پروگرام کا نام یا راستہ درکار ہے۔")
        aliases = {
            "notepad": "notepad.exe", "نوٹ پیڈ": "notepad.exe",
            "calculator": "calc.exe", "کیلکولیٹر": "calc.exe",
            "paint": "mspaint.exe", "پینٹ": "mspaint.exe",
            "chrome": "chrome.exe", "کروم": "chrome.exe",
            "task manager": "taskmgr.exe", "ٹاسک مینیجر": "taskmgr.exe",
            "explorer": "explorer.exe", "فائل ایکسپلورر": "explorer.exe",
        }
        command = aliases.get(target.casefold(), target)
        if os.name == "nt":
            if Path(command).exists():
                os.startfile(command)
            else:
                subprocess.Popen(["cmd", "/c", "start", "", command], shell=False)
        else:
            subprocess.Popen([command])
        return command

    # 92 — Window Management
    def arrange_windows(self, layout="cascade"):
        if os.name != "nt":
            raise RuntimeError("Window arrangement صرف Windows پر دستیاب ہے۔")
        try:
            import win32gui
            import win32con
        except Exception as exc:
            raise RuntimeError("Window arrangement کے لیے pywin32 درکار ہے۔") from exc
        handles = []
        def collect(hwnd, _):
            if win32gui.IsWindowVisible(hwnd) and win32gui.GetWindowText(hwnd):
                if win32gui.GetWindow(hwnd, win32con.GW_OWNER) == 0:
                    handles.append(hwnd)
        win32gui.EnumWindows(collect, None)
        handles = handles[:12]
        if not handles:
            return 0
        screen_w = win32gui.GetSystemMetrics(0)
        screen_h = win32gui.GetSystemMetrics(1) - 50
        if layout == "tile":
            cols = max(1, int(len(handles) ** 0.5))
            rows = (len(handles) + cols - 1) // cols
            for i, hwnd in enumerate(handles):
                col, row = i % cols, i // cols
                x, y = col * screen_w // cols, row * screen_h // rows
                win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
                win32gui.MoveWindow(hwnd, x, y, screen_w // cols, screen_h // rows, True)
        else:
            for i, hwnd in enumerate(handles):
                win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
                win32gui.MoveWindow(hwnd, 30 + i * 28, 30 + i * 28,
                                    max(400, screen_w - 180), max(300, screen_h - 180), True)
        return len(handles)

    # 93 — Battery & Power Manager
    def battery_status(self):
        try:
            import psutil
            battery = psutil.sensors_battery()
        except Exception as exc:
            raise RuntimeError("Battery status کے لیے psutil درکار ہے۔") from exc
        if battery is None:
            return {"available": False, "message": "اس کمپیوٹر میں بیٹری سینسر دستیاب نہیں۔"}
        return {"available": True, "percent": round(battery.percent, 1),
                "plugged": bool(battery.power_plugged),
                "seconds_left": battery.secsleft if battery.secsleft >= 0 else None}

    # 94 — Wi-Fi Manager (opens Windows settings; never disconnects without user action)
    def wifi_status(self):
        if os.name != "nt":
            raise RuntimeError("Wi-Fi status کا یہ کمانڈ Windows کے لیے ہے۔")
        result = subprocess.run(["netsh", "wlan", "show", "interfaces"],
                                capture_output=True, text=True, timeout=12,
                                encoding="utf-8", errors="replace")
        return result.stdout.strip() or result.stderr.strip() or "Wi-Fi معلومات دستیاب نہیں۔"

    # 95 — Voice Command History
    def record_voice_command(self, text, accepted=True, reason=""):
        item = {"time": datetime.now().isoformat(timespec="seconds"),
                "text": str(text), "accepted": bool(accepted), "reason": str(reason)}
        with self.voice_history_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")
        return item

    def voice_history(self, limit=100):
        if not self.voice_history_path.exists():
            return []
        rows = self.voice_history_path.read_text(encoding="utf-8", errors="replace").splitlines()
        result = []
        for row in rows[-max(1, min(int(limit), 500)):]:
            try:
                result.append(json.loads(row))
            except ValueError:
                continue
        return result

    # 96 — Smart Backup
    def backup_folder(self, source, destination=None):
        source = Path(source).expanduser().resolve()
        if not source.is_dir():
            raise NotADirectoryError(str(source))
        dest = Path(destination).expanduser() if destination else self.app_dir / "backups"
        dest.mkdir(parents=True, exist_ok=True)
        archive = dest / (source.name + "_backup_" + datetime.now().strftime("%Y%m%d_%H%M%S"))
        result = shutil.make_archive(str(archive), "zip", root_dir=str(source.parent), base_dir=source.name)
        return result

    # 97 — Duplicate File Finder (read-only)
    def find_duplicates(self, root, max_files=20000):
        base = Path(root).expanduser()
        if not base.is_dir():
            raise NotADirectoryError(str(base))
        by_size, hashes = {}, {}
        count = 0
        for path in base.rglob("*"):
            if count >= max_files:
                break
            try:
                if path.is_file():
                    count += 1
                    size = path.stat().st_size
                    if size:
                        by_size.setdefault(size, []).append(path)
            except OSError as exc:
                self._log_error("duplicate-scan", exc)
        for size, paths in by_size.items():
            if len(paths) < 2:
                continue
            for path in paths:
                try:
                    digest = hashlib.sha256()
                    with path.open("rb") as stream:
                        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                            digest.update(chunk)
                    hashes.setdefault(digest.hexdigest(), []).append(str(path))
                except OSError as exc:
                    self._log_error("duplicate-hash", exc)
        return [group for group in hashes.values() if len(group) > 1]

    # 98 — System Health Monitor
    def system_health(self):
        report = {"time": datetime.now().isoformat(timespec="seconds"), "platform": os.name}
        try:
            import psutil
            report.update(cpu_percent=psutil.cpu_percent(interval=0.2),
                          ram_percent=psutil.virtual_memory().percent,
                          disk_percent=psutil.disk_usage(Path.home().anchor).percent)
        except Exception as exc:
            report["metrics_error"] = str(exc)
            self._log_error("system-health", exc)
        return report

    # 99 — Permission & Security Guard
    @staticmethod
    def confirm_sensitive(parent, title, detail):
        from tkinter import messagebox
        return bool(messagebox.askyesno(title, detail, parent=parent))

    # 100 — Automatic Recovery / bounded retry
    def retry_task(self, callback, attempts=3, delay=1.0, retry_on=(Exception,)):
        attempts = max(1, min(int(attempts), 5))
        last_error = None
        for index in range(attempts):
            try:
                return callback()
            except retry_on as exc:
                last_error = exc
                self._log_error("automatic-recovery-attempt-" + str(index + 1), exc)
                if index + 1 < attempts:
                    time.sleep(max(0.0, min(float(delay), 10.0)))
        raise RuntimeError("Task failed after " + str(attempts) + " attempts: " + str(last_error)) from last_error
