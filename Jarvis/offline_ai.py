"""Local offline AI and speech services for 59 KING JARVIS.

Chat uses a locally running Ollama server; speech recognition uses an optional
local Vosk model. No cloud request is made by these functions.
"""
from __future__ import annotations
import json
import urllib.request
from pathlib import Path

class OfflineAIClient:
    def __init__(self, base_url="http://127.0.0.1:11434", model="qwen2.5:0.5b", timeout=120):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout

    def list_models(self):
        req = urllib.request.Request(self.base_url + "/api/tags")
        with urllib.request.urlopen(req, timeout=5) as response:
            data = json.loads(response.read().decode("utf-8"))
        return [item.get("name", "") for item in data.get("models", []) if item.get("name")]

    def chat(self, messages, system=None):
        items = []
        if system:
            items.append({"role": "system", "content": system})
        items.extend({"role": m["role"], "content": str(m["content"])} for m in messages[-12:]
                     if m.get("role") in ("user", "assistant"))
        payload = {"model": self.model, "messages": items, "stream": False,
                   "options": {"temperature": 0.35, "num_ctx": 2048}}
        req = urllib.request.Request(self.base_url + "/api/chat",
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=self.timeout) as response:
            data = json.loads(response.read().decode("utf-8"))
        answer = data.get("message", {}).get("content", "").strip()
        if not answer:
            raise RuntimeError("مقامی AI ماڈل نے جواب نہیں دیا۔")
        return answer

    @staticmethod
    def transcribe_vosk(model_path, seconds=7, samplerate=16000):
        path = Path(model_path).expanduser()
        if not path.is_dir():
            raise RuntimeError("Vosk کا مقامی اردو/کثیر لسانی ماڈل فولڈر منتخب کریں۔")
        try:
            import sounddevice as sd
            import numpy as np
            from vosk import Model, KaldiRecognizer
        except Exception as exc:
            raise RuntimeError("آف لائن آواز کے لیے vosk، sounddevice اور numpy درکار ہیں۔") from exc
        audio = sd.rec(int(seconds * samplerate), samplerate=samplerate, channels=1, dtype="int16")
        sd.wait()
        recognizer = KaldiRecognizer(Model(str(path)), samplerate)
        recognizer.AcceptWaveform(np.asarray(audio).tobytes())
        result = json.loads(recognizer.FinalResult())
        text = result.get("text", "").strip()
        if not text:
            raise RuntimeError("آف لائن آواز سمجھ نہیں آئی؛ دوبارہ بولیں۔")
        return text
