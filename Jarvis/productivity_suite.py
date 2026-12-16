"""Additive productivity suite for SHEHARYAR JARVIS AI — 59 KING Edition.

All data is stored under %APPDATA%/SheharyarJarvis. No existing Jarvis feature
is replaced. Destructive/system-wide actions are deliberately not automated.
"""
import os
import sys
import json
import time
import shutil
import threading
import subprocess
import webbrowser
import tempfile
import zipfile
import ctypes
import ctypes.wintypes
from pathlib import Path
from datetime import datetime
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog

try:
    import psutil
except Exception:
    psutil = None

APP_DIR = Path(os.getenv("APPDATA", str(Path.home()))) / "SheharyarJarvis"
DATA_DIR = APP_DIR / "Productivity"
DATA_DIR.mkdir(parents=True, exist_ok=True)
TASKS_FILE = DATA_DIR / "tasks.json"
HISTORY_FILE = DATA_DIR / "command_history.json"
CLIP_FILE = DATA_DIR / "clipboard_history.json"
PREFS_FILE = DATA_DIR / "preferences.json"


def _read_json(path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def _write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(str(tmp), str(path))


class ProductivitySuite:
    """Optional UI module opened from Advanced Control Center."""
    def __init__(self, app):
        self.app = app
        self.stop_event = threading.Event()
        self.executor_threads = []
        self.undo_stack = []
        self.redo_stack = []
        self.tasks = _read_json(TASKS_FILE, [])
        self.history = _read_json(HISTORY_FILE, [])
        self.clip_history = _read_json(CLIP_FILE, [])
        self.prefs = _read_json(PREFS_FILE, {"offline_mode": False, "wake_word": "jarvis"})
        self.win = tk.Toplevel(app)
        self.win.title("59 KING • Productivity Suite")
        self.win.geometry("900x720")
        self.win.configure(bg="#09080b")
        self.win.protocol("WM_DELETE_WINDOW", self.close)
        tk.Label(self.win, text="♛  59 KING PRODUCTIVITY SUITE", bg="#09080b",
                 fg="#f2bd55", font=("Segoe UI", 16, "bold")).pack(pady=10)
        self.status = tk.StringVar(value="تیار — خطرناک تبدیلی خودکار نہیں ہوگی۔")
        tk.Label(self.win, textvariable=self.status, bg="#09080b", fg="#48df8a",
                 font=("Segoe UI", 10)).pack(fill="x", padx=12, pady=4)
        tabs = ttk.Notebook(self.win)
        tabs.pack(fill="both", expand=True, padx=12, pady=10)
        self.tabs = {}
        for key, label in [
            ("tasks", "Task Planner"), ("clipboard", "Clipboard"),
            ("system", "System Monitor"), ("history", "Command History"),
            ("voice", "Offline / Wake Word"), ("email", "Email Assistant"),
            ("calendar", "Calendar"), ("security", "Security / Backup")]:
            frame = tk.Frame(tabs, bg="#100b0e")
            tabs.add(frame, text=label)
            self.tabs[key] = frame
        self._build_tasks()
        self._build_clipboard()
        self._build_system()
        self._build_history()
        self._build_voice()
        self._build_email()
        self._build_calendar()
        self._build_security()
        self._monitor_tick()

    def _button(self, parent, text, command):
        ttk.Button(parent, text=text, command=command).pack(fill="x", padx=14, pady=4)

    def _entry(self, parent, label, default=""):
        row = tk.Frame(parent, bg="#100b0e")
        row.pack(fill="x", padx=14, pady=5)
        tk.Label(row, text=label, width=20, anchor="w", bg="#100b0e",
                 fg="#f2bd55").pack(side="left")
        value = tk.StringVar(value=default)
        ttk.Entry(row, textvariable=value).pack(side="left", fill="x", expand=True)
        return value

    # 1 Smart Task Planner + 2 Multi-tasking + 12 scoped Undo/Redo
    def _build_tasks(self):
        p = self.tabs["tasks"]
        tk.Label(p, text="کام شامل کریں؛ تاریخ/ترجیح کے مطابق فہرست ترتیب دی جائے گی۔",
                 bg="#100b0e", fg="#f2bd55").pack(pady=8)
        self.task_text = self._entry(p, "کام")
        self.task_due = self._entry(p, "آخری تاریخ (اختیاری)")
        self.task_priority = tk.StringVar(value="Normal")
        ttk.Combobox(p, textvariable=self.task_priority,
                     values=["High", "Normal", "Low"], state="readonly").pack(fill="x", padx=14, pady=4)
        row = tk.Frame(p, bg="#100b0e"); row.pack(fill="x", padx=14)
        ttk.Button(row, text="Add task", command=self.add_task).pack(side="left", expand=True, fill="x", padx=3)
        ttk.Button(row, text="Complete selected", command=self.complete_task).pack(side="left", expand=True, fill="x", padx=3)
        ttk.Button(row, text="Undo", command=self.undo).pack(side="left", expand=True, fill="x", padx=3)
        ttk.Button(row, text="Redo", command=self.redo).pack(side="left", expand=True, fill="x", padx=3)
        self.task_list = tk.Listbox(p, bg="#09080b", fg="#f4e8d0", selectbackground="#741820")
        self.task_list.pack(fill="both", expand=True, padx=14, pady=8)
        ttk.Button(p, text="Run selected safe task in background (multi-task)", command=self.run_selected_task).pack(fill="x", padx=14, pady=4)
        self.refresh_tasks()

    def _snapshot_tasks(self):
        self.undo_stack.append(json.loads(json.dumps(self.tasks)))
        self.undo_stack = self.undo_stack[-30:]
        self.redo_stack.clear()

    def add_task(self):
        title = self.task_text.get().strip()
        if not title:
            messagebox.showinfo("Task", "پہلے کام لکھیں۔", parent=self.win); return
        self._snapshot_tasks()
        self.tasks.append({"title": title, "due": self.task_due.get().strip(),
                           "priority": self.task_priority.get(), "done": False,
                           "created": datetime.now().isoformat(timespec="seconds")})
        _write_json(TASKS_FILE, self.tasks)
        self.task_text.set(""); self.task_due.set(""); self.refresh_tasks()
        self.status.set("کام محفوظ ہو گیا۔")

    def refresh_tasks(self):
        self.task_list.delete(0, "end")
        order = {"High": 0, "Normal": 1, "Low": 2}
        self.tasks.sort(key=lambda t: (t.get("done", False), order.get(t.get("priority"), 1), t.get("due", "")))
        for t in self.tasks:
            mark = "✓" if t.get("done") else "○"
            self.task_list.insert("end", f"{mark} [{t.get('priority')}] {t.get('title')}  {t.get('due','')}")
        _write_json(TASKS_FILE, self.tasks)

    def complete_task(self):
        sel = self.task_list.curselection()
        if not sel: return
        visible = sorted(self.tasks, key=lambda t: (t.get("done", False),
                         {"High":0,"Normal":1,"Low":2}.get(t.get("priority"),1), t.get("due","")))
        task = visible[sel[0]]
        self._snapshot_tasks()
        task["done"] = not task.get("done", False)
        self.refresh_tasks()

    def undo(self):
        if not self.undo_stack:
            self.status.set("Undo کے لیے کوئی حالیہ Task Planner تبدیلی نہیں۔"); return
        self.redo_stack.append(json.loads(json.dumps(self.tasks)))
        self.tasks = self.undo_stack.pop()
        self.refresh_tasks()

    def redo(self):
        if not self.redo_stack:
            self.status.set("Redo کے لیے کوئی واپس کی گئی تبدیلی نہیں۔"); return
        self.undo_stack.append(json.loads(json.dumps(self.tasks)))
        self.tasks = self.redo_stack.pop()
        self.refresh_tasks()

    def run_selected_task(self):
        sel = self.task_list.curselection()
        if not sel: return
        visible = sorted(self.tasks, key=lambda t: (t.get("done", False),
                         {"High":0,"Normal":1,"Low":2}.get(t.get("priority"),1), t.get("due","")))
        task = visible[sel[0]]
        if task.get("done"): return
        if self.stop_event.is_set():
            self.status.set("Emergency Stop فعال ہے؛ پہلے Resume دبائیں۔"); return
        # Safe task execution is limited to opening a URL explicitly provided by the user.
        value = task["title"].strip()
        if value.startswith(("https://", "http://")):
            thread = threading.Thread(target=self._background_open_url, args=(value,), daemon=True)
            self.executor_threads.append(thread); thread.start()
            self.status.set("کام background میں شروع ہوا۔")
        else:
            self.status.set("یہ کام فہرست میں ہے؛ Jarvis اسے خودکار طور پر نہیں کرے گا۔")

    def _background_open_url(self, url):
        if not self.stop_event.is_set():
            webbrowser.open(url)

    # 5 Clipboard manager
    def _build_clipboard(self):
        p = self.tabs["clipboard"]
        tk.Label(p, text="Clipboard history صرف اسی وقت محفوظ ہوتی ہے جب آپ Capture دبائیں۔",
                 bg="#100b0e", fg="#f2bd55").pack(pady=8)
        self.clip_list = tk.Listbox(p, bg="#09080b", fg="#f4e8d0", selectbackground="#741820")
        self.clip_list.pack(fill="both", expand=True, padx=14, pady=8)
        row = tk.Frame(p, bg="#100b0e"); row.pack(fill="x", padx=14)
        ttk.Button(row, text="Capture clipboard", command=self.capture_clipboard).pack(side="left", expand=True, fill="x", padx=3)
        ttk.Button(row, text="Copy selected back", command=self.restore_clipboard).pack(side="left", expand=True, fill="x", padx=3)
        ttk.Button(row, text="Clear history", command=self.clear_clipboard_history).pack(side="left", expand=True, fill="x", padx=3)
        self.refresh_clipboard()

    def refresh_clipboard(self):
        self.clip_list.delete(0, "end")
        for item in reversed(self.clip_history[-100:]):
            self.clip_list.insert("end", item.get("text", "").replace("\n", " ")[:160])

    def capture_clipboard(self):
        try:
            value = self.win.clipboard_get()
        except Exception:
            messagebox.showinfo("Clipboard", "Clipboard خالی ہے یا ٹیکسٹ نہیں ہے۔", parent=self.win); return
        if value and (not self.clip_history or self.clip_history[-1].get("text") != value):
            self.clip_history.append({"text": value, "time": datetime.now().isoformat(timespec="seconds")})
            self.clip_history = self.clip_history[-100:]
            _write_json(CLIP_FILE, self.clip_history); self.refresh_clipboard()

    def restore_clipboard(self):
        sel = self.clip_list.curselection()
        if not sel: return
        index = len(self.clip_history) - 1 - sel[0]
        value = self.clip_history[index]["text"]
        self.win.clipboard_clear(); self.win.clipboard_append(value)
        self.status.set("منتخب متن Clipboard میں واپس رکھ دیا۔")

    def clear_clipboard_history(self):
        if messagebox.askyesno("Confirm", "کیا محفوظ Clipboard history صاف کرنی ہے؟", parent=self.win):
            self.clip_history = []; _write_json(CLIP_FILE, self.clip_history); self.refresh_clipboard()

    # 9 System monitor
    def _build_system(self):
        p = self.tabs["system"]
        self.cpu_var = tk.StringVar(value="CPU: reading…")
        self.ram_var = tk.StringVar(value="RAM: reading…")
        self.disk_var = tk.StringVar(value="Disk: reading…")
        for var in (self.cpu_var, self.ram_var, self.disk_var):
            tk.Label(p, textvariable=var, bg="#100b0e", fg="#f2bd55",
                     font=("Segoe UI", 14)).pack(anchor="w", padx=20, pady=12)
        self._button(p, "Open Windows Task Manager", self.open_task_manager)
        tk.Label(p, text="Live CPU/RAM/Disk کے لیے psutil درکار ہے۔",
                 bg="#100b0e", fg="#d7cbb8").pack(pady=8)

    def _monitor_tick(self):
        if not self.win.winfo_exists(): return
        if psutil:
            try:
                self.cpu_var.set(f"CPU: {psutil.cpu_percent()}%")
                self.ram_var.set(f"RAM: {psutil.virtual_memory().percent}%")
                self.disk_var.set(f"Disk: {psutil.disk_usage(Path.home().anchor or '/').percent}%")
            except Exception: pass
        else:
            self.cpu_var.set("CPU: psutil not installed")
            self.ram_var.set("RAM: psutil not installed")
            self.disk_var.set("Disk: psutil not installed")
        self.win.after(2000, self._monitor_tick)

    def open_task_manager(self):
        if sys.platform == "win32": subprocess.Popen(["taskmgr"])
        else: self.status.set("یہ shortcut صرف Windows پر دستیاب ہے۔")

    # 11 Command history
    def _build_history(self):
        p = self.tabs["history"]
        self.history_list = tk.Listbox(p, bg="#09080b", fg="#f4e8d0", selectbackground="#741820")
        self.history_list.pack(fill="both", expand=True, padx=14, pady=8)
        ttk.Button(p, text="Refresh history", command=self.refresh_history).pack(fill="x", padx=14, pady=4)
        ttk.Button(p, text="Clear history", command=self.clear_history).pack(fill="x", padx=14, pady=4)
        self.refresh_history()

    def record_command(self, command):
        command = str(command).strip()
        if command:
            self.history.append({"command": command, "time": datetime.now().isoformat(timespec="seconds")})
            self.history = self.history[-500:]
            _write_json(HISTORY_FILE, self.history)
            self.refresh_history()

    def refresh_history(self):
        self.history_list.delete(0, "end")
        for item in reversed(self.history[-500:]):
            self.history_list.insert("end", f"{item.get('time','')}  {item.get('command','')}")

    def clear_history(self):
        if messagebox.askyesno("Confirm", "کیا کمانڈ ہسٹری صاف کرنی ہے؟", parent=self.win):
            self.history = []; _write_json(HISTORY_FILE, self.history); self.refresh_history()

    # 4 Offline mode + 3 optional Vosk wake word
    def _build_voice(self):
        p = self.tabs["voice"]
        self.offline_var = tk.BooleanVar(value=bool(self.prefs.get("offline_mode", False)))
        ttk.Checkbutton(p, text="Offline Mode (local safe commands only)",
                        variable=self.offline_var, command=self.toggle_offline).pack(anchor="w", padx=16, pady=12)
        self.wake_var = tk.StringVar(value=self.prefs.get("wake_word", "jarvis"))
        self._entry(p, "Wake word (settings)", self.wake_var.get())
        ttk.Button(p, text="Start optional Wake Word Listener (Vosk)", command=self.start_wake_listener).pack(fill="x", padx=14, pady=6)
        ttk.Button(p, text="Stop listener", command=self.stop_all).pack(fill="x", padx=14, pady=6)
        tk.Label(p, text="Wake-word کے لیے vosk، sounddevice اور downloaded Vosk language model درکار ہیں۔ "
                 "ماڈل فائل منتخب کیے بغیر یہ فیچر فعال نہیں ہوگا۔",
                 bg="#100b0e", fg="#d7cbb8", wraplength=760, justify="left").pack(padx=16, pady=10)

    def toggle_offline(self):
        self.prefs["offline_mode"] = bool(self.offline_var.get())
        _write_json(PREFS_FILE, self.prefs)
        self.status.set("Offline Mode فعال — نیٹ ورک/API استعمال نہیں ہوگا۔" if self.offline_var.get()
                        else "Offline Mode بند۔")

    def start_wake_listener(self):
        try:
            from vosk import Model, KaldiRecognizer
            import sounddevice as sd
        except Exception:
            messagebox.showwarning("Wake Word", "Vosk اور sounddevice انسٹال کریں؛ ساتھ Vosk model بھی درکار ہے۔", parent=self.win)
            return
        model_dir = filedialog.askdirectory(title="Select downloaded Vosk model folder")
        if not model_dir: return
        word = self.wake_var.get().strip().lower() or "jarvis"
        self.prefs["wake_word"] = word; _write_json(PREFS_FILE, self.prefs)
        self.stop_event.clear()
        def listen():
            try:
                model = Model(model_dir)
                rec = KaldiRecognizer(model, 16000)
                def callback(indata, frames, timing, status):
                    if self.stop_event.is_set(): raise sd.CallbackStop()
                    if rec.AcceptWaveform(bytes(indata)):
                        result = json.loads(rec.Result()).get("text", "").lower()
                        if word in result:
                            self.win.after(0, lambda: self.status.set("Wake word سنا گیا — اب Jarvis بٹن/کمانڈ استعمال کریں۔"))
                with sd.RawInputStream(samplerate=16000, blocksize=8000, dtype="int16",
                                       channels=1, callback=callback):
                    while not self.stop_event.is_set(): time.sleep(.15)
            except Exception as exc:
                self.win.after(0, lambda e=str(exc): self.status.set("Wake listener error: " + e))
        threading.Thread(target=listen, daemon=True).start()
        self.status.set("Wake-word listener چل رہا ہے۔")

    # 7 Email assistant — draft only, no automatic sending
    def _build_email(self):
        p = self.tabs["email"]
        self.email_to = self._entry(p, "To")
        self.email_subject = self._entry(p, "Subject")
        tk.Label(p, text="پیغام کا مقصد / اہم نکات", bg="#100b0e", fg="#f2bd55").pack(anchor="w", padx=14)
        self.email_body = tk.Text(p, height=10, bg="#09080b", fg="#f4e8d0", insertbackground="white")
        self.email_body.pack(fill="both", expand=True, padx=14, pady=6)
        ttk.Button(p, text="Create email draft", command=self.create_email_draft).pack(fill="x", padx=14, pady=4)

    def create_email_draft(self):
        to = self.email_to.get().strip()
        subject = self.email_subject.get().strip()
        body = self.email_body.get("1.0", "end").strip()
        from urllib.parse import quote
        url = "mailto:" + quote(to) + "?subject=" + quote(subject) + "&body=" + quote(body)
        if messagebox.askyesno("Open email draft", "ای میل Draft آپ کے default mail app میں کھولوں؟ خودکار send نہیں ہوگی۔", parent=self.win):
            webbrowser.open(url)

    # 8 Calendar assistant — local ICS file
    def _build_calendar(self):
        p = self.tabs["calendar"]
        self.cal_title = self._entry(p, "Event title")
        self.cal_date = self._entry(p, "Date YYYY-MM-DD")
        self.cal_start = self._entry(p, "Start HH:MM")
        self.cal_end = self._entry(p, "End HH:MM")
        self.cal_note = self._entry(p, "Notes")
        ttk.Button(p, text="Create calendar .ics file", command=self.create_calendar_event).pack(fill="x", padx=14, pady=8)
        tk.Label(p, text="یہ مقامی Calendar فائل بناتا ہے؛ کسی آن لائن اکاؤنٹ میں خودکار تبدیلی نہیں کرتا۔",
                 bg="#100b0e", fg="#d7cbb8").pack(pady=8)

    def create_calendar_event(self):
        try:
            start = datetime.strptime(self.cal_date.get().strip() + " " + self.cal_start.get().strip(), "%Y-%m-%d %H:%M")
            end = datetime.strptime(self.cal_date.get().strip() + " " + self.cal_end.get().strip(), "%Y-%m-%d %H:%M")
            if end <= start: raise ValueError("End time must be after start time.")
        except Exception as exc:
            messagebox.showerror("Calendar", "تاریخ/وقت درست لکھیں: " + str(exc), parent=self.win); return
        title = self.cal_title.get().strip() or "Jarvis event"
        def stamp(dt): return dt.strftime("%Y%m%dT%H%M%S")
        def esc(s): return str(s).replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")
        content = "BEGIN:VCALENDAR\nVERSION:2.0\nPRODID:-//59 KING Jarvis//EN\nBEGIN:VEVENT\n"
        content += "DTSTART:" + stamp(start) + "\nDTEND:" + stamp(end) + "\nSUMMARY:" + esc(title) + "\n"
        content += "DESCRIPTION:" + esc(self.cal_note.get()) + "\nEND:VEVENT\nEND:VCALENDAR\n"
        path = filedialog.asksaveasfilename(defaultextension=".ics", filetypes=[("Calendar event", "*.ics")], initialfile="Jarvis_Event.ics")
        if path:
            Path(path).write_text(content, encoding="utf-8")
            messagebox.showinfo("Calendar", "Calendar فائل محفوظ ہو گئی۔", parent=self.win)

    # 10 App permission manager — safe OS settings launcher, not arbitrary permission bypass
    # 13 Emergency stop
    # 14 Secure API key vault (Windows DPAPI)
    # 15 Automatic backup & recovery (zip backup; restore is explicit and extracts to a new folder)
    def _build_security(self):
        p = self.tabs["security"]
        self._button(p, "Emergency STOP — stop background listeners/tasks", self.stop_all)
        self._button(p, "Resume background tasks", self.resume_tasks)
        self._button(p, "Open Windows App Permissions settings", self.open_app_permissions)
        self._button(p, "Save encrypted API key in Windows vault", self.save_api_key)
        self._button(p, "Create Jarvis backup", self.create_backup)
        self._button(p, "Restore backup to a NEW folder (no overwrite)", self.restore_backup)
        tk.Label(p, text="ایپ اجازتوں کے لیے Windows Settings کھلیں گی؛ Jarvis کسی اجازت کو bypass یا خاموشی سے تبدیل نہیں کرتا۔ "
                 "Restore ہمیشہ نئے فولڈر میں ہوگا تاکہ موجودہ فائلیں محفوظ رہیں۔",
                 bg="#100b0e", fg="#d7cbb8", wraplength=760, justify="left").pack(padx=14, pady=10)

    def stop_all(self):
        self.stop_event.set()
        self.status.set("EMERGENCY STOP فعال — suite کے background listeners/tasks رک رہے ہیں۔")

    def resume_tasks(self):
        self.stop_event.clear()
        self.status.set("Background tasks دوبارہ اجازت یافتہ ہیں۔")

    def open_app_permissions(self):
        if sys.platform != "win32":
            messagebox.showinfo("Permissions", "یہ shortcut صرف Windows پر ہے۔", parent=self.win); return
        if not messagebox.askyesno("Permission", "Windows App Permissions settings کھولنی ہیں؟", parent=self.win): return
        try:
            os.startfile("ms-settings:privacy")
        except Exception as exc:
            messagebox.showerror("Permissions", str(exc), parent=self.win)

    def _dpapi_protect(self, text):
        if os.name != "nt": raise RuntimeError("Windows DPAPI صرف Windows پر دستیاب ہے۔")
        class BLOB(ctypes.Structure):
            _fields_ = [("cbData", ctypes.wintypes.DWORD), ("pbData", ctypes.POINTER(ctypes.c_byte))]
        raw = text.encode("utf-8")
        buf = (ctypes.c_byte * len(raw)).from_buffer_copy(raw)
        src = BLOB(len(raw), ctypes.cast(buf, ctypes.POINTER(ctypes.c_byte)))
        dst = BLOB()
        crypt = ctypes.WinDLL("crypt32", use_last_error=True)
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        crypt.CryptProtectData.argtypes = [ctypes.POINTER(BLOB), ctypes.c_wchar_p, ctypes.c_void_p,
            ctypes.c_void_p, ctypes.c_void_p, ctypes.wintypes.DWORD, ctypes.POINTER(BLOB)]
        crypt.CryptProtectData.restype = ctypes.wintypes.BOOL
        if not crypt.CryptProtectData(ctypes.byref(src), "59 KING Jarvis API Vault", None, None, None, 0, ctypes.byref(dst)):
            raise ctypes.WinError(ctypes.get_last_error())
        try:
            import base64
            return "dpapi:v1:" + base64.urlsafe_b64encode(ctypes.string_at(dst.pbData, dst.cbData)).decode("ascii")
        finally:
            kernel.LocalFree(dst.pbData)

    def save_api_key(self):
        key = simpledialog.askstring("API Vault", "API Key درج کریں:", show="*", parent=self.win)
        if not key: return
        try:
            encrypted = self._dpapi_protect(key)
            vault = DATA_DIR / "api_vault.json"
            _write_json(vault, {"api_key_encrypted": encrypted, "saved": datetime.now().isoformat(timespec="seconds")})
            messagebox.showinfo("API Vault", "API Key Windows DPAPI سے encrypt کر کے محفوظ کر دی گئی۔", parent=self.win)
        except Exception as exc:
            messagebox.showerror("API Vault", str(exc), parent=self.win)

    def create_backup(self):
        source = Path(__file__).resolve().parent
        dest = filedialog.asksaveasfilename(title="Save Jarvis backup", defaultextension=".zip",
                                             filetypes=[("ZIP backup", "*.zip")], initialfile="59KING_Jarvis_Backup.zip")
        if not dest: return
        if not messagebox.askyesno("Backup permission", "Jarvis source اور Productivity data کا backup بنانا ہے؟", parent=self.win): return
        try:
            appdata = APP_DIR
            with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as z:
                for root, dirs, files in os.walk(source):
                    dirs[:] = [d for d in dirs if d not in (".git", "__pycache__", ".venv", "venv")]
                    for name in files:
                        fp = Path(root) / name
                        z.write(fp, fp.relative_to(source.parent))
                if appdata.exists():
                    for root, dirs, files in os.walk(appdata):
                        dirs[:] = [d for d in dirs if d not in ("__pycache__",)]
                        for name in files:
                            fp = Path(root) / name
                            z.write(fp, Path("UserData") / fp.relative_to(appdata))
            messagebox.showinfo("Backup", "Backup محفوظ ہو گیا:\n" + dest, parent=self.win)
        except Exception as exc:
            messagebox.showerror("Backup failed", str(exc), parent=self.win)

    def restore_backup(self):
        src = filedialog.askopenfilename(title="Select Jarvis ZIP backup", filetypes=[("ZIP backup", "*.zip")])
        if not src: return
        dest = filedialog.askdirectory(title="Choose parent folder for NEW restore folder")
        if not dest: return
        target = Path(dest) / ("Jarvis_Restored_" + datetime.now().strftime("%Y%m%d_%H%M%S"))
        if target.exists(): return
        if not messagebox.askyesno("Restore permission", "Backup صرف نئے فولڈر میں extract ہوگا؛ موجودہ فائلیں overwrite نہیں ہوں گی۔ جاری رکھیں؟", parent=self.win): return
        try:
            target.mkdir(parents=True)
            with zipfile.ZipFile(src) as z:
                root = target.resolve()
                for member in z.infolist():
                    out = (target / member.filename).resolve()
                    if root not in out.parents and out != root:
                        raise ValueError("Backup میں unsafe path موجود ہے۔")
                z.extractall(target)
            messagebox.showinfo("Restore", "Backup نئے فولڈر میں بحال ہو گیا:\n" + str(target), parent=self.win)
        except Exception as exc:
            shutil.rmtree(target, ignore_errors=True)
            messagebox.showerror("Restore failed", str(exc), parent=self.win)

    def close(self):
        self.stop_all()
        self.win.destroy()
