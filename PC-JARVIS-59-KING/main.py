from __future__ import annotations
import json, os, queue, threading, tkinter as tk, traceback, sys
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from datetime import datetime
from assistant import JarvisEngine

APP_NAME = "SHEHARYAR JARVIS AI — 59 KING Edition"
BG = "#080b12"
PANEL = "#101827"
GOLD = "#e9bd62"
CYAN = "#65d7ed"
GREEN = "#4de19a"

class JarvisDesktop(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_NAME)
        self.geometry("1180x760")
        self.minsize(900, 620)
        self.configure(bg=BG)
        self.events = queue.Queue()
        self.engine = JarvisEngine(self.emit)
        self._style()
        self._build()
        self.after(100, self._drain_events)
        self.protocol("WM_DELETE_WINDOW", self._close)
        self.write_log("JARVIS تیار ہے۔ حکم لکھیں یا وائس بٹن دبائیں۔")

    def _style(self):
        style = ttk.Style(self)
        try: style.theme_use("clam")
        except tk.TclError: pass
        style.configure("TButton", font=("Segoe UI", 10, "bold"), padding=8,
                        background="#17243a", foreground="#f2e6c8")
        style.map("TButton", background=[("active", "#27486a")])
        style.configure("TEntry", fieldbackground="#0b1422", foreground="white",
                        insertcolor="white", padding=9)
        style.configure("TCombobox", fieldbackground="#0b1422", foreground="white")
        style.configure("Treeview", background="#0b1422", foreground="#e8edf6",
                        fieldbackground="#0b1422", rowheight=26)
        style.configure("Treeview.Heading", background="#1a2a42", foreground=GOLD)

    def _build(self):
        header = tk.Frame(self, bg="#05080e", height=78, highlightbackground="#3b6680", highlightthickness=1)
        header.pack(fill="x"); header.pack_propagate(False)
        tk.Label(header, text="♛  SHEHARYAR JARVIS AI", bg="#05080e", fg=GOLD,
                 font=("Segoe UI", 20, "bold")).pack(side="left", padx=22)
        tk.Label(header, text="59 KING  •  WINDOWS PC CONTROL", bg="#05080e", fg=CYAN,
                 font=("Segoe UI", 11, "bold")).pack(side="left", padx=16)
        self.status = tk.Label(header, text="● READY", bg="#05080e", fg=GREEN,
                               font=("Segoe UI", 10, "bold"))
        self.status.pack(side="right", padx=22)

        body = tk.Frame(self, bg=BG); body.pack(fill="both", expand=True, padx=14, pady=14)
        nav = tk.Frame(body, bg=PANEL, width=210, highlightbackground="#28465d", highlightthickness=1)
        nav.pack(side="left", fill="y", padx=(0,12)); nav.pack_propagate(False)
        tk.Label(nav, text="CONTROL PANEL", bg=PANEL, fg=GOLD, font=("Segoe UI", 12, "bold")).pack(pady=(20,12))
        for label, cmd in [
            ("⌂  Dashboard", self.refresh_status),
            ("🎙  Voice Command", self.listen),
            ("📁  Open File", self.pick_file),
            ("🌐  Network Status", self.network),
            ("🔋  Battery / Power", self.battery),
            ("📶  Wi-Fi Status", self.wifi),
            ("🖥  System Health", self.health),
            ("🧰  Find Duplicates", self.duplicates),
            ("💾  Smart Backup", self.backup),
            ("⚙  Settings Manager", self.settings),
            ("🧠  AI Model Switcher", self.settings),
            ("🛡  Permission & Security", self.security_guard),
            ("♻  Automatic Recovery", self.recovery_status),
            ("🧾  Voice History", self.history),
            ("🧠  Self Development", self.self_development),
        ]:
            ttk.Button(nav, text=label, command=cmd).pack(fill="x", padx=12, pady=5)
        tk.Label(nav, text="Offline commands work without an AI key.\nOnline AI needs your own provider key.",
                 bg=PANEL, fg="#9eb1c8", justify="left", wraplength=180,
                 font=("Segoe UI", 9)).pack(side="bottom", padx=12, pady=18)

        center = tk.Frame(body, bg=PANEL, highlightbackground="#28465d", highlightthickness=1)
        center.pack(side="left", fill="both", expand=True)
        tk.Label(center, text="JARVIS COMMAND CENTER", bg=PANEL, fg=GOLD,
                 font=("Segoe UI", 16, "bold")).pack(anchor="w", padx=20, pady=(18,3))
        tk.Label(center, text="اپنے کمپیوٹر کو عام زبان میں حکم دیں", bg=PANEL, fg=CYAN,
                 font=("Segoe UI", 11)).pack(anchor="w", padx=20, pady=(0,12))
        self.log = tk.Text(center, bg="#060b13", fg="#e8edf6", insertbackground="white",
                           font=("Consolas", 10), wrap="word", relief="flat",
                           highlightthickness=1, highlightbackground="#294b64")
        self.log.pack(fill="both", expand=True, padx=18, pady=8)
        command_row = tk.Frame(center, bg=PANEL); command_row.pack(fill="x", padx=18, pady=(8,18))
        self.command = tk.StringVar()
        self.entry = ttk.Entry(command_row, textvariable=self.command, font=("Segoe UI", 12))
        self.entry.pack(side="left", fill="x", expand=True, padx=(0,8))
        self.entry.bind("<Return>", lambda _e: self.send())
        ttk.Button(command_row, text="SEND", command=self.send).pack(side="left", padx=3)
        ttk.Button(command_row, text="🎙 LISTEN", command=self.listen).pack(side="left", padx=3)

    def emit(self, kind, text):
        self.events.put((kind, str(text)))

    def _drain_events(self):
        while not self.events.empty():
            kind, text = self.events.get()
            if kind == "status": self.status.config(text=text)
            elif kind == "confirm":
                if messagebox.askyesno("JARVIS Permission", text):
                    self.engine.confirm_pending()
                else:
                    self.engine.cancel_pending()
            else: self.write_log(text)
        self.after(100, self._drain_events)

    def write_log(self, text):
        self.log.insert("end", f"[{datetime.now():%H:%M:%S}] {text}\n")
        self.log.see("end")

    def send(self):
        text = self.command.get().strip()
        if not text: return
        self.command.set("")
        self.write_log("آپ: " + text)
        threading.Thread(target=self.engine.handle, args=(text,), daemon=True).start()

    def listen(self):
        threading.Thread(target=self.engine.listen_once, daemon=True).start()

    def pick_file(self):
        path = filedialog.askopenfilename()
        if path: threading.Thread(target=self.engine.open_path, args=(path,), daemon=True).start()

    def refresh_status(self): self.engine.system_health()
    def health(self): self.engine.system_health()
    def network(self): self.engine.network_status()
    def battery(self):
        self.write_log(self.engine.ops.battery_status())
    def wifi(self):
        self.write_log(self.engine.ops.wifi_status())

    def report_callback_exception(self, exc, value, tb):
        crash_dir=Path(os.getenv("APPDATA",str(Path.home())))/"SheharyarJarvis59"
        crash_dir.mkdir(parents=True,exist_ok=True)
        with (crash_dir/"crash.log").open("a",encoding="utf-8") as f:
            f.write("\\n"+datetime.now().isoformat()+"\\n")
            traceback.print_exception(exc,value,tb,file=f)
        if messagebox.askyesno("JARVIS Recovery","ایک خرابی ہوئی ہے۔ کیا JARVIS دوبارہ شروع کیا جائے؟"):
            os.execl(sys.executable,sys.executable,*sys.argv)
    def duplicates(self):
        folder = filedialog.askdirectory(title="Folder to scan for duplicate files")
        if folder: threading.Thread(target=self.engine.find_duplicates, args=(folder,), daemon=True).start()
    def backup(self):
        folder = filedialog.askdirectory(title="Choose folder to back up")
        if folder:
            dest = filedialog.askdirectory(title="Choose backup destination")
            if dest: threading.Thread(target=self.engine.backup_folder, args=(folder,dest), daemon=True).start()
    def settings(self):
        win=tk.Toplevel(self); win.title("JARVIS Settings / AI Model"); win.configure(bg=PANEL); win.geometry("560x430")
        cfg=self.engine.get_settings()
        fields={}
        for label,key in [("AI Provider (OpenAI-compatible / Gemini)","provider"),("Model","model"),("API Base URL","base_url"),("API Key","api_key"),("Voice language (en-US / ur-PK / pa-IN)","voice_language")]:
            tk.Label(win,text=label,bg=PANEL,fg=GOLD).pack(anchor="w",padx=18,pady=(10,2))
            var=tk.StringVar(value=cfg.get(key,""))
            ent=ttk.Entry(win,textvariable=var,show="*" if key=="api_key" else None)
            ent.pack(fill="x",padx=18); fields[key]=var
        offline=tk.BooleanVar(value=bool(cfg.get("offline_mode",False)))
        tk.Checkbutton(win,text="Offline mode (local commands only)",variable=offline,bg=PANEL,fg="white",selectcolor="#0b1422",activebackground=PANEL).pack(anchor="w",padx=18,pady=10)
        def save():
            values={k:v.get().strip() for k,v in fields.items()}
            values["offline_mode"]=offline.get()
            self.engine.save_settings(values)
            messagebox.showinfo("Settings","Settings saved locally.")
            win.destroy()
        ttk.Button(win,text="SAVE SETTINGS",command=save).pack(pady=18)
    def history(self):
        rows=self.engine.command_history()
        self.write_log("VOICE / COMMAND HISTORY:")
        for row in rows[-30:]: self.write_log(row)
    def security_guard(self):
        win=tk.Toplevel(self); win.title("Permission & Security Guard"); win.configure(bg=PANEL); win.geometry("520x300")
        tk.Label(win,text="حساس کام کرنے سے پہلے اجازت لازمی ہے",bg=PANEL,fg=GOLD,font=("Segoe UI",14,"bold")).pack(pady=18)
        tk.Label(win,text="Wi-Fi کنٹرول پہلے ہی تصدیقی ڈائیلاگ استعمال کرتا ہے.\nفائل حذف کرنا، سسٹم سیٹنگز بدلنا، کوڈ چلانا یا خودکار اپڈیٹ خاموشی سے نہیں ہوگا.\nہر نئی حساس کارروائی سے پہلے واضح منظوری لی جائے گی.",bg=PANEL,fg="white",justify="left",wraplength=460).pack(padx=20,pady=12)
        ttk.Button(win,text="CLOSE",command=win.destroy).pack(pady=12)
    def recovery_status(self):
        crash=Path(os.getenv("APPDATA",str(Path.home())))/"SheharyarJarvis59"/"crash.log"
        count=0
        try:
            if crash.exists(): count=len(crash.read_text(encoding="utf-8",errors="ignore").splitlines())
        except Exception: pass
        self.write_log("Automatic Recovery: crash log checked; log lines: "+str(count)+". GUI callback crash restart prompt is enabled.")
    def self_development(self):
        self.write_log("Self-development: محفوظ اپڈیٹس اور مجوزہ فیچرز کی جانچ؛ خودکار کوڈ تبدیلی نہیں ہوگی۔")
        self.write_log("اپ گریڈ صرف بیک اپ، تبدیلی کے جائزے اور آپ کی اجازت کے بعد ہوگا۔")
    def _close(self):
        self.engine.close()
        self.destroy()

if __name__ == "__main__":
    JarvisDesktop().mainloop()
