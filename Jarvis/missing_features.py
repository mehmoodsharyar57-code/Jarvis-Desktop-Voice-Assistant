"""Additive implementations for the 15 missing JARVIS features.
All persistent data stays in the user's AppData profile. Destructive repairs and
software updates require explicit user approval; no source code is self-modified.
"""
from __future__ import annotations

import concurrent.futures
import json
import os
import re
import subprocess
import threading
import time
import urllib.request
from datetime import datetime
from pathlib import Path


class MissingFeatureServices:
    def __init__(self, app_dir=None, settings=None):
        self.root = Path(app_dir or (Path(os.getenv("APPDATA", str(Path.home()))) / "SheharyarJarvis"))
        self.root.mkdir(parents=True, exist_ok=True)
        self.settings = settings if settings is not None else {}
        self.memory_file = self.root / "smart_memory.json"
        self.tasks_file = self.root / "scheduled_tasks.json"
        self.error_file = self.root / "error_monitor.jsonl"
        self.executor = concurrent.futures.ThreadPoolExecutor(max_workers=4, thread_name_prefix="JarvisTask")
        self._stop = threading.Event()
        self._scheduler_thread = None
        self._wake_thread = None
        self._recording = False
        self._recorder = None
        self._recording_thread = None

    def _read_json(self, path, default):
        try:
            return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default
        except (OSError, ValueError):
            return default

    def _write_json(self, path, value):
        path.parent.mkdir(parents=True, exist_ok=True)
        temp = path.with_suffix(path.suffix + ".tmp")
        temp.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")
        temp.replace(path)

    # 1. Smart Memory: explicit user-approved facts, editable/deletable.
    def remember(self, key, value):
        key = str(key).strip()
        if not key:
            raise ValueError("Memory key is required")
        data = self._read_json(self.memory_file, {})
        data[key] = {"value": str(value), "updated": datetime.now().isoformat(timespec="seconds")}
        self._write_json(self.memory_file, data)
        return data[key]

    def recall(self, key=None):
        data = self._read_json(self.memory_file, {})
        return data.get(str(key), None) if key else data

    def forget(self, key):
        data = self._read_json(self.memory_file, {})
        existed = data.pop(str(key), None) is not None
        self._write_json(self.memory_file, data)
        return existed

    # 2. Task Scheduler: one-shot local reminders; no background service install.
    def schedule_reminder(self, message, seconds):
        seconds = max(5, min(int(seconds), 30 * 24 * 3600))
        tasks = self._read_json(self.tasks_file, [])
        item = {"id": str(int(time.time() * 1000)), "message": str(message),
                "due": time.time() + seconds, "done": False}
        tasks.append(item)
        self._write_json(self.tasks_file, tasks)
        self.start_scheduler()
        return item

    def start_scheduler(self, notify=None):
        if self._scheduler_thread and self._scheduler_thread.is_alive():
            return
        def loop():
            while not self._stop.wait(2):
                tasks = self._read_json(self.tasks_file, [])
                changed = False
                for task in tasks:
                    if not task.get("done") and float(task.get("due", 0)) <= time.time():
                        task["done"] = True
                        changed = True
                        if notify:
                            try: notify(task.get("message", "Reminder"))
                            except Exception: pass
                if changed: self._write_json(self.tasks_file, tasks)
        self._scheduler_thread = threading.Thread(target=loop, daemon=True, name="JarvisScheduler")
        self._scheduler_thread.start()

    # 3. Multi-tasking: bounded concurrent background jobs.
    def run_parallel(self, *callables):
        return [self.executor.submit(fn) for fn in callables if callable(fn)]

    # 4. Wake word: opt-in callback loop; microphone package/device required.
    def start_wake_word(self, callback, phrase="jarvis", language="en-US"):
        if self._wake_thread and self._wake_thread.is_alive():
            return False
        def listen():
            try:
                import speech_recognition as sr
                recognizer = sr.Recognizer()
                with sr.Microphone() as source:
                    recognizer.adjust_for_ambient_noise(source, duration=0.5)
                    while not self._stop.is_set():
                        try:
                            audio = recognizer.listen(source, timeout=2, phrase_time_limit=3)
                            heard = recognizer.recognize_google(audio, language=language).casefold()
                            if phrase.casefold() in heard:
                                callback()
                        except (sr.WaitTimeoutError, sr.UnknownValueError):
                            continue
            except Exception as exc:
                self.record_error("wake-word", exc)
        self._wake_thread = threading.Thread(target=listen, daemon=True, name="JarvisWakeWord")
        self._wake_thread.start()
        return True

    # 5. Offline mode: deterministic local help/commands; no claim of offline LLM.
    def offline_answer(self, prompt):
        q = str(prompt).casefold()
        if any(x in q for x in ("time", "وقت")):
            return "Local time: " + datetime.now().strftime("%I:%M %p")
        if any(x in q for x in ("date", "تاریخ")):
            return "Local date: " + datetime.now().strftime("%Y-%m-%d")
        if any(x in q for x in ("help", "مدد")):
            return "Offline mode supports local date/time, saved memory, file search, and Windows app launching."
        return "Offline local mode is active. Cloud AI is unavailable; try a supported local command."

    # 6. Smart error detection: append structured diagnostics.
    def record_error(self, source, error):
        row = {"time": datetime.now().isoformat(timespec="seconds"),
               "source": str(source), "error": str(error)}
        with self.error_file.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")
        return row

    def recent_errors(self, limit=50):
        if not self.error_file.exists(): return []
        rows = self.error_file.read_text(encoding="utf-8", errors="replace").splitlines()
        result = []
        for row in rows[-max(1, min(int(limit), 200)):]:
            try: result.append(json.loads(row))
            except ValueError: pass
        return result

    # 7. Auto Error Repair: only non-destructive diagnostics and safe retries.
    def safe_repair(self, operation, retry=1):
        if not callable(operation): raise TypeError("A callable operation is required")
        attempts = max(1, min(int(retry), 3))
        last = None
        for _ in range(attempts):
            try: return {"repaired": True, "result": operation()}
            except Exception as exc:
                last = exc
                self.record_error("safe-repair", exc)
        return {"repaired": False, "reason": str(last),
                "action": "No files or settings were changed; manual review is required."}

    # 8. Voice authentication: use existing voice profile service; no biometric bypass.
    def verify_voice(self, voice_auth_service):
        if voice_auth_service is None:
            return {"available": False, "matched": False, "reason": "Voice authentication service unavailable"}
        try:
            result = voice_auth_service.verify()
            return {"available": True, **result}
        except Exception as exc:
            self.record_error("voice-authentication", exc)
            return {"available": True, "matched": False, "reason": str(exc)}

    # 9. Clipboard Manager.
    def clipboard_get(self, tk_root):
        return tk_root.clipboard_get()
    def clipboard_set(self, tk_root, value):
        tk_root.clipboard_clear()
        tk_root.clipboard_append(str(value))
        tk_root.update()
        return True

    # 10. Smart Notifications: native Windows toast when available, safe fallback.
    def notify(self, title, message):
        if os.name == "nt":
            try:
                from winotify import Notification
                Notification(app_id="SHEHARYAR JARVIS AI", title=str(title),
                             msg=str(message)).show()
                return True
            except Exception:
                pass
        return False

    # 11. Plugin Store catalogue: discover local plugin modules; does not execute them.
    def plugin_catalog(self, plugin_dir=None):
        folder = Path(plugin_dir or Path(__file__).resolve().parent)
        return sorted(p.stem for p in folder.glob("*plugin*.py") if p.is_file())

    # 12. AI Model Switching: persist selected provider/model for subsequent requests.
    def switch_model(self, provider, model, base_url=None):
        self.settings["provider"] = str(provider)
        self.settings["model"] = str(model)
        if base_url: self.settings["base_url"] = str(base_url)
        return dict(self.settings)

    # 13. Screen Recording: optional mss + opencv; explicit start/stop.
    def start_screen_recording(self, output, fps=8):
        if self._recording: return False
        try:
            import cv2
            import mss
            import numpy as np
        except Exception as exc:
            raise RuntimeError("Screen recording requires opencv-python, mss and numpy") from exc
        target = Path(output).expanduser()
        target.parent.mkdir(parents=True, exist_ok=True)
        fps = max(1, min(int(fps), 20))
        self._recording = True
        def capture():
            writer = None
            try:
                with mss.mss() as screen:
                    monitor = screen.monitors[1]
                    size = (monitor["width"], monitor["height"])
                    writer = cv2.VideoWriter(str(target), cv2.VideoWriter_fourcc(*"mp4v"), fps, size)
                    while self._recording:
                        frame = np.array(screen.grab(monitor))
                        writer.write(cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR))
                        time.sleep(1.0 / fps)
            except Exception as exc:
                self.record_error("screen-recording", exc)
            finally:
                if writer: writer.release()
                self._recording = False
        self._recording_thread = threading.Thread(target=capture, daemon=True, name="JarvisScreenRecorder")
        self._recording_thread.start()
        return True

    def stop_screen_recording(self):
        was_recording = self._recording
        self._recording = False
        if self._recording_thread and self._recording_thread.is_alive():
            self._recording_thread.join(timeout=3)
        return was_recording

    # 14. AI File Search: local indexed text search (not semantic embeddings).
    def search_files(self, query, roots=None, max_files=3000):
        terms = [x for x in re.findall(r"[\w-]+", str(query).casefold()) if x]
        if not terms: return []
        roots = roots or [Path.home() / x for x in ("Desktop", "Documents", "Downloads")]
        results, scanned = [], 0
        for root in roots:
            root = Path(root).expanduser()
            if not root.exists(): continue
            for path in root.rglob("*"):
                if scanned >= max_files: return results
                if not path.is_file() or path.suffix.casefold() not in {".txt", ".md", ".py", ".json", ".csv", ".log"}: continue
                scanned += 1
                try:
                    content = path.read_text(encoding="utf-8", errors="ignore").casefold()
                    score = sum(content.count(term) for term in terms)
                    if score: results.append({"path": str(path), "score": score})
                except OSError: pass
        return sorted(results, key=lambda x: x["score"], reverse=True)[:50]

    # 15. Self-update: check GitHub releases only; installation needs user approval.
    def check_update(self, repo="mehmoodsharyar57-code/Jarvis-Desktop-Voice-Assistant"):
        url = "https://api.github.com/repos/" + repo + "/releases/latest"
        request = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json",
                                                       "User-Agent": "Sheharyar-Jarvis-59King"})
        with urllib.request.urlopen(request, timeout=12) as response:
            data = json.loads(response.read().decode("utf-8"))
        return {"tag": data.get("tag_name"), "name": data.get("name"),
                "url": data.get("html_url"), "assets": [
                    {"name": a.get("name"), "url": a.get("browser_download_url")}
                    for a in data.get("assets", [])]}
    
    def shutdown(self):
        self._stop.set()
        self._recording = False
        self.executor.shutdown(wait=False, cancel_futures=True)
