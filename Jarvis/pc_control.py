"""Permission-gated desktop control tools for SHEHARYAR JARVIS AI.

This module controls only the local interactive desktop session. Destructive,
privileged, and power actions always require a visible confirmation.
"""
from __future__ import annotations
import os, sys, shutil, subprocess, webbrowser
from pathlib import Path
from datetime import datetime
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog

class PCControlWindow:
    def __init__(self, parent):
        self.parent = parent
        self.win = tk.Toplevel(parent)
        self.win.title("59 KING • Full PC Control")
        self.win.geometry("760x680")
        self.win.configure(bg="#09080b")
        tk.Label(self.win, text="♛  FULL PC CONTROL", bg="#09080b", fg="#f2bd55",
                 font=("Segoe UI", 18, "bold")).pack(pady=(14, 4))
        tk.Label(self.win, text="اپنا حکم لکھیں یا نیچے کنٹرول استعمال کریں۔ حساس کام سے پہلے اجازت لی جائے گی۔",
                 bg="#09080b", fg="#eee2ce", wraplength=700).pack(pady=6)
        row = tk.Frame(self.win, bg="#09080b"); row.pack(fill="x", padx=18, pady=10)
        self.command = tk.StringVar()
        entry = ttk.Entry(row, textvariable=self.command, font=("Segoe UI", 12))
        entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        entry.bind("<Return>", lambda _e: self.run_command())
        ttk.Button(row, text="Run command", command=self.run_command).pack(side="right")
        grid = tk.Frame(self.win, bg="#09080b"); grid.pack(fill="both", expand=True, padx=18, pady=8)
        actions = [
            ("Open application", self.open_app), ("Open folder", self.open_folder),
            ("Find files", self.find_files), ("Create folder", self.create_folder),
            ("Copy file", self.copy_file), ("Move file", self.move_file),
            ("Take screenshot", self.screenshot), ("Read system status", self.system_status),
            ("Show running apps", self.running_apps), ("Type text", self.type_text),
            ("Keyboard shortcut", self.shortcut), ("Mouse click", self.mouse_click),
            ("Scroll screen", self.scroll_screen), ("Open Windows Settings", self.windows_settings),
            ("Open website", self.open_website), ("Lock PC", self.lock_pc),
        ]
        for i, (label, callback) in enumerate(actions):
            ttk.Button(grid, text=label, command=callback).grid(
                row=i//2, column=i%2, sticky="ew", padx=5, pady=5, ipady=5)
        grid.columnconfigure(0, weight=1); grid.columnconfigure(1, weight=1)
        self.log = tk.Text(self.win, height=7, bg="#100b0e", fg="#f4e8d0",
                           insertbackground="white", wrap="word")
        self.log.pack(fill="x", padx=18, pady=(4, 14))
        self._log("PC Control تیار ہے۔ 'help' لکھ کر دستیاب تحریری کمانڈز دیکھیں۔")

    def _log(self, text):
        self.log.insert("end", str(text) + "\n"); self.log.see("end")

    def _confirm(self, title, message):
        return messagebox.askyesno(title, message, parent=self.win)

    def _gui(self):
        try:
            import pyautogui
            pyautogui.FAILSAFE = True
            pyautogui.PAUSE = 0.15
            return pyautogui
        except Exception as exc:
            messagebox.showerror("Desktop control unavailable",
                "PyAutoGUI دستیاب نہیں۔ requirements انسٹال کریں۔\n" + str(exc), parent=self.win)
            return None

    def open_app(self):
        path = filedialog.askopenfilename(title="Select application or file")
        if not path: return
        if not self._confirm("Open application", "کیا یہ پروگرام کھولنا ہے؟\n" + path): return
        try:
            if sys.platform == "win32": os.startfile(path)
            else: subprocess.Popen([path])
            self._log("Opened: " + path)
        except Exception as exc: messagebox.showerror("Open failed", str(exc), parent=self.win)

    def open_folder(self):
        path = filedialog.askdirectory()
        if not path: return
        try:
            if sys.platform == "win32": os.startfile(path)
            elif sys.platform == "darwin": subprocess.Popen(["open", path])
            else: subprocess.Popen(["xdg-open", path])
            self._log("Folder opened: " + path)
        except Exception as exc: messagebox.showerror("Open failed", str(exc), parent=self.win)

    def find_files(self):
        root = filedialog.askdirectory(title="Choose search folder")
        if not root: return
        term = simpledialog.askstring("Find files", "فائل کے نام کا حصہ:", parent=self.win)
        if not term: return
        found = []
        for base, dirs, files in os.walk(root):
            dirs[:] = [d for d in dirs if d not in {"$RECYCLE.BIN", "System Volume Information", ".git"}]
            for name in files:
                if term.casefold() in name.casefold():
                    found.append(str(Path(base) / name))
                    if len(found) >= 250: break
            if len(found) >= 250: break
        self._log(f"Search results ({len(found)}):")
        for item in found: self._log(item)
        if not found: self._log("کوئی فائل نہیں ملی۔")

    def create_folder(self):
        root = filedialog.askdirectory(title="Choose parent folder")
        if not root: return
        name = simpledialog.askstring("Create folder", "نئے فولڈر کا نام:", parent=self.win)
        if not name or name in {".", ".."} or any(x in name for x in ("/", "\\", ":")): return
        target = Path(root) / name
        if target.exists(): messagebox.showwarning("Exists", "یہ نام پہلے سے موجود ہے۔", parent=self.win); return
        if self._confirm("Create folder", "کیا فولڈر بنانا ہے؟\n" + str(target)):
            target.mkdir(); self._log("Created folder: " + str(target))

    def copy_file(self):
        src = filedialog.askopenfilename(title="Select file to copy")
        if not src: return
        dest = filedialog.askdirectory(title="Choose destination")
        if not dest: return
        target = Path(dest) / Path(src).name
        if target.exists(): messagebox.showerror("Copy blocked", "اسی نام کی فائل موجود ہے؛ overwrite نہیں کی گئی۔", parent=self.win); return
        if self._confirm("Copy file", f"کیا فائل کاپی کرنی ہے؟\n{src}\n→ {target}"):
            shutil.copy2(src, target); self._log("Copied: " + str(target))

    def move_file(self):
        src = filedialog.askopenfilename(title="Select file to move")
        if not src: return
        dest = filedialog.askdirectory(title="Choose destination")
        if not dest: return
        target = Path(dest) / Path(src).name
        if target.exists(): messagebox.showerror("Move blocked", "اسی نام کی فائل موجود ہے؛ overwrite نہیں کی گئی۔", parent=self.win); return
        if self._confirm("Move file", f"کیا فائل منتقل کرنی ہے؟\n{src}\n→ {target}"):
            shutil.move(src, target); self._log("Moved: " + str(target))

    def screenshot(self):
        if not self._confirm("Screenshot permission", "کیا موجودہ اسکرین کا screenshot محفوظ کرنا ہے؟"): return
        gui = self._gui()
        if gui is None: return
        folder = Path.home() / "Pictures"; folder.mkdir(exist_ok=True)
        path = folder / ("Jarvis_PC_" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".png")
        try: gui.screenshot().save(path); self._log("Screenshot saved: " + str(path))
        except Exception as exc: messagebox.showerror("Screenshot failed", str(exc), parent=self.win)

    def system_status(self):
        try:
            import psutil
            msg = (f"CPU: {psutil.cpu_percent(interval=0.5)}% | RAM: {psutil.virtual_memory().percent}%\n"
                   f"Disk: {psutil.disk_usage(str(Path.home().anchor)).percent}% | "
                   f"Processes: {len(psutil.pids())}")
        except Exception:
            msg = f"OS: {sys.platform} | Python: {sys.version.split()[0]} | Home: {Path.home()}"
        self._log(msg)

    def running_apps(self):
        try:
            import psutil
            names = sorted({p.info.get("name", "") for p in psutil.process_iter(["name"])
                            if p.info.get("name")})
            self._log("Running processes (names only):")
            for name in names[:150]: self._log(name)
        except Exception as exc: self._log("Process list unavailable: " + str(exc))

    def type_text(self):
        value = simpledialog.askstring("Type text", "کیا متن ٹائپ کرنا ہے؟", parent=self.win)
        if value is None: return
        if not self._confirm("Type text", "فعال ونڈو میں یہ متن ٹائپ ہوگا:\n" + value[:500]): return
        gui = self._gui()
        if gui:
            try: gui.write(value, interval=0.02); self._log("Text typed into active window.")
            except Exception as exc: messagebox.showerror("Typing failed", str(exc), parent=self.win)

    def shortcut(self):
        key = simpledialog.askstring("Keyboard shortcut", "مثال: ctrl+s یا alt+tab", parent=self.win)
        if not key: return
        allowed = {"ctrl+s", "ctrl+c", "ctrl+v", "ctrl+x", "ctrl+z", "ctrl+a",
                   "ctrl+f", "ctrl+p", "alt+tab", "win+d", "win+e", "ctrl+shift+esc"}
        key = key.strip().lower().replace(" ", "")
        if key not in allowed:
            messagebox.showwarning("Shortcut blocked", "صرف محفوظ شارٹ کٹس کی اجازت ہے۔", parent=self.win); return
        if not self._confirm("Keyboard shortcut", "کیا یہ shortcut دبانا ہے؟ " + key): return
        gui = self._gui()
        if gui:
            try: gui.hotkey(*key.split("+")); self._log("Shortcut sent: " + key)
            except Exception as exc: messagebox.showerror("Shortcut failed", str(exc), parent=self.win)

    def mouse_click(self):
        if not self._confirm("Mouse control", "کیا موجودہ ماؤس پوزیشن پر کلک کرنا ہے؟"): return
        gui = self._gui()
        if gui:
            try: gui.click(); self._log("Mouse clicked at current pointer position.")
            except Exception as exc: messagebox.showerror("Mouse click failed", str(exc), parent=self.win)

    def scroll_screen(self):
        amount = simpledialog.askinteger("Scroll", "اسکرول کی مقدار (مثلاً 5 یا -5):", parent=self.win,
                                         minvalue=-30, maxvalue=30)
        if amount is None: return
        gui = self._gui()
        if gui:
            try: gui.scroll(amount); self._log("Scrolled: " + str(amount))
            except Exception as exc: messagebox.showerror("Scroll failed", str(exc), parent=self.win)

    def windows_settings(self):
        if sys.platform != "win32":
            messagebox.showinfo("Windows Settings", "یہ سہولت صرف Windows پر ہے۔", parent=self.win); return
        if self._confirm("Windows Settings", "کیا Windows Settings کھولنی ہے؟"):
            try: subprocess.Popen(["cmd", "/c", "start", "", "ms-settings:"]); self._log("Windows Settings opened.")
            except Exception as exc: messagebox.showerror("Settings failed", str(exc), parent=self.win)

    def open_website(self):
        url = simpledialog.askstring("Open website", "ویب سائٹ کا مکمل HTTPS/HTTP لنک:", parent=self.win)
        if not url: return
        if not url.startswith(("https://", "http://")):
            messagebox.showwarning("Invalid URL", "لنک http:// یا https:// سے شروع ہونا چاہیے۔", parent=self.win); return
        if self._confirm("Open website", "کیا یہ ویب سائٹ کھولنی ہے؟\n" + url):
            webbrowser.open(url); self._log("Website opened: " + url)

    def lock_pc(self):
        if sys.platform != "win32":
            messagebox.showinfo("Lock PC", "یہ بٹن Windows کے لیے ہے۔", parent=self.win); return
        if self._confirm("Lock computer", "کیا کمپیوٹر ابھی lock کرنا ہے؟"):
            subprocess.Popen(["rundll32.exe", "user32.dll,LockWorkStation"])
            self._log("Lock command sent.")

    def run_command(self):
        text = self.command.get().strip()
        if not text: return
        self.command.set("")
        self._log("> " + text)
        cmd = text.casefold()
        if cmd in {"help", "مدد"}:
            self._log("Commands: screenshot, status, running apps, open settings, lock pc, open website")
        elif cmd in {"screenshot", "اسکرین شاٹ"}: self.screenshot()
        elif cmd in {"status", "system status", "سسٹم اسٹیٹس"}: self.system_status()
        elif cmd in {"running apps", "list running apps", "چلتے پروگرام"}: self.running_apps()
        elif cmd in {"open settings", "windows settings", "سیٹنگز کھولو"}: self.windows_settings()
        elif cmd in {"lock pc", "lock computer", "کمپیوٹر لاک کرو"}: self.lock_pc()
        elif cmd in {"open app", "پروگرام کھولو"}: self.open_app()
        elif cmd in {"open folder", "فولڈر کھولو"}: self.open_folder()
        elif cmd in {"find files", "فائل تلاش کرو"}: self.find_files()
        elif cmd in {"copy file", "فائل کاپی کرو"}: self.copy_file()
        elif cmd in {"move file", "فائل منتقل کرو"}: self.move_file()
        elif cmd in {"type text", "متن لکھو"}: self.type_text()
        elif cmd in {"open website", "ویب سائٹ کھولو"}: self.open_website()
        else: self._log("یہ کمانڈ ابھی شناخت نہیں ہوئی۔ help لکھیں یا نیچے بٹن استعمال کریں۔")
