"""Tkinter panel for photo-to-3D, voice cloning, live conversation and GitHub."""
from __future__ import annotations

import os
import subprocess
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from ..avatar.avatar_profiles import AvatarLibrary
from ..avatar.avatar_pipeline import AvatarPipeline
from ..avatar.meshy_client import MeshyClient
from ..github_client import GitHubClient
from ..voice.elevenlabs_client import ElevenLabsClient
from ..voice.live_voice_session import LiveVoiceSession


class AvatarVoiceCenter(tk.Toplevel):
    """Desktop studio; network generation and conversation run off the UI thread."""

    def __init__(self, master: tk.Misc) -> None:
        super().__init__(master)
        self.title("59 KING • Avatar, Voice & GitHub Studio")
        self.geometry("760x760")
        self.minsize(620, 620)
        self.configure(bg="#080b14")
        self.photo_path = tk.StringVar()
        self.model_path = tk.StringVar()
        self.audio_path = tk.StringVar()
        self.avatar_name = tk.StringVar(value="My Avatar")
        self.avatar_id = tk.StringVar(value="avatar_01")
        self.meshy_key = tk.StringVar()
        self.voice_key = tk.StringVar()
        self.voice_name = tk.StringVar(value="My Authorized Voice")
        self.voice_id = tk.StringVar()
        self.speech_text = tk.StringVar(value="السلام علیکم، میں آپ کا JARVIS اسسٹنٹ ہوں۔")
        self.authorized = tk.BooleanVar(value=False)
        self.github_token = tk.StringVar()
        self.language = tk.StringVar(value="ur-PK")
        self.status = tk.StringVar(value="Ready")
        self.live_session: LiveVoiceSession | None = None
        self._build()
        self.protocol("WM_DELETE_WINDOW", self._close)

    def _build(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TLabel", background="#080b14", foreground="#e7f4ff")
        style.configure("TButton", padding=6)
        outer = ttk.Frame(self, padding=12)
        outer.pack(fill="both", expand=True)
        ttk.Label(outer, text="59 KING — AVATAR, VOICE & GITHUB STUDIO",
                  font=("Segoe UI", 14, "bold")).pack(anchor="w", pady=(0, 8))

        avatar = ttk.LabelFrame(outer, text="Photo → 3D Avatar (Meshy GLB)", padding=8)
        avatar.pack(fill="x", pady=4)
        self._entry_row(avatar, "Photo", self.photo_path, self._choose_photo)
        self._entry_row(avatar, "Avatar name", self.avatar_name)
        self._entry_row(avatar, "Avatar ID", self.avatar_id)
        self._entry_row(avatar, "Meshy API key", self.meshy_key, secret=True)
        buttons = ttk.Frame(avatar); buttons.pack(fill="x", pady=(5, 0))
        ttk.Button(buttons, text="Generate 3D avatar (GLB)", command=self._generate_avatar).pack(side="left", padx=3)
        ttk.Button(buttons, text="Choose existing GLB", command=self._choose_model).pack(side="left", padx=3)
        ttk.Button(buttons, text="Open floating 3D viewer", command=self._open_viewer).pack(side="left", padx=3)
        self._entry_row(avatar, "GLB model", self.model_path)

        voice = ttk.LabelFrame(outer, text="Authorized Voice Clone", padding=8)
        voice.pack(fill="x", pady=4)
        self._entry_row(voice, "Reference audio", self.audio_path, self._choose_audio)
        self._entry_row(voice, "Voice name", self.voice_name)
        self._entry_row(voice, "ElevenLabs key", self.voice_key, secret=True)
        ttk.Checkbutton(
            voice,
            text="I own this voice or have the speaker's explicit permission to clone it.",
            variable=self.authorized,
        ).pack(anchor="w", pady=3)
        row = ttk.Frame(voice); row.pack(fill="x")
        ttk.Button(row, text="Create voice clone", command=self._clone_voice).pack(side="left", padx=3)
        self._entry_row(voice, "Voice ID", self.voice_id)
        self._entry_row(voice, "Test speech", self.speech_text)
        ttk.Button(voice, text="Generate test speech", command=self._synthesize).pack(anchor="e", pady=3)

        live = ttk.LabelFrame(outer, text="Live JARVIS Conversation — ChatGPT / Gemini / Grok", padding=8)
        live.pack(fill="x", pady=4)
        self._entry_row(live, "Language", self.language)
        row = ttk.Frame(live); row.pack(fill="x", pady=4)
        ttk.Button(row, text="Start live conversation", command=self._start_live).pack(side="left", padx=3)
        ttk.Button(row, text="Stop / interrupt speech", command=self._stop_live).pack(side="left", padx=3)
        ttk.Label(live, text="Uses the AI provider configured in JARVIS Settings and speaks through the selected ElevenLabs voice.").pack(anchor="w")

        github = ttk.LabelFrame(outer, text="GitHub Connection", padding=8)
        github.pack(fill="x", pady=4)
        self._entry_row(github, "GitHub token", self.github_token, secret=True)
        ttk.Button(github, text="Test GitHub connection", command=self._test_github).pack(anchor="e", pady=3)

        ttk.Label(outer, textvariable=self.status, foreground="#58d6ff",
                  wraplength=700).pack(anchor="w", pady=7)
        ttk.Label(
            outer,
            text="3D note: this viewer displays GLB and plays embedded rig animations when present. A static Meshy GLB still needs a rigging/animation source for full face, lip and body motion.",
            wraplength=700,
        ).pack(anchor="w", pady=(2, 0))

    def _entry_row(self, parent, label, variable, browse=None, secret=False) -> None:
        row = ttk.Frame(parent)
        row.pack(fill="x", pady=2)
        ttk.Label(row, text=label, width=17).pack(side="left")
        entry = ttk.Entry(row, textvariable=variable, show="*" if secret else "")
        entry.pack(side="left", fill="x", expand=True, padx=5)
        if browse:
            ttk.Button(row, text="Browse", command=browse).pack(side="right")

    def _choose_photo(self) -> None:
        path = filedialog.askopenfilename(parent=self, title="Choose avatar photo",
            filetypes=[("Images", "*.png *.jpg *.jpeg *.webp")])
        if path:
            self.photo_path.set(path)

    def _choose_audio(self) -> None:
        path = filedialog.askopenfilename(parent=self, title="Choose authorized voice reference",
            filetypes=[("Audio", "*.wav *.mp3 *.m4a *.ogg *.flac"), ("All files", "*.*")])
        if path:
            self.audio_path.set(path)

    def _choose_model(self) -> None:
        path = filedialog.askopenfilename(parent=self, title="Choose GLB avatar",
            filetypes=[("GLB model", "*.glb")])
        if path:
            self.model_path.set(path)

    def _run(self, label: str, job) -> None:
        self.status.set(label)
        def worker():
            try:
                result = job()
                self.after(0, lambda value=str(result): self.status.set("Completed: " + value))
                self.after(0, lambda value=str(result): messagebox.showinfo("JARVIS", value, parent=self))
            except Exception as exc:
                message = str(exc)
                self.after(0, lambda value=message: self.status.set("Failed: " + value))
                self.after(0, lambda value=message: messagebox.showerror("JARVIS", value, parent=self))
        threading.Thread(target=worker, daemon=True).start()

    def _generate_avatar(self) -> None:
        photo, key = self.photo_path.get().strip(), self.meshy_key.get().strip()
        avatar_id, name = self.avatar_id.get().strip(), self.avatar_name.get().strip()
        if not all((photo, key, avatar_id, name)):
            messagebox.showwarning("Missing information", "Photo, Meshy key, avatar name and ID are required.", parent=self)
            return
        def job():
            root = Path(os.getenv("APPDATA", str(Path.home()))) / "SheharyarJarvis" / "avatars"
            library = AvatarLibrary(root)
            profile = AvatarPipeline(library, MeshyClient(key)).generate_avatar_from_photo(photo, avatar_id, name)
            self.after(0, lambda: self.model_path.set(profile.model_path))
            return f"GLB saved: {profile.model_path}"
        self._run("Generating 3D avatar…", job)

    def _open_viewer(self) -> None:
        model = self.model_path.get().strip()
        if not model or not Path(model).is_file():
            messagebox.showwarning("GLB required", "پہلے تصویر سے GLB بنائیں یا موجودہ GLB منتخب کریں۔", parent=self)
            return
        try:
            if getattr(sys, "frozen", False):
                command = [sys.executable, "--avatar-viewer", model]
            else:
                entry = Path(__file__).resolve().parents[2] / "jarvis_ai.py"
                command = [sys.executable, str(entry), "--avatar-viewer", model]
            subprocess.Popen(command, cwd=str(Path(model).parent))
            self.status.set("3D viewer launched. If it fails, check Panda3D dependencies and model rig.")
        except Exception as exc:
            messagebox.showerror("3D Viewer", str(exc), parent=self)

    def _clone_voice(self) -> None:
        audio, key, name = self.audio_path.get().strip(), self.voice_key.get().strip(), self.voice_name.get().strip()
        if not self.authorized.get():
            messagebox.showwarning("Authorization required", "اپنی آواز یا اجازت یافتہ آواز کی تصدیق کریں۔", parent=self)
            return
        if not all((audio, key, name)):
            messagebox.showwarning("Missing information", "Audio, ElevenLabs key and voice name are required.", parent=self)
            return
        def job():
            voice_id = ElevenLabsClient(key).clone_voice(
                name, [audio], speaker_authorized=True,
                consent_statement="User confirmed ownership or explicit speaker permission in JARVIS UI.",
            )
            self.after(0, lambda: self.voice_id.set(voice_id))
            return "Authorized voice clone created. Voice ID: " + voice_id
        self._run("Creating authorized voice clone…", job)

    def _synthesize(self) -> None:
        key, voice_id, text = self.voice_key.get().strip(), self.voice_id.get().strip(), self.speech_text.get().strip()
        if not all((key, voice_id, text)):
            messagebox.showwarning("Missing information", "ElevenLabs key, Voice ID and test text are required.", parent=self)
            return
        def job():
            output = Path(os.getenv("APPDATA", str(Path.home()))) / "SheharyarJarvis" / "voice_output" / "jarvis_voice.mp3"
            return "Speech audio saved: " + str(ElevenLabsClient(key).synthesize(voice_id, text, output))
        self._run("Generating JARVIS voice…", job)

    def _start_live(self) -> None:
        if self.live_session:
            messagebox.showinfo("Live Voice", "Live conversation is already running.", parent=self)
            return
        settings = getattr(self.master, "settings", {})
        provider = settings.get("provider", "OpenAI / ChatGPT")
        api_key = settings.get("api_key", "")
        model = settings.get("model", "")
        base_url = settings.get("base_url", "https://api.openai.com/v1")
        if not api_key or not model:
            messagebox.showwarning("AI connection required", "JARVIS Settings میں ChatGPT، Gemini یا Grok کی API key اور model سیٹ کریں۔", parent=self)
            return
        def status(message: str) -> None:
            self.after(0, lambda value=message: self.status.set(value))
        def transcript(heard: str, reply: str) -> None:
            status("آپ: " + heard + " | JARVIS: " + reply[:220])
        try:
            self.live_session = LiveVoiceSession(
                provider=provider, model=model, api_key=api_key, base_url=base_url,
                voice_api_key=self.voice_key.get().strip(), voice_id=self.voice_id.get().strip(),
                language=self.language.get().strip() or "ur-PK",
                on_status=status, on_text=transcript,
            )
            self.live_session.start()
        except Exception as exc:
            self.live_session = None
            messagebox.showerror("Live Voice", str(exc), parent=self)

    def _stop_live(self) -> None:
        if self.live_session:
            self.live_session.stop()
            self.live_session = None
        self.status.set("Live conversation stopped.")

    def _test_github(self) -> None:
        token = self.github_token.get().strip()
        if not token:
            messagebox.showwarning("GitHub token", "GitHub Personal Access Token درج کریں۔", parent=self)
            return
        def job():
            user = GitHubClient(token).test_connection()
            return "GitHub connected: @" + user.get("login", "unknown")
        self._run("Testing GitHub connection…", job)

    def _close(self) -> None:
        self._stop_live()
        self.destroy()
