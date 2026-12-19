"""59 KING Self-Development Lab.

Creates new, separate Python add-ons. It never rewrites existing JARVIS source files.
Generated code is shown and syntax-checked; the user must explicitly approve activation.
"""
import ast
import importlib.util
import json
import re
import threading
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox

APP_DIR = Path(__file__).resolve().parent
DATA_DIR = Path.home() / "Documents" / "Jarvis-Self-Development"
APPROVED_DIR = Path.home() / "AppData" / "Roaming" / "SheharyarJarvis" / "Addons" / "Approved"
DENIED_IMPORTS = {
    "os", "sys", "subprocess", "socket", "ctypes", "requests", "urllib",
    "shutil", "pickle", "marshal", "multiprocessing"
}
DENIED_CALLS = {"eval", "exec", "compile", "open", "__import__", "input", "breakpoint"}


def _extract_code(text):
    value = str(text).strip()
    if value.startswith("```"):
        value = re.sub(r"^```(?:python)?\s*", "", value, count=1, flags=re.I)
        value = re.sub(r"\s*```\s*$", "", value)
    return value.strip()


def validate_addon(source):
    tree = ast.parse(source, filename="59king_generated_addon.py")
    if not any(isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == "register"
               for node in tree.body):
        raise ValueError("Add-on میں لازمی register(app) فنکشن موجود نہیں۔")
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            names = [x.name.split(".")[0] for x in node.names] if isinstance(node, ast.Import) else [(node.module or "").split(".")[0]]
            if any(name in DENIED_IMPORTS for name in names):
                raise ValueError("یہ Add-on ممنوعہ system/network module import کرتا ہے: " + ", ".join(names))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in DENIED_CALLS:
            raise ValueError("یہ Add-on ممنوعہ function call استعمال کرتا ہے: " + node.func.id)
        if isinstance(node, ast.Attribute) and node.attr in {"__class__", "__globals__", "__subclasses__", "__builtins__"}:
            raise ValueError("یہ Add-on restricted Python internals استعمال کرتا ہے۔")
    compile(source, "59king_generated_addon.py", "exec")
    return True


def _ask_model(settings, prompt):
    provider = settings.get("provider", "OpenAI / ChatGPT")
    model = settings.get("model", "gpt-4o-mini")
    key = settings.get("api_key", "")
    system = (
        "You are the additive feature developer for SHEHARYAR JARVIS AI — 59 KING Edition. "
        "Create ONE self-contained Python add-on module only. Return Python source code only, no markdown. "
        "It MUST define register(app). It may add new methods/controls or a new independent capability, "
        "but MUST NOT replace, monkey-patch, edit, delete, rename or change any existing JARVIS function. "
        "Do not access credentials, run shell commands, install packages, modify system settings, or perform network calls. "
        "Use only tkinter and safe standard-library modules. Do not use eval, exec, compile, open, __import__, "
        "os, sys, subprocess, socket, ctypes, requests, urllib, shutil, pickle or marshal. "
        "Keep the feature small, explain errors clearly, and do not claim it was installed. "
        "The register(app) function should add the feature to the app UI and return a short status string. "
        "User-facing labels and messages should be Urdu script where practical."
    )
    if provider == "Google Gemini":
        payload = {
            "system_instruction": {"parts": [{"text": system}]},
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.2}
        }
        url = "https://generativelanguage.googleapis.com/v1beta/models/" + urllib.parse.quote(model, safe="") + ":generateContent?key=" + urllib.parse.quote(key)
        req = urllib.request.Request(url, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=90) as response:
            data = json.loads(response.read().decode())
        return data["candidates"][0]["content"]["parts"][0]["text"]
    if provider == "Claude AI":
        payload = {"model": model, "max_tokens": 5000, "system": system,
                   "messages": [{"role": "user", "content": prompt}]}
        req = urllib.request.Request(
            "https://api.anthropic.com/v1/messages", data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json", "x-api-key": key, "anthropic-version": "2023-06-01"})
        with urllib.request.urlopen(req, timeout=90) as response:
            data = json.loads(response.read().decode())
        return "".join(x.get("text", "") for x in data.get("content", []) if x.get("type") == "text")
    base = (settings.get("base_url", "https://api.openai.com/v1") or "https://api.openai.com/v1").rstrip("/")
    payload = {"model": model, "messages": [{"role": "system", "content": system},
               {"role": "user", "content": prompt}], "temperature": 0.2}
    req = urllib.request.Request(base + "/chat/completions", data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + key})
    with urllib.request.urlopen(req, timeout=90) as response:
        data = json.loads(response.read().decode())
    return data["choices"][0]["message"]["content"]


class SelfDevelopmentWindow:
    def __init__(self, control_center):
        self.center = control_center
        self.app = control_center.app
        self.code = ""
        self.win = tk.Toplevel(control_center.win)
        self.win.title("59 KING — Self-Development Lab")
        self.win.geometry("900x720")
        self.win.transient(control_center.win)
        tk.Label(self.win, text="♛  JARVIS SELF-DEVELOPMENT LAB",
                 font=("Segoe UI", 15, "bold")).pack(pady=10)
        tk.Label(self.win, text="نیا فیچر بیان کریں۔ جاروِس نیا Add-on بنائے گا؛ موجودہ فنکشنز کو نہیں چھیڑے گا۔",
                 wraplength=850).pack(pady=4)
        self.request = tk.Text(self.win, height=4, wrap="word")
        self.request.pack(fill="x", padx=14, pady=8)
        self.output = tk.Text(self.win, wrap="none", font=("Consolas", 9))
        self.output.pack(fill="both", expand=True, padx=14, pady=8)
        bar = tk.Frame(self.win); bar.pack(fill="x", padx=14, pady=8)
        self.generate_button = ttk.Button(bar, text="AI سے نیا فنکشن بنوائیں", command=self.generate)
        self.generate_button.pack(side="left", padx=4)
        ttk.Button(bar, text="Syntax / Safety چیک", command=self.validate).pack(side="left", padx=4)
        ttk.Button(bar, text="منظور شدہ Add-on محفوظ کریں", command=self.save).pack(side="left", padx=4)
        ttk.Button(bar, text="منظور کر کے فعال کریں", command=self.activate).pack(side="left", padx=4)
        tk.Label(self.win, text="حفاظت: Add-on الگ فائل میں ہوگا۔ فعال کرنے سے پہلے کوڈ دیکھیں؛ generated code پھر بھی مکمل sandbox نہیں ہے۔",
                 wraplength=850).pack(pady=5)

    def generate(self):
        prompt = self.request.get("1.0", "end").strip()
        if not prompt:
            messagebox.showwarning("درخواست", "نئے فیچر کی تفصیل لکھیں۔", parent=self.win); return
        settings = getattr(self.app, "settings", {})
        if not settings.get("api_key"):
            messagebox.showwarning("AI رابطہ", "پہلے AI / Plugins میں درست API Key لگائیں۔", parent=self.win); return
        self.generate_button.configure(state="disabled")
        self.output.delete("1.0", "end")
        self.output.insert("end", "AI نیا Add-on تیار کر رہا ہے...")
        def worker():
            try:
                result = _extract_code(_ask_model(settings, prompt))
                validate_addon(result)
                self.code = result
                self.win.after(0, lambda: (self.output.delete("1.0", "end"), self.output.insert("end", result)))
            except Exception as exc:
                msg = str(exc)
                self.win.after(0, lambda: (self.output.delete("1.0", "end"), self.output.insert("end", "خرابی: " + msg)))
            finally:
                self.win.after(0, lambda: self.generate_button.configure(state="normal"))
        threading.Thread(target=worker, daemon=True).start()

    def validate(self):
        self.code = self.output.get("1.0", "end-1c")
        try:
            validate_addon(self.code)
            messagebox.showinfo("Check passed", "Syntax اور بنیادی safety checks کامیاب۔ پھر بھی کوڈ خود پڑھ کر دیکھیں۔", parent=self.win)
        except Exception as exc:
            messagebox.showerror("Check failed", str(exc), parent=self.win)

    def save(self):
        self.code = self.output.get("1.0", "end-1c")
        try:
            validate_addon(self.code)
            DATA_DIR.mkdir(parents=True, exist_ok=True)
            stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            path = DATA_DIR / ("Proposed_Addon_" + stamp + ".py")
            path.write_text(self.code, encoding="utf-8")
            messagebox.showinfo("Proposal saved", "نیا Add-on الگ proposal کے طور پر محفوظ ہوا:\n" + str(path), parent=self.win)
        except Exception as exc:
            messagebox.showerror("Save failed", str(exc), parent=self.win)

    def activate(self):
        self.code = self.output.get("1.0", "end-1c")
        try:
            validate_addon(self.code)
        except Exception as exc:
            messagebox.showerror("Check failed", str(exc), parent=self.win); return
        if not messagebox.askyesno("واضح اجازت", "یہ نیا AI-generated Python کوڈ آپ کے JARVIS کے اندر چلایا جائے گا۔ پہلے کوڈ پڑھ لیں۔ کیا آپ اسے فعال کرنا چاہتے ہیں؟", parent=self.win):
            return
        APPROVED_DIR.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = APPROVED_DIR / ("addon_" + stamp + ".py")
        path.write_text(self.code, encoding="utf-8")
        try:
            spec = importlib.util.spec_from_file_location("jarvis_user_addon_" + stamp, path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            status = module.register(self.app)
            messagebox.showinfo("Add-on activated", "نیا Add-on فعال ہو گیا۔\n" + str(status or path.name), parent=self.win)
        except Exception as exc:
            path.unlink(missing_ok=True)
            messagebox.showerror("Activation failed", "Add-on فعال نہیں ہوا؛ فائل واپس ہٹا دی گئی۔\n" + str(exc), parent=self.win)


def install_self_development(control_center_class):
    original_init = control_center_class.__init__
    if getattr(original_init, "_king_selfdev_wrapped", False):
        return
    def wrapped_init(self, app):
        original_init(self, app)
        self._btn(self.maint_tab, "♛  59 KING Self-Development Lab — New Functions", lambda: SelfDevelopmentWindow(self))
    wrapped_init._king_selfdev_wrapped = True
    control_center_class.__init__ = wrapped_init
