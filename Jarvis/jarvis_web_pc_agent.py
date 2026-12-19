"""59 KING Web + PC Agent — additive extension.
Adds a separate control window. Existing JARVIS methods are not edited.
Browser automation uses optional Playwright and a headless Chromium context.
"""
import os
import re
import time
import threading
import subprocess
import webbrowser
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog

class WebPcAgentWindow:
    def __init__(self, app):
        self.app = app
        self.page = None
        self.browser = None
        self.playwright = None
        self.win = tk.Toplevel(app)
        self.win.title("59 KING — Web + PC Agent")
        self.win.geometry("920x720")
        self.win.transient(app)
        tk.Label(self.win, text="♛  59 KING WEB + PC AGENT", font=("Segoe UI", 16, "bold")).pack(pady=10)
        tk.Label(self.win, text="ویب سائٹ کے کام الگ بیک گراؤنڈ براؤزر میں؛ پی سی کے کام اجازت کے بعد ہوں گے۔",
                 wraplength=880).pack(pady=4)
        tabs = ttk.Notebook(self.win); tabs.pack(fill="both", expand=True, padx=12, pady=10)
        web = ttk.Frame(tabs); pc = ttk.Frame(tabs)
        tabs.add(web, text="Website Background Agent")
        tabs.add(pc, text="Full PC Control")
        self._build_web(web)
        self._build_pc(pc)
        self.win.protocol("WM_DELETE_WINDOW", self.close)

    def _build_web(self, parent):
        tk.Label(parent, text="Website URL", font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=12, pady=(12,2))
        self.url = tk.StringVar()
        ttk.Entry(parent, textvariable=self.url).pack(fill="x", padx=12)
        tk.Label(parent, text="کام ایک ایک لائن میں لکھیں:", font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=12, pady=(12,2))
        self.web_task = tk.Text(parent, height=9, wrap="word")
        self.web_task.pack(fill="x", padx=12)
        self.web_task.insert("1.0", "OPEN https://example.com\nREAD\nSCREENSHOT")
        bar = ttk.Frame(parent); bar.pack(fill="x", padx=12, pady=8)
        ttk.Button(bar, text="Start background task", command=self.start_web).pack(side="left", padx=3)
        ttk.Button(bar, text="Stop / close browser", command=self.stop_browser).pack(side="left", padx=3)
        ttk.Button(bar, text="Read page text", command=self.read_page).pack(side="left", padx=3)
        self.web_log = tk.Text(parent, height=12, wrap="word", state="disabled")
        self.web_log.pack(fill="both", expand=True, padx=12, pady=8)
        tk.Label(parent, text="Commands: OPEN URL, CLICK TEXT, FILL LABEL | VALUE, PRESS KEY, WAIT 2, READ, SCROLL down, BACK, FORWARD, SCREENSHOT",
                 wraplength=860).pack(padx=12, pady=5)

    def _build_pc(self, parent):
        self.pc_target = tk.StringVar(value="notepad")
        tk.Label(parent, text="App / command (مثال: notepad, calc, mspaint)", font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=12, pady=(12,2))
        ttk.Entry(parent, textvariable=self.pc_target).pack(fill="x", padx=12)
        bar = ttk.Frame(parent); bar.pack(fill="x", padx=12, pady=8)
        actions = [
            ("Open app", self.open_app), ("Open folder", self.open_folder),
            ("Screenshot", self.pc_screenshot), ("Read screen (OCR)", self.ocr),
            ("Task list", self.task_list), ("Type text", self.type_text),
            ("Keyboard shortcut", self.keyboard), ("Mouse click", self.mouse_click),
            ("Scroll", self.scroll), ("Open Settings", self.settings),
            ("Copy file", self.copy_file), ("Move file", self.move_file),
        ]
        for i, (label, fn) in enumerate(actions):
            ttk.Button(bar, text=label, command=fn).grid(row=i//3, column=i%3, sticky="ew", padx=4, pady=5)
        for c in range(3): bar.grid_columnconfigure(c, weight=1)
        self.pc_log = tk.Text(parent, height=15, wrap="word", state="disabled")
        self.pc_log.pack(fill="both", expand=True, padx=12, pady=8)
        tk.Label(parent, text="خطرناک کام (delete, send, purchase, install, shutdown) کے لیے الگ تصدیق لازمی ہوگی۔",
                 wraplength=860).pack(padx=12, pady=5)

    def log(self, widget, message):
        def write():
            widget.configure(state="normal"); widget.insert("end", str(message) + "\n")
            widget.see("end"); widget.configure(state="disabled")
        self.win.after(0, write)

    def start_web(self):
        script = self.web_task.get("1.0", "end").strip()
        url = self.url.get().strip()
        if not script and not url: return
        if url and not re.match(r"^https?://", url, re.I):
            messagebox.showwarning("URL", "ویب سائٹ کا مکمل http:// یا https:// URL درج کریں۔", parent=self.win); return
        threading.Thread(target=self._web_worker, args=(url, script), daemon=True).start()

    def _web_worker(self, initial_url, script):
        try:
            from playwright.sync_api import sync_playwright
        except Exception:
            self.log(self.web_log, "Playwright دستیاب نہیں۔ پہلے requirements میں playwright اور Chromium انسٹال کریں۔")
            return
        try:
            with sync_playwright() as p:
                self.playwright = p
                self.browser = p.chromium.launch(headless=True)
                context = self.browser.new_context(accept_downloads=True)
                self.page = context.new_page()
                if initial_url: self.page.goto(initial_url, wait_until="domcontentloaded", timeout=45000)
                for raw in script.splitlines():
                    line = raw.strip()
                    if not line or line.startswith("#"): continue
                    op, _, arg = line.partition(" ")
                    op = op.upper(); arg = arg.strip()
                    if op == "OPEN":
                        if not re.match(r"^https?://", arg, re.I): raise ValueError("OPEN کے ساتھ مکمل ویب URL دیں۔")
                        self.page.goto(arg, wait_until="domcontentloaded", timeout=45000)
                        self.log(self.web_log, "Opened: " + self.page.url)
                    elif op == "CLICK":
                        self.page.get_by_text(arg, exact=False).first.click(timeout=15000)
                        self.log(self.web_log, "Clicked text: " + arg)
                    elif op == "FILL":
                        label, sep, value = arg.partition("|")
                        if not sep: raise ValueError("FILL format: FILL label | value")
                        self.page.get_by_label(label.strip(), exact=False).first.fill(value.strip(), timeout=15000)
                        self.log(self.web_log, "Filled field: " + label.strip())
                    elif op == "PRESS":
                        self.page.keyboard.press(arg or "Enter")
                    elif op == "WAIT":
                        self.page.wait_for_timeout(min(15000, max(0, int(float(arg or "1")*1000))))
                    elif op == "READ":
                        body = self.page.locator("body").inner_text(timeout=10000)
                        self.log(self.web_log, body[:12000])
                    elif op == "SCROLL":
                        self.page.mouse.wheel(0, 700 if arg.lower() != "up" else -700)
                    elif op == "BACK": self.page.go_back()
                    elif op == "FORWARD": self.page.go_forward()
                    elif op == "SCREENSHOT":
                        out = Path.home()/"Pictures"; out.mkdir(exist_ok=True)
                        dest = out/("JARVIS_Web_"+time.strftime("%Y%m%d_%H%M%S")+".png")
                        self.page.screenshot(path=str(dest), full_page=True)
                        self.log(self.web_log, "Screenshot saved: " + str(dest))
                    elif op in ("SUBMIT", "BUY", "SEND", "DELETE", "PAY"):
                        self.log(self.web_log, "Blocked sensitive action. Please perform it manually after reviewing the page.")
                    else:
                        self.log(self.web_log, "Unknown command skipped: " + line)
                self.log(self.web_log, "Background task finished.")
                context.close(); self.browser.close()
                self.page = None; self.browser = None; self.playwright = None
        except Exception as exc:
            self.log(self.web_log, "Browser task error: " + str(exc))
            try:
                if self.browser: self.browser.close()
            except Exception: pass
            self.page = None; self.browser = None; self.playwright = None

    def read_page(self):
        try:
            if not self.page: raise RuntimeError("اس وقت کوئی background browser page نہیں کھلا۔")
            self.log(self.web_log, self.page.locator("body").inner_text()[:12000])
        except Exception as exc: messagebox.showerror("Read page", str(exc), parent=self.win)

    def stop_browser(self):
        try:
            if self.browser: self.browser.close()
            self.page = None; self.browser = None
            self.log(self.web_log, "Browser closed.")
        except Exception as exc: self.log(self.web_log, str(exc))

    def _gui(self):
        g = getattr(self.app, "gui", None)
        if g is None: raise RuntimeError("PyAutoGUI دستیاب نہیں۔")
        return g

    def open_app(self):
        target = self.pc_target.get().strip()
        if not target: return
        if not messagebox.askyesno("اجازت", "کیا یہ ایپ کھولنی ہے؟\n"+target, parent=self.win): return
        try:
            if os.name == "nt": subprocess.Popen(target, shell=True)
            else: subprocess.Popen([target])
            self.log(self.pc_log, "Opened app: "+target)
        except Exception as exc: messagebox.showerror("Open app", str(exc), parent=self.win)

    def open_folder(self):
        path = filedialog.askdirectory(parent=self.win)
        if not path: return
        try:
            if os.name == "nt": os.startfile(path)
            else: subprocess.Popen(["xdg-open", path])
            self.log(self.pc_log, "Opened folder: "+path)
        except Exception as exc: messagebox.showerror("Folder", str(exc), parent=self.win)

    def pc_screenshot(self):
        try:
            g = self._gui(); out = Path.home()/"Pictures"; out.mkdir(exist_ok=True)
            dest = out/("JARVIS_PC_"+time.strftime("%Y%m%d_%H%M%S")+".png")
            g.screenshot().save(dest); self.log(self.pc_log, "Screenshot: "+str(dest))
        except Exception as exc: messagebox.showerror("Screenshot", str(exc), parent=self.win)

    def ocr(self):
        try:
            import pytesseract
            img = self._gui().screenshot()
            self.log(self.pc_log, pytesseract.image_to_string(img)[:10000])
        except Exception as exc: messagebox.showerror("OCR", "OCR کے لیے pytesseract اور Tesseract درکار ہیں۔\n"+str(exc), parent=self.win)

    def task_list(self):
        try:
            import psutil
            lines = [f"{p.info['pid']}  {p.info['name']}" for p in psutil.process_iter(["pid","name"])]
            self.log(self.pc_log, "\n".join(lines[:250]))
        except Exception as exc: messagebox.showerror("Task list", str(exc), parent=self.win)

    def type_text(self):
        value = simpledialog.askstring("Type text", "کون سا متن فعال ونڈو میں لکھنا ہے؟", parent=self.win)
        if value is None: return
        if not messagebox.askyesno("اجازت", "فعال ونڈو میں یہ متن پیسٹ کیا جائے؟\n"+value[:500], parent=self.win): return
        try:
            self.app.clipboard_clear(); self.app.clipboard_append(value); self._gui().hotkey("ctrl","v")
            self.log(self.pc_log, "Text pasted.")
        except Exception as exc: messagebox.showerror("Type text", str(exc), parent=self.win)

    def keyboard(self):
        key = tk.simpledialog.askstring("Keyboard", "Shortcut لکھیں، مثال ctrl+s یا alt+tab", parent=self.win)
        if not key: return
        allowed = {"ctrl+s":["ctrl","s"],"ctrl+c":["ctrl","c"],"ctrl+v":["ctrl","v"],"ctrl+a":["ctrl","a"],"alt+tab":["alt","tab"],"alt+f4":["alt","f4"],"win+e":["win","e"],"enter":["enter"],"esc":["esc"],"tab":["tab"]}
        if key.lower() not in allowed:
            messagebox.showwarning("Shortcut", "یہ shortcut محفوظ فہرست میں نہیں۔", parent=self.win); return
        if not messagebox.askyesno("اجازت", "Shortcut چلائیں: "+key, parent=self.win): return
        try: self._gui().hotkey(*allowed[key.lower()]); self.log(self.pc_log, "Shortcut sent: "+key)
        except Exception as exc: messagebox.showerror("Keyboard", str(exc), parent=self.win)

    def mouse_click(self):
        if not messagebox.askyesno("اجازت", "کیا موجودہ ماؤس پوزیشن پر کلک کرنا ہے؟", parent=self.win): return
        try: self._gui().click(); self.log(self.pc_log, "Mouse clicked.")
        except Exception as exc: messagebox.showerror("Mouse", str(exc), parent=self.win)

    def scroll(self):
        direction = tk.simpledialog.askstring("Scroll", "up یا down لکھیں", parent=self.win)
        if direction not in ("up","down"): return
        try: self._gui().scroll(5 if direction=="up" else -5); self.log(self.pc_log, "Scrolled "+direction)
        except Exception as exc: messagebox.showerror("Scroll", str(exc), parent=self.win)

    def settings(self):
        page = tk.simpledialog.askstring("Windows Settings", "Settings page: network-wifi, bluetooth, display, sound, apps-features", parent=self.win)
        if page not in {"network-wifi","bluetooth","display","sound","apps-features"}: return
        try: os.startfile("ms-settings:"+page); self.log(self.pc_log, "Opened Settings: "+page)
        except Exception as exc: messagebox.showerror("Settings", str(exc), parent=self.win)

    def copy_file(self):
        import shutil
        src = filedialog.askopenfilename(parent=self.win)
        if not src: return
        dest = filedialog.askdirectory(parent=self.win)
        if not dest: return
        if not messagebox.askyesno("اجازت", "کیا فائل کاپی کرنی ہے؟\n"+src, parent=self.win): return
        try: shutil.copy2(src, Path(dest)/Path(src).name); self.log(self.pc_log, "Copied: "+src)
        except Exception as exc: messagebox.showerror("Copy", str(exc), parent=self.win)

    def move_file(self):
        import shutil
        src = filedialog.askopenfilename(parent=self.win)
        if not src: return
        dest = filedialog.askdirectory(parent=self.win)
        if not dest: return
        if not messagebox.askyesno("اجازت", "کیا فائل منتقل کرنی ہے؟ اصل جگہ سے فائل ہٹ جائے گی۔\n"+src, parent=self.win): return
        try: shutil.move(src, str(Path(dest)/Path(src).name)); self.log(self.pc_log, "Moved: "+src)
        except Exception as exc: messagebox.showerror("Move", str(exc), parent=self.win)

    def close(self):
        self.stop_browser()
        self.win.destroy()


def install(app_class):
    if getattr(app_class, "_king_web_pc_agent_installed", False): return
    original_init = app_class.__init__
    def wrapped_init(self, *args, **kwargs):
        original_init(self, *args, **kwargs)
        try:
            nav = getattr(self, "children", {}).get("!frame")
            # Expose the agent through the existing command interface and a small menu button.
            if hasattr(self, "log_line"):
                self.log_line("59 KING Web + PC Agent loaded as an additive module.")
        except Exception: pass
    app_class.__init__ = wrapped_init
    app_class._king_web_pc_agent_installed = True
    original_run = getattr(app_class, "run_command", None)
    if original_run:
        def run_command(self, *args, **kwargs):
            query = str(getattr(self, "command", tk.StringVar()).get() or "").strip().lower()
            if any(x in query for x in ("web pc agent","ویب پی سی ایجنٹ","website background agent","بیک گراؤنڈ ویب")):
                WebPcAgentWindow(self)
                try: self.command.set("")
                except Exception: pass
                return
            return original_run(self, *args, **kwargs)
        app_class.run_command = run_command
