"""Tkinter panel for generating 3D avatars and authorized voice profiles."""
from __future__ import annotations

import os
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from ..avatar.avatar_profiles import AvatarLibrary
from ..avatar.avatar_pipeline import AvatarPipeline
from ..avatar.meshy_client import MeshyClient
from ..voice.elevenlabs_client import ElevenLabsClient


class AvatarVoiceCenter(tk.Toplevel):
    """Small desktop panel that runs generation jobs off the UI thread."""

    def __init__(self, master: tk.Misc) -> None:
        super().__init__(master)
        self.title("59 KING • Avatar & Voice Studio")
        self.geometry("680x560")
        self.minsize(580, 480)
        self.configure(bg="#080b14")
        self.photo_path = tk.StringVar()
        self.audio_path = tk.StringVar()
        self.avatar_name = tk.StringVar(value="My Avatar")
        self.avatar_id = tk.StringVar(value="avatar_01")
        self.meshy_key = tk.StringVar()
        self.voice_key = tk.StringVar()
        self.voice_name = tk.StringVar(value="My Authorized Voice")
        self.voice_id = tk.StringVar()
        self.speech_text = tk.StringVar(value="السلام علیکم، میں آپ کا JARVIS اسسٹنٹ ہوں۔")
        self.authorized = tk.BooleanVar(value=False)
        self.status = tk.StringVar(value="Ready")
        self._build()

    def _build(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TLabel", background="#080b14", foreground="#e7f4ff")
        style.configure("TButton", padding=6)
        outer = ttk.Frame(self, padding=14)
        outer.pack(fill="both", expand=True)
        ttk.Label(outer, text="59 KING — AVATAR & VOICE STUDIO",
                  font=("Segoe UI", 15, "bold")).pack(anchor="w", pady=(0, 10))

        avatar = ttk.LabelFrame(outer, text="Photo → 3D Avatar (Meshy)", padding=10)
        avatar.pack(fill="x", pady=5)
        self._entry_row(avatar, "Photo", self.photo_path, self._choose_photo)
        self._entry_row(avatar, "Avatar name", self.avatar_name)
        self._entry_row(avatar, "Avatar ID", self.avatar_id)
        self._entry_row(avatar, "Meshy API key", self.meshy_key, secret=True)
        ttk.Button(avatar, text="Generate 3D avatar (GLB)",
                   command=self._generate_avatar).pack(anchor="e", pady=(7, 0))

        voice = ttk.LabelFrame(outer, text="Reference Audio → Authorized Voice Clone", padding=10)
        voice.pack(fill="x", pady=8)
        self._entry_row(voice, "Reference audio", self.audio_path, self._choose_audio)
        self._entry_row(voice, "Voice name", self.voice_name)
        self._entry_row(voice, "ElevenLabs API key", self.voice_key, secret=True)
        ttk.Checkbutton(
            voice,
            text="I own this voice or have the speaker's explicit permission to clone it.",
            variable=self.authorized,
        ).pack(anchor="w", pady=4)
        ttk.Button(voice, text="Create authorized voice clone",
                   command=self._clone_voice).pack(anchor="e", pady=(4, 0))

        speech = ttk.LabelFrame(outer, text="Speak with selected cloned voice", padding=10)
        speech.pack(fill="x", pady=5)
        self._entry_row(speech, "Voice ID", self.voice_id)
        self._entry_row(speech, "Text", self.speech_text)
        ttk.Button(speech, text="Generate speech audio",
                   command=self._synthesize).pack(anchor="e", pady=(5, 0))
        ttk.Label(outer, textvariable=self.status, foreground="#58d6ff").pack(anchor="w", pady=8)
        ttk.Label(
            outer,
            text="Note: This panel generates a GLB and voice audio. Live 3D rendering, rigging, lip-sync and floating desktop animation are separate runtime components.",
            wraplength=630,
        ).pack(anchor="w", pady=(4, 0))

    def _entry_row(self, parent, label, variable, browse=None, secret=False) -> None:
        row = ttk.Frame(parent)
        row.pack(fill="x", pady=3)
        ttk.Label(row, text=label, width=16).pack(side="left")
        entry = ttk.Entry(row, textvariable=variable, show="*" if secret else "")
        entry.pack(side="left", fill="x", expand=True, padx=5)
        if browse:
            ttk.Button(row, text="Browse", command=browse).pack(side="right")

    def _choose_photo(self) -> None:
        path = filedialog.askopenfilename(
            parent=self, title="Choose avatar photo",
            filetypes=[("Images", "*.png *.jpg *.jpeg *.webp")],
        )
        if path:
            self.photo_path.set(path)

    def _choose_audio(self) -> None:
        path = filedialog.askopenfilename(
            parent=self, title="Choose authorized voice reference",
            filetypes=[("Audio", "*.wav *.mp3 *.m4a *.ogg *.flac"), ("All files", "*.*")],
        )
        if path:
            self.audio_path.set(path)

    def _busy(self, message: str) -> None:
        self.status.set(message)

    def _run(self, label: str, job) -> None:
        self._busy(label)
        def worker():
            try:
                result = job()
                self.after(0, lambda: self._busy("Completed: " + str(result)))
                self.after(0, lambda: messagebox.showinfo("JARVIS", str(result), parent=self))
            except Exception as exc:
                message = str(exc)
                self.after(0, lambda m=message: self._busy("Failed: " + m))
                self.after(0, lambda m=message: messagebox.showerror("JARVIS", m, parent=self))
        threading.Thread(target=worker, daemon=True).start()

    def _generate_avatar(self) -> None:
        photo = self.photo_path.get().strip()
        key = self.meshy_key.get().strip()
        avatar_id = self.avatar_id.get().strip()
        name = self.avatar_name.get().strip()
        if not all((photo, key, avatar_id, name)):
            messagebox.showwarning("Missing information", "Photo, API key, avatar name and ID are required.", parent=self)
            return
        def job():
            root = Path(os.getenv("APPDATA", str(Path.home()))) / "SheharyarJarvis" / "avatars"
            library = AvatarLibrary(root)
            pipeline = AvatarPipeline(library, MeshyClient(key))
            profile = pipeline.generate_avatar_from_photo(photo, avatar_id, name)
            return f"3D model generated and saved: {profile.model_path}"
        self._run("Generating 3D avatar…", job)

    def _clone_voice(self) -> None:
        audio = self.audio_path.get().strip()
        key = self.voice_key.get().strip()
        name = self.voice_name.get().strip()
        if not self.authorized.get():
            messagebox.showwarning("Authorization required", "Confirm ownership or explicit speaker permission first.", parent=self)
            return
        if not all((audio, key, name)):
            messagebox.showwarning("Missing information", "Audio, API key and voice name are required.", parent=self)
            return
        def job():
            client = ElevenLabsClient(key)
            voice_id = client.clone_voice(
                name, [audio], speaker_authorized=True,
                consent_statement="User confirmed ownership or explicit speaker permission in the JARVIS UI.",
            )
            self.after(0, lambda: self.voice_id.set(voice_id))
            return f"Voice clone created. Voice ID: {voice_id}"
        self._run("Creating authorized voice clone…", job)

    def _synthesize(self) -> None:
        key = self.voice_key.get().strip()
        voice_id = self.voice_id.get().strip()
        text = self.speech_text.get().strip()
        if not all((key, voice_id, text)):
            messagebox.showwarning("Missing information", "API key, voice ID and text are required.", parent=self)
            return
        def job():
            output = Path(os.getenv("APPDATA", str(Path.home()))) / "SheharyarJarvis" / "voice_output" / "jarvis_voice.mp3"
            path = ElevenLabsClient(key).synthesize(voice_id, text, output)
            return f"Speech audio saved: {path}"
        self._run("Generating speech…", job)
