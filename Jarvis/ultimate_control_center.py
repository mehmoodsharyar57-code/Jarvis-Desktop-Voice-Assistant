"""59 KING Ultimate Control Center: visible inventory and safe maintenance actions."""
from __future__ import annotations
import json
import os
import subprocess
import sys
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog

try:
    from jarvis_ultimate_services import FileTransfer, SystemDiagnostics, DirectMediaDownloader, BrowserLauncher, SelfDevelopmentStager
except ImportError:
    from .jarvis_ultimate_services import FileTransfer, SystemDiagnostics, DirectMediaDownloader, BrowserLauncher, SelfDevelopmentStager

try:
    from ultimate_platform import BackupManager, TestRunner, AIProviderConfig
except ImportError:
    from .ultimate_platform import BackupManager, TestRunner, AIProviderConfig

APP_DIR = Path(os.getenv("APPDATA", str(Path.home()))) / "SheharyarJarvis"
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Counted inventory: status describes the current codebase, not a promise.
FEATURES = [
("01","Urdu/English Voice Assistant","scaffolded"),("02","AI Chat / Provider Switching","scaffolded"),
("03","Mouse & Keyboard Control","scaffolded"),("04","Screen Assistant / Capture","scaffolded"),
("05","Local File & Folder Manager","scaffolded"),("06","Installed App Launcher","scaffolded"),
("07","Plugin & App Connection Hub","scaffolded"),("08","Website Link / Basic Web Task","scaffolded"),
("09","REST API Connector","scaffolded"),("10","GitHub Repository Workflow","scaffolded"),
("11","AI Code Lab / Improvement Proposals","scaffolded"),("12","Smart Memory","scaffolded"),
("13","Task Scheduler","scaffolded"),("14","Multi-task Worker Pool","scaffolded"),
("15","Error Log Monitor","scaffolded"),("16","Reviewed Python Repair Helper","scaffolded"),
("17","Voice Authentication (optional dependencies)","scaffolded"),("18","Offline Mode Switch","scaffolded"),
("19","AI Provider Configuration","scaffolded"),("20","Plugin Manifest Validation","scaffolded"),
("21","Feature Registry / Status Tracking","scaffolded"),("22","Manual Project Backup","scaffolded"),
("23","Backup Restore to New Folder","scaffolded"),("24","Explicit Test Runner","scaffolded"),
("25","SHA-256 Verified Update Download","scaffolded"),
("26","Self-Development: Generate & Review New Code","planned"),
("27","Self-Development: Approved Code Integration","planned"),
("28","Image-Guided Theme / UI Redesign","planned"),
("29","Full Browser Automation (click/type/forms)","planned"),
("30","Universal Plugin Marketplace / Installer","planned"),
("31","YouTube OAuth / Channel Management","planned"),
("32","AI App Builder / EXE & Portable Packaging","planned"),
("33","Automatic Scheduled Full-App Backup","planned"),
("34","Verified One-Click Rollback / Recovery","planned"),
("35","Full PC Control Beyond Current Allowlist","planned"),
("36","Offline Local LLM Runtime & Model Manager","planned"),
]

class UltimateControlCenter:
    def __init__(self, app):
        self.app = app
        self.win = tk.Toplevel(app)
        self.win.title("59 KING — Ultimate AI Control Center")
        self.win.geometry("940x700")
        self.win.minsize(760, 560)
        self.win.configure(bg="#09080b")
        self.backups = BackupManager(APP_DIR / "backups")
        self.providers = AIProviderConfig(APP_DIR / "ultimate")
        self._build()

    def _build(self):
        gold="#f2bd55"; panel="#130d10"; fg="#f4e8d0"
        tk.Label(self.win,text="♛ 59 KING — ULTIMATE AI CONTROL CENTER",bg="#09080b",fg=gold,
                 font=("Segoe UI",17,"bold")).pack(pady=(14,4))
        tk.Label(self.win,text=f"Feature inventory: {len(FEATURES)} | Existing foundations and future work shown separately",
                 bg="#09080b",fg=fg).pack(pady=(0,10))
        body=tk.Frame(self.win,bg="#09080b"); body.pack(fill="both",expand=True,padx=14,pady=8)
        left=tk.Frame(body,bg=panel); left.pack(side="left",fill="both",expand=True,padx=(0,8))
        right=tk.Frame(body,bg=panel,width=265); right.pack(side="right",fill="y")
        self.tree=ttk.Treeview(left,columns=("status",),show="tree headings")
        self.tree.heading("#0",text="FEATURE"); self.tree.heading("status",text="CURRENT STATUS")
        self.tree.column("#0",width=500); self.tree.column("status",width=170,anchor="center")
        self.tree.pack(fill="both",expand=True,padx=8,pady=8)
        for num,name,status in FEATURES:
            label="موجودہ بنیاد / جزوی" if status=="scaffolded" else "ابھی بنانا باقی"
            self.tree.insert("", "end", text=f"{num}. {name}", values=(label,))
        tk.Label(right,text="MAINTENANCE & CONNECTIONS",bg=panel,fg=gold,
                 font=("Segoe UI",11,"bold")).pack(padx=10,pady=12)
        self._button(right,"پروجیکٹ بیک اَپ بنائیں",self.make_backup)
        self._button(right,"بیک اَپ بحال کریں (نیا فولڈر)",self.restore_backup)
        self._button(right,"پروجیکٹ ٹیسٹ چلائیں",self.run_tests)
        self._button(right,"AI Provider سیٹنگ محفوظ کریں",self.save_provider)
        self._button(right,"موجودہ AI Provider دکھائیں",self.show_providers)
        self._button(right,"PC Health مکمل رپورٹ",self.system_report)
        self._button(right,"فائل USB / فولڈر میں کاپی کریں",self.copy_to_drive)
        self._button(right,"ویب سائٹ کھولیں",self.open_website)
        self._button(right,"مجاز Direct Media URL ڈاؤنلوڈ",self.download_direct_file)
        self._button(right,"Self-Development کوڈ تجویز بنائیں",self.stage_code_proposal)
        tk.Label(right,text="نوٹ: Self-development، مکمل browser automation، YouTube OAuth اور مقامی offline LLM ابھی مکمل نہیں۔",
                 bg=panel,fg=fg,wraplength=230,justify="left").pack(padx=12,pady=14)
        self.output=tk.Text(right,height=9,bg="#09080b",fg=fg,wrap="word")
        self.output.pack(fill="x",padx=10,pady=8)

    def _button(self,parent,label,command):
        ttk.Button(parent,text=label,command=command).pack(fill="x",padx=10,pady=5)

    def _log(self,value):
        self.output.insert("end",str(value)+"\n"); self.output.see("end")

    def make_backup(self):
        source=filedialog.askdirectory(title="JARVIS project folder منتخب کریں",parent=self.win)
        if not source:return
        try:
            path=self.backups.create(source); self._log("Backup: "+str(path))
            messagebox.showinfo("Backup","بیک اَپ بن گیا:\n"+str(path),parent=self.win)
        except Exception as exc: messagebox.showerror("Backup",str(exc),parent=self.win)

    def restore_backup(self):
        snapshot=filedialog.askdirectory(title="Backup snapshot منتخب کریں",initialdir=str(self.backups.root),parent=self.win)
        if not snapshot:return
        destination=filedialog.askdirectory(title="وہ parent folder منتخب کریں جہاں نیا restore folder بنے",parent=self.win)
        if not destination:return
        target=Path(destination)/("JARVIS-Restored-"+Path(snapshot).name)
        try:
            self.backups.restore(snapshot,target); self._log("Restored to: "+str(target))
            messagebox.showinfo("Restore","بیک اَپ نئے فولڈر میں بحال ہو گیا:\n"+str(target),parent=self.win)
        except Exception as exc: messagebox.showerror("Restore",str(exc),parent=self.win)

    def run_tests(self):
        def worker():
            try:
                result=TestRunner().run([sys.executable,"-m","unittest","discover","-s","tests","-v"],
                                        cwd=PROJECT_ROOT,timeout=180)
                message="Tests passed" if result["passed"] else "Tests failed / no tests found"
                self.win.after(0,lambda:self._log(message+"\n"+result["stdout"]+"\n"+result["stderr"]))
            except Exception as exc:
                self.win.after(0,lambda:self._log("Test error: "+str(exc)))
        import threading
        threading.Thread(target=worker,daemon=True).start()
        self._log("Test run started…")

    def save_provider(self):
        win=tk.Toplevel(self.win); win.title("AI Provider Configuration"); win.geometry("420x240")
        provider=tk.StringVar(value="OpenAI / ChatGPT"); model=tk.StringVar(value="")
        tk.Label(win,text="Provider").pack(anchor="w",padx=12,pady=(12,2))
        ttk.Combobox(win,textvariable=provider,state="readonly",
                     values=["OpenAI / ChatGPT","Google Gemini","Claude","DeepSeek","Groq","Ollama","OpenRouter","Mistral","Custom"]).pack(fill="x",padx=12)
        tk.Label(win,text="Model name").pack(anchor="w",padx=12,pady=(10,2))
        ttk.Entry(win,textvariable=model).pack(fill="x",padx=12)
        def save():
            if not model.get().strip(): messagebox.showwarning("Model","Model name لکھیں",parent=win); return
            self.providers.save_provider(provider.get(),model.get().strip(),False)
            self._log("Provider config saved (API secret is not stored here)."); win.destroy()
        ttk.Button(win,text="Save configuration",command=save).pack(pady=14)

    def show_providers(self):
        self._log(json.dumps(self.providers.list_providers(),ensure_ascii=False,indent=2))

    def system_report(self):
        try:
            report = SystemDiagnostics().snapshot()
            self._log("PC HEALTH REPORT:\\n" + json.dumps(report, ensure_ascii=False, indent=2))
        except Exception as exc:
            messagebox.showerror("System report", str(exc), parent=self.win)

    def copy_to_drive(self):
        source = filedialog.askopenfilename(parent=self.win, title="کاپی کرنے والی فائل منتخب کریں")
        if not source:
            return
        destination = filedialog.askdirectory(parent=self.win, title="USB یا منزل والا فولڈر منتخب کریں")
        if not destination:
            return
        if not messagebox.askyesno("اجازت", "کیا یہ فائل منتخب منزل میں کاپی کرنی ہے؟\\n" + source + "\\n→ " + destination, parent=self.win):
            return
        try:
            target = FileTransfer.copy_file(source, destination)
            self._log("File copied and size-verified: " + str(target))
            messagebox.showinfo("کامیابی", "فائل کاپی اور سائز ویریفائی ہوگیا۔\\n" + str(target), parent=self.win)
        except Exception as exc:
            messagebox.showerror("Copy failed", str(exc), parent=self.win)

    def open_website(self):
        url = simpledialog.askstring("ویب سائٹ", "مکمل HTTP/HTTPS لنک لکھیں:", parent=self.win)
        if not url:
            return
        try:
            BrowserLauncher.open_website(url)
            self._log("Website open requested: " + url)
        except Exception as exc:
            messagebox.showerror("Website", str(exc), parent=self.win)

    def download_direct_file(self):
        url = simpledialog.askstring("Direct download", "مجاز direct file/media URL لکھیں:", parent=self.win)
        if not url:
            return
        destination = filedialog.asksaveasfilename(parent=self.win, title="فائل محفوظ کریں")
        if not destination:
            return
        if not messagebox.askyesno("Download permission", "کیا یہ direct URL ڈاؤنلوڈ کرنا ہے؟\\n" + url, parent=self.win):
            return
        def worker():
            try:
                path = DirectMediaDownloader.download(url, destination)
                self.win.after(0, lambda: self._log("Downloaded: " + str(path)))
            except Exception as exc:
                error = str(exc)
                self.win.after(0, lambda e=error: messagebox.showerror("Download failed", e, parent=self.win))
        import threading
        threading.Thread(target=worker, daemon=True).start()
        self._log("Direct download started…")

    def stage_code_proposal(self):
        relative = simpledialog.askstring("Self-development", "پروجیکٹ کے اندر فائل کا relative path لکھیں (مثلاً Jarvis/example.py):", parent=self.win)
        if not relative:
            return
        reason = simpledialog.askstring("Reason", "یہ تبدیلی کیوں چاہیے؟", parent=self.win)
        if not reason:
            return
        proposed = filedialog.askopenfilename(parent=self.win, title="AI کی تیار کردہ proposed code فائل منتخب کریں", filetypes=[("Text / Python", "*.py *.txt *.json *.md"), ("All files", "*.*")])
        if not proposed:
            return
        try:
            text = Path(proposed).read_text(encoding="utf-8")
            stager = SelfDevelopmentStager(PROJECT_ROOT, APP_DIR / "staged-code")
            staged = stager.stage(relative, text, reason)
            self._log("Self-development proposal staged for review: " + str(staged))
            messagebox.showinfo("Proposal staged", "کوڈ ابھی تبدیل نہیں کیا گیا۔ پہلے proposal review اور tests کریں؛ approved apply الگ قدم ہے۔\\n" + str(staged), parent=self.win)
        except Exception as exc:
            messagebox.showerror("Self-development", str(exc), parent=self.win)
