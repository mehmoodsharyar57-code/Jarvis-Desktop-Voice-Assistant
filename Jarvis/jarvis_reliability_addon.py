"""Additive reliability patch for SHEHARYAR JARVIS AI — 59 KING Edition.
Existing feature implementations remain in jarvis_ai.py; this module only replaces
the speech worker and update-check entry point at runtime.
"""
import hashlib
import json
import os
import subprocess
import threading
import urllib.request
from pathlib import Path
from tkinter import messagebox, ttk
import tkinter as tk

VERSION = "1.0.10"  # Installed version reported for the current Windows build
REPO_API = "https://api.github.com/repos/mehmoodsharyar57-code/Jarvis-Desktop-Voice-Assistant"


def _speech_worker(self):
    """Initialize speech on its owning thread and fall back to Windows SAPI."""
    engine = None
    com_initialized = False
    try:
        if os.name == "nt":
            try:
                import pythoncom
                pythoncom.CoInitialize()
                com_initialized = True
            except Exception:
                pass
        try:
            import pyttsx3
            engine = pyttsx3.init("sapi5" if os.name == "nt" else None)
            engine.setProperty("rate", 175)
            engine.setProperty("volume", 1.0)
        except Exception as exc:
            try:
                self.after(0, lambda e=str(exc): self.log_line("VOICE INIT ERROR: " + e))
            except Exception:
                pass

        while True:
            phrase = self.speech_queue.get()
            try:
                if phrase is None:
                    return
                spoken = str(phrase).strip()
                if not spoken:
                    continue
                if engine is not None:
                    try:
                        engine.say(spoken)
                        engine.runAndWait()
                        continue
                    except Exception as exc:
                        try:
                            engine.stop()
                        except Exception:
                            pass
                        engine = None
                        self.after(0, lambda e=str(exc): self.log_line("VOICE FALLBACK: " + e))
                if os.name == "nt":
                    # Windows built-in SAPI fallback; no extra package or API key required.
                    safe = spoken.replace("'", "''")
                    script = (
                        "Add-Type -AssemblyName System.Speech; "
                        "$v = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
                        "$v.Rate = 0; $v.Volume = 100; "
                        "$v.Speak('" + safe + "'); $v.Dispose()"
                    )
                    subprocess.run(
                        ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", script],
                        stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                        timeout=90, check=True
                    )
                else:
                    try:
                        self.after(0, lambda: self.log_line("VOICE ERROR: speech engine unavailable."))
                    except Exception:
                        pass
            except Exception as exc:
                try:
                    self.after(0, lambda e=str(exc): self.log_line("VOICE ERROR: " + e))
                except Exception:
                    pass
            finally:
                self.speech_queue.task_done()
    finally:
        if engine is not None:
            try:
                engine.stop()
            except Exception:
                pass
        if com_initialized:
            try:
                import pythoncom
                pythoncom.CoUninitialize()
            except Exception:
                pass


def _check_for_updates(self):
    """Check a real GitHub Release and offer its verified Windows EXE."""
    self.status.set("اپ ڈیٹ چیک ہو رہی ہے...")
    def worker():
        try:
            req = urllib.request.Request(
                REPO_API + "/releases/latest",
                headers={"Accept": "application/vnd.github+json", "User-Agent": "59-KING-Jarvis"}
            )
            with urllib.request.urlopen(req, timeout=20) as response:
                release = json.loads(response.read().decode("utf-8"))
            tag = str(release.get("tag_name", "")).strip()
            assets = release.get("assets", [])
            asset = next((a for a in assets if a.get("name", "").lower().endswith(".exe")), None)
            if not tag or not asset or not asset.get("browser_download_url"):
                raise RuntimeError("GitHub پر ابھی قابلِ ڈاؤنلوڈ Windows EXE والا Release موجود نہیں۔")
            latest = tag.lstrip("vV")
            def version_key(value):
                parts = []
                for item in value.split("."):
                    digits = "".join(ch for ch in item if ch.isdigit())
                    parts.append(int(digits or 0))
                return tuple(parts)
            current = VERSION
            newer = version_key(latest) > version_key(current)
            self.after(0, lambda: self._show_king_update(release, asset, current, latest, newer))
        except Exception as exc:
            message = str(exc)
            self.after(0, lambda m=message: messagebox.showerror("JARVIS Update", m, parent=self))
        finally:
            self.after(0, lambda: self.status.set("Ready"))
    threading.Thread(target=worker, daemon=True).start()


def _show_king_update(self, release, asset, current, latest, newer):
    win = tk.Toplevel(self)
    win.title("59 KING — Software Update")
    win.geometry("480x250")
    win.transient(self)
    win.grab_set()
    tk.Label(win, text="♛  SHEHARYAR JARVIS AI — 59 KING",
             font=("Segoe UI", 13, "bold")).pack(pady=(18, 8))
    state = "نیا اپ ڈیٹ دستیاب ہے" if newer else "آپ کا ورژن تازہ ترین یا اس سے نیا ہے"
    tk.Label(win, text=state, font=("Segoe UI", 11, "bold")).pack(pady=4)
    tk.Label(win, text=f"Installed: {current}     Latest: {latest}").pack(pady=4)
    tk.Label(win, text=asset.get("name", "Windows EXE"), wraplength=420).pack(pady=4)
    def download():
        button.configure(state="disabled", text="Downloading...")
        def work():
            try:
                url = asset["browser_download_url"]
                req = urllib.request.Request(url, headers={"User-Agent": "59-KING-Jarvis"})
                with urllib.request.urlopen(req, timeout=120) as response:
                    data = response.read()
                digest = hashlib.sha256(data).hexdigest()
                expected = str(asset.get("digest") or "")
                if expected.startswith("sha256:") and expected.split(":", 1)[1].lower() != digest.lower():
                    raise RuntimeError("SHA-256 تصدیق ناکام؛ فائل محفوظ نہیں کی گئی۔")
                target_dir = Path.home() / "Downloads"
                target_dir.mkdir(parents=True, exist_ok=True)
                target = target_dir / asset["name"]
                if target.exists():
                    target = target.with_name(target.stem + "_update" + target.suffix)
                target.write_bytes(data)
                self.after(0, lambda: messagebox.showinfo(
                    "Download complete", "اپ ڈیٹ ڈاؤنلوڈ ہو گئی۔ انسٹال کرنے سے پہلے موجودہ JARVIS بند کریں۔\n\n" + str(target), parent=win))
                self.after(0, win.destroy)
            except Exception as exc:
                msg = str(exc)
                self.after(0, lambda m=msg: messagebox.showerror("Download failed", m, parent=win))
                self.after(0, lambda: button.configure(state="normal", text="Download Now"))
        threading.Thread(target=work, daemon=True).start()
    button = ttk.Button(win, text="Download Now", command=download)
    button.pack(pady=14)
    ttk.Button(win, text="Open GitHub Release", command=lambda: __import__("webbrowser").open(release.get("html_url", ""))).pack()
    ttk.Button(win, text="Close", command=win.destroy).pack(pady=5)


def install(app_class):
    """Install additive overrides before the Tk application starts."""
    app_class._speech_worker = _speech_worker
    app_class.check_for_updates = _check_for_updates
    app_class._show_king_update = _show_king_update
    # Add the new self-development UI without replacing existing control-center methods.
    try:
        from advanced_control_center import AdvancedControlCenter
        from jarvis_self_development import install_self_development
        install_self_development(AdvancedControlCenter)
    except Exception as exc:
        print("JARVIS self-development add-on could not load:", exc)

    # Load Web + PC Agent as a separate additive module.
    try:
        from jarvis_web_pc_agent import install as install_web_pc_agent
        install_web_pc_agent(app_class)
    except Exception as exc:
        print("JARVIS Web + PC Agent could not load:", exc)
