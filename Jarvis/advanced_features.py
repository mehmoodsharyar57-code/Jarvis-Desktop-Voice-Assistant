"""Additive 59 KING Jarvis advanced feature services.

This module is deliberately separate from the existing assistant code so new
features can be integrated without replacing legacy commands or UI.
All persistent data stays in the user's APPDATA profile.
"""
from __future__ import annotations

import concurrent.futures
import hashlib
import json
import os
import shutil
import subprocess
import threading
import time
from datetime import datetime
from pathlib import Path
from typing import Callable, Any

APP_DIR = Path(os.getenv("APPDATA", str(Path.home()))) / "SheharyarJarvis"
APP_DIR.mkdir(parents=True, exist_ok=True)


class SmartMemory:
    """Small local JSON memory store with explicit add/search/delete methods."""
    def __init__(self, path: Path = APP_DIR / "memory.json"):
        self.path = path
        self._lock = threading.Lock()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self.path.write_text("[]", encoding="utf-8")

    def all(self):
        with self._lock:
            try:
                data = json.loads(self.path.read_text(encoding="utf-8"))
                return data if isinstance(data, list) else []
            except (OSError, ValueError):
                return []

    def remember(self, text: str, tag: str = "general"):
        item = {"text": str(text).strip(), "tag": str(tag), "created": datetime.now().isoformat()}
        if not item["text"]:
            raise ValueError("Memory text cannot be empty")
        with self._lock:
            items = self.all()
            items.append(item)
            self.path.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
        return item

    def search(self, query: str):
        q = query.casefold()
        return [x for x in self.all() if q in x.get("text", "").casefold() or q in x.get("tag", "").casefold()]

    def clear(self):
        with self._lock:
            self.path.write_text("[]", encoding="utf-8")


class TaskScheduler:
    """In-process one-shot scheduler; tasks run only while Jarvis is open."""
    def __init__(self):
        self._tasks = {}
        self._lock = threading.Lock()

    def schedule(self, name: str, delay_seconds: float, callback: Callable, *args, **kwargs):
        if delay_seconds < 0:
            raise ValueError("Delay must be zero or greater")
        timer = threading.Timer(delay_seconds, callback, args=args, kwargs=kwargs)
        timer.daemon = True
        with self._lock:
            self.cancel(name)
            self._tasks[name] = timer
        timer.start()
        return name

    def cancel(self, name: str):
        with self._lock:
            timer = self._tasks.pop(name, None)
        if timer:
            timer.cancel()
            return True
        return False

    def pending(self):
        with self._lock:
            return [name for name, timer in self._tasks.items() if timer.is_alive()]


class MultiTaskRunner:
    """Bounded worker pool to run independent assistant jobs concurrently."""
    def __init__(self, workers: int = 4):
        self.pool = concurrent.futures.ThreadPoolExecutor(max_workers=max(1, min(int(workers), 8)),
                                                           thread_name_prefix="JarvisTask")
    def submit(self, fn, *args, **kwargs):
        return self.pool.submit(fn, *args, **kwargs)
    def shutdown(self):
        self.pool.shutdown(wait=False, cancel_futures=True)


class ErrorMonitor:
    def __init__(self, path: Path = APP_DIR / "errors.log"):
        self.path = path
        self._lock = threading.Lock()
    def record(self, source: str, error: Any):
        line = f"[{datetime.now().isoformat()}] {source}: {error}\n"
        with self._lock:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("a", encoding="utf-8") as f:
                f.write(line)
    def recent(self, limit: int = 100):
        if not self.path.exists():
            return []
        return self.path.read_text(encoding="utf-8", errors="replace").splitlines()[-limit:]


class PluginRegistry:
    """Local plugin catalog. Plugins are registered as metadata, never auto-executed."""
    def __init__(self, path: Path = APP_DIR / "plugins.json"):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists():
            path.write_text("[]", encoding="utf-8")
    def list(self):
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            return data if isinstance(data, list) else []
        except (OSError, ValueError):
            return []
    def add(self, name: str, kind: str, target: str):
        if kind not in {"app", "website", "api"}:
            raise ValueError("Plugin kind must be app, website, or api")
        items = self.list()
        items.append({"name": name, "kind": kind, "target": target, "enabled": False})
        self.path.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
        return items[-1]


class FileSearch:
    def search(self, root, query: str, limit: int = 200):
        base = Path(root).expanduser()
        if not base.is_dir():
            raise NotADirectoryError(str(base))
        q = query.casefold()
        found = []
        for path in base.rglob("*"):
            if len(found) >= limit:
                break
            try:
                if q in path.name.casefold():
                    found.append(str(path))
            except OSError:
                continue
        return found


class ClipboardHistory:
    """Clipboard history using optional pyperclip; no clipboard polling by default."""
    def __init__(self, limit: int = 50):
        self.limit = limit
        self.items = []
    def capture_once(self):
        try:
            import pyperclip
            value = pyperclip.paste()
        except Exception as exc:
            raise RuntimeError("Clipboard support needs pyperclip and desktop clipboard access") from exc
        if value and (not self.items or self.items[-1] != value):
            self.items.append(value)
            self.items = self.items[-self.limit:]
        return value
    def history(self):
        return list(self.items)


class VoiceAuthenticator:
    """Optional local speaker-pattern check; not a substitute for Windows sign-in."""
    def __init__(self, path: Path = APP_DIR / "voice_profile.json"):
        self.path = path

    @staticmethod
    def _record(seconds=3):
        try:
            import sounddevice as sd
            import numpy as np
        except Exception as exc:
            raise RuntimeError("Voice authentication needs sounddevice and numpy") from exc
        audio = sd.rec(int(seconds * 16000), samplerate=16000, channels=1, dtype="float32")
        sd.wait()
        samples = audio.reshape(-1)
        if len(samples) < 16000 or float(np.max(np.abs(samples))) < 0.008:
            raise RuntimeError("آواز بہت کم یا خاموش ہے؛ دوبارہ کوشش کریں۔")
        spectrum = np.abs(np.fft.rfft(samples * np.hanning(len(samples))))
        bands = np.array_split(spectrum, 24)
        features = np.array([float(np.log1p(np.mean(b))) for b in bands], dtype="float64")
        norm = float(np.linalg.norm(features))
        return (features / norm).tolist() if norm else features.tolist()

    def enroll(self):
        samples = [self._record() for _ in range(3)]
        profile = [sum(row[i] for row in samples) / len(samples) for i in range(len(samples[0]))]
        self.path.write_text(json.dumps({"profile": profile, "created": datetime.now().isoformat()}), encoding="utf-8")
        return True

    def verify(self, threshold=0.96):
        if not self.path.exists():
            raise RuntimeError("پہلے اپنی آواز رجسٹر کریں۔")
        saved = json.loads(self.path.read_text(encoding="utf-8"))["profile"]
        current = self._record()
        score = sum(a*b for a, b in zip(saved, current))
        return {"matched": score >= threshold, "score": round(score, 4)}


class AutoErrorRepair:
    """Conservative repair helper: validates and backs up reviewed Python changes."""
    def __init__(self, error_monitor: ErrorMonitor):
        self.errors = error_monitor
        self.backup_dir = APP_DIR / "repair_backups"
        self.backup_dir.mkdir(parents=True, exist_ok=True)

    def inspect(self):
        return self.errors.recent(200)

    def validate_python(self, source: str):
        compile(source, "<jarvis-repair-preview>", "exec")
        return True

    def apply_reviewed_python(self, target, replacement: str):
        path = Path(target).resolve()
        if path.suffix.lower() != ".py" or not path.is_file():
            raise ValueError("صرف موجودہ Python فائل کی مرمت کی اجازت ہے۔")
        self.validate_python(replacement)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup = self.backup_dir / (path.name + "." + stamp + ".bak")
        shutil.copy2(path, backup)
        temp = path.with_suffix(path.suffix + ".repair-tmp")
        temp.write_text(replacement, encoding="utf-8")
        os.replace(temp, path)
        return str(backup)


class SelfUpdateManager:
    """Downloads a user-supplied update only after SHA-256 validation."""
    def download_verified(self, url: str, expected_sha256: str, destination):
        from urllib.request import urlopen
        if not url.startswith("https://"):
            raise ValueError("صرف HTTPS اپ ڈیٹ لنک قبول ہے۔")
        if len(expected_sha256) != 64:
            raise ValueError("درست SHA-256 ہیش درکار ہے۔")
        dest = Path(destination).expanduser()
        dest.parent.mkdir(parents=True, exist_ok=True)
        temp = dest.with_suffix(dest.suffix + ".download")
        digest = hashlib.sha256()
        with urlopen(url, timeout=30) as response, temp.open("wb") as out:
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                digest.update(chunk)
                out.write(chunk)
        actual = digest.hexdigest()
        if actual.casefold() != expected_sha256.casefold():
            temp.unlink(missing_ok=True)
            raise ValueError("اپ ڈیٹ ہیش درست نہیں؛ فائل حذف کر دی گئی۔")
        os.replace(temp, dest)
        return str(dest)


class AdvancedFeatureServices:
    """Service container used by the Jarvis UI and future integrations."""
    FEATURE_NAMES = [
        "Smart Memory", "Task Scheduler", "Multi-tasking", "Wake Word Detection",
        "Offline Mode", "Smart Error Detection", "Auto Error Repair",
        "Voice Authentication", "Clipboard Manager", "Smart Notifications",
        "Plugin Store", "AI Model Switching", "Screen Recording", "File Search AI",
        "Self-Update System"
    ]

    def __init__(self):
        self.memory = SmartMemory()
        self.scheduler = TaskScheduler()
        self.tasks = MultiTaskRunner()
        self.errors = ErrorMonitor()
        self.plugins = PluginRegistry()
        self.file_search = FileSearch()
        self.clipboard = ClipboardHistory()
        self.voice_auth = VoiceAuthenticator()
        self.auto_repair = AutoErrorRepair(self.errors)
        self.self_updater = SelfUpdateManager()
        self.offline_mode = False
        self.provider = "OpenAI / ChatGPT"
        self._wake_listener = None

    def set_offline_mode(self, enabled: bool):
        self.offline_mode = bool(enabled)
        return self.offline_mode

    def switch_provider(self, provider: str, allowed):
        if provider not in allowed:
            raise ValueError("Unsupported AI provider")
        self.provider = provider
        return provider

    def notify(self, title: str, message: str):
        """Use Windows toast when available; otherwise report unavailable cleanly."""
        if os.name == "nt":
            try:
                from win10toast import ToastNotifier
                ToastNotifier().show_toast(title, message, duration=5, threaded=True)
                return True
            except Exception:
                pass
        return False

    def start_wake_word(self, callback: Callable, phrase: str = "jarvis"):
        """Optional microphone listener. Requires SpeechRecognition + working microphone."""
        try:
            import speech_recognition as sr
            recognizer = sr.Recognizer()
            mic = sr.Microphone()
        except Exception as exc:
            raise RuntimeError("Wake word needs SpeechRecognition, PyAudio, and a microphone") from exc
        stop = threading.Event()
        def listen_loop():
            with mic as source:
                recognizer.adjust_for_ambient_noise(source, duration=0.5)
            while not stop.is_set():
                try:
                    with mic as source:
                        audio = recognizer.listen(source, timeout=2, phrase_time_limit=3)
                    spoken = recognizer.recognize_google(audio).casefold()
                    if phrase.casefold() in spoken:
                        callback()
                except Exception:
                    continue
        thread = threading.Thread(target=listen_loop, daemon=True, name="JarvisWakeWord")
        thread.start()
        self._wake_listener = (stop, thread)
        return True

    def stop_wake_word(self):
        if self._wake_listener:
            self._wake_listener[0].set()
            self._wake_listener = None
            return True
        return False

    def start_screen_recording(self, output_path, fps: int = 5):
        """Optional screen recording using imageio + pyautogui; user must initiate it."""
        try:
            import imageio.v2 as imageio
            import pyautogui
        except Exception as exc:
            raise RuntimeError("Screen recording requires imageio and PyAutoGUI") from exc
        stop = threading.Event()
        path = Path(output_path).expanduser()
        path.parent.mkdir(parents=True, exist_ok=True)
        def record():
            try:
                with imageio.get_writer(str(path), fps=max(1, min(int(fps), 15))) as writer:
                    while not stop.is_set():
                        writer.append_data(pyautogui.screenshot().convert("RGB"))
                        stop.wait(1 / max(1, min(int(fps), 15)))
            except Exception as exc:
                self.errors.record("screen-recording", exc)
        thread = threading.Thread(target=record, daemon=True, name="JarvisScreenRecorder")
        thread.start()
        return stop, thread, path

    def verify_update(self, file_path, expected_sha256: str):
        """Verify downloaded update bytes; installation still requires explicit user approval."""
        digest = hashlib.sha256(Path(file_path).read_bytes()).hexdigest()
        if not expected_sha256 or digest.casefold() != expected_sha256.casefold():
            raise ValueError("Update SHA-256 verification failed")
        return digest

    def shutdown(self):
        self.stop_wake_word()
        self.tasks.shutdown()
