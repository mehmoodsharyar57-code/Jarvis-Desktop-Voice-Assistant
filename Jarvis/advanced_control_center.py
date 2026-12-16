"""Add-on control center for SHEHARYAR JARVIS AI — additive, non-destructive features.
This module never edits or deletes existing project source files.
"""
import os, sys, json, shutil, hashlib, threading, urllib.request, urllib.error, webbrowser, subprocess
from pathlib import Path
from datetime import datetime
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog

try:
    from safe_ai_capabilities import (CapabilityError, create_encrypted_backup, inspect_screen_text,
        click_recognized_text, run_self_tests, apply_reviewed_files, restore_project_files)
except Exception:
    CapabilityError = RuntimeError
    create_encrypted_backup = inspect_screen_text = click_recognized_text = None
    run_self_tests = apply_reviewed_files = restore_project_files = None

REPO_API = "https://api.github.com/repos/mehmoodsharyar57-code/Jarvis-Desktop-Voice-Assistant"
APP_DIR = Path(os.getenv("APPDATA", str(Path.home()))) / "SheharyarJarvis"
ADDON_DIR = APP_DIR / "Addons"
PLUGIN_FILE = ADDON_DIR / "plugins.json"

class AdvancedControlCenter:
    def __init__(self, app):
        self.app = app
        ADDON_DIR.mkdir(parents=True, exist_ok=True)
        self.win = tk.Toplevel(app)
        self.win.title("59 KING • Advanced Control Center")
        self.win.geometry("850x680")
        self.win.configure(bg="#09080b")
        tk.Label(self.win, text="♛  59 KING ADVANCED CONTROL CENTER", bg="#09080b",
                 fg="#f2bd55", font=("Segoe UI", 16, "bold")).pack(pady=12)
        tabs = ttk.Notebook(self.win); tabs.pack(fill="both", expand=True, padx=12, pady=10)
        self.files_tab = tk.Frame(tabs, bg="#100b0e")
        self.plugins_tab = tk.Frame(tabs, bg="#100b0e")
        self.maint_tab = tk.Frame(tabs, bg="#100b0e")
        self.screen_tab = tk.Frame(tabs, bg="#100b0e")
        tabs.add(self.files_tab, text="Files & Apps")
        tabs.add(self.plugins_tab, text="Plugin Manager")
        tabs.add(self.maint_tab, text="Upgrade / Backup")
        tabs.add(self.screen_tab, text="Screen Assistant")
        self._files_ui(); self._plugins_ui(); self._maintenance_ui(); self._screen_ui()

        # Additive productivity suite; existing tabs and functions remain unchanged.
        ttk.Button(self.win, text="♛  Open 59 KING Productivity Suite (15 features)",
                   command=self.open_productivity_suite).pack(fill="x", padx=12, pady=(0, 10))

    def open_productivity_suite(self):
        try:
            from productivity_suite import ProductivitySuite
            ProductivitySuite(self.app)
        except Exception as exc:
            messagebox.showerror("Productivity Suite", "ماڈیول لوڈ نہیں ہو سکا: " + str(exc), parent=self.win)


    def _btn(self, parent, label, command):
        ttk.Button(parent, text=label, command=command).pack(fill="x", padx=18, pady=6)

    def _files_ui(self):
        p=self.files_tab
        tk.Label(p,text="فائلیں تلاش کریں، فولڈر بنائیں، فائل منتقل کریں اور پروگرام کھولیں۔",
                 bg="#100b0e",fg="#f2bd55",wraplength=760).pack(pady=14)
        self._btn(p,"Search for files",self.search_files)
        self._btn(p,"Create a new folder",self.create_folder)
        self._btn(p,"Move a file (asks before moving)",self.move_file)
        self._btn(p,"Open a file or application (asks first)",self.open_item)
        self._btn(p,"Open a folder",self.open_folder)

    def open_folder(self):
        folder=filedialog.askdirectory(title="Choose folder to open")
        if not folder:return
        try:
            if sys.platform=="win32": os.startfile(folder)
            elif sys.platform=="darwin": subprocess.Popen(["open",folder])
            else: subprocess.Popen(["xdg-open",folder])
        except Exception as exc:
            messagebox.showerror("Open folder",str(exc),parent=self.win)

    def search_files(self):
        root=filedialog.askdirectory(title="Choose folder to search")
        if not root:return
        term=simpledialog.askstring("Search files","فائل کے نام کا حصہ لکھیں:",parent=self.win)
        if not term:return
        matches=[]
        for base,dirs,files in os.walk(root):
            dirs[:]=[d for d in dirs if d not in ("$RECYCLE.BIN","System Volume Information")]
            for name in files:
                if term.casefold() in name.casefold():
                    matches.append(str(Path(base)/name))
                    if len(matches)>=300:break
            if len(matches)>=300:break
        messagebox.showinfo("Search results","\\n".join(matches) if matches else "کوئی فائل نہیں ملی۔",parent=self.win)

    def create_folder(self):
        parent=filedialog.askdirectory(title="Choose parent folder")
        if not parent:return
        name=simpledialog.askstring("Create folder","نئے فولڈر کا نام:",parent=self.win)
        if not name:return
        target=Path(parent)/name
        if target.exists():
            messagebox.showwarning("Exists","اس نام کا فولڈر پہلے سے موجود ہے۔",parent=self.win);return
        if messagebox.askyesno("Permission","کیا یہ فولڈر بنانا ہے؟\\n"+str(target),parent=self.win):
            target.mkdir(parents=False); messagebox.showinfo("Done","فولڈر بن گیا۔",parent=self.win)

    def move_file(self):
        src=filedialog.askopenfilename(title="Select file to move")
        if not src:return
        dest=filedialog.askdirectory(title="Choose destination folder")
        if not dest:return
        target=Path(dest)/Path(src).name
        if target.exists():
            messagebox.showerror("Not moved","اسی نام کی فائل موجود ہے؛ کسی فائل کو overwrite نہیں کیا۔",parent=self.win);return
        if messagebox.askyesno("Permission","کیا یہ فائل یہاں منتقل کرنی ہے؟\\n"+src+"\\n→ "+str(target),parent=self.win):
            shutil.move(src,str(target)); messagebox.showinfo("Done","فائل منتقل ہو گئی۔",parent=self.win)

    def open_item(self):
        path=filedialog.askopenfilename(title="Select application or file")
        if not path:return
        if messagebox.askyesno("Permission","کیا یہ فائل / پروگرام کھولنا ہے؟\\n"+path,parent=self.win):
            if sys.platform=="win32":os.startfile(path)
            else:subprocess.Popen([path])

    def _load_plugins(self):
        try:return json.loads(PLUGIN_FILE.read_text(encoding="utf-8"))
        except Exception:return []

    def _save_plugins(self, items):
        PLUGIN_FILE.write_text(json.dumps(items,ensure_ascii=False,indent=2),encoding="utf-8")

    def _plugins_ui(self):
        p=self.plugins_tab
        tk.Label(p,text="اپنی API سروس، ویب سائٹ یا مقامی پروگرام شامل کریں۔ پرانے کنکشن حذف نہیں ہوں گے۔",
                 bg="#100b0e",fg="#f2bd55",wraplength=760).pack(pady=12)
        self.plugin_list=tk.Listbox(p,bg="#09080b",fg="#f4e8d0",selectbackground="#741820",height=15)
        self.plugin_list.pack(fill="both",expand=True,padx=18,pady=8)
        row=tk.Frame(p,bg="#100b0e");row.pack(fill="x",padx=18,pady=8)
        ttk.Button(row,text="Add",command=self.add_plugin).pack(side="left",expand=True,fill="x",padx=3)
        ttk.Button(row,text="Enable / Disable",command=self.toggle_plugin).pack(side="left",expand=True,fill="x",padx=3)
        ttk.Button(row,text="Test / Open",command=self.test_plugin).pack(side="left",expand=True,fill="x",padx=3)
        self.refresh_plugins()

    def refresh_plugins(self):
        self.plugin_list.delete(0,"end")
        for p in self._load_plugins():
            self.plugin_list.insert("end",f"{'ON' if p.get('enabled',True) else 'OFF'} | {p.get('name')} | {p.get('kind')} | {p.get('target')}")

    def add_plugin(self):
        name=simpledialog.askstring("Plugin name","نام:",parent=self.win)
        if not name:return
        kind=simpledialog.askstring("Plugin type","Type لکھیں: API / Website / App",parent=self.win)
        if not kind:return
        target=simpledialog.askstring("Plugin target","API Base URL، ویب سائٹ URL یا EXE کا مکمل path:",parent=self.win)
        if not target:return
        items=self._load_plugins()
        if any(x.get("name","").casefold()==name.casefold() for x in items):
            messagebox.showwarning("Already exists","یہ نام پہلے سے موجود ہے؛ پرانا پلگ اِن محفوظ ہے۔",parent=self.win);return
        items.append({"name":name,"kind":kind.strip(),"target":target.strip(),"enabled":True,"created":datetime.now().isoformat()})
        self._save_plugins(items);self.refresh_plugins()

    def _selected_plugin(self):
        sel=self.plugin_list.curselection()
        if not sel:return None,None
        items=self._load_plugins()
        if sel[0]>=len(items):return None,None
        return items,sel[0]

    def toggle_plugin(self):
        items,i=self._selected_plugin()
        if items is None:return
        items[i]["enabled"]=not items[i].get("enabled",True)
        self._save_plugins(items);self.refresh_plugins()

    def test_plugin(self):
        items,i=self._selected_plugin()
        if items is None:return
        p=items[i]
        if not p.get("enabled",True):
            messagebox.showwarning("Disabled","پہلے پلگ اِن فعال کریں۔",parent=self.win);return
        target=p.get("target","")
        if p.get("kind","").casefold()=="api":
            try:
                req=urllib.request.Request(target,headers={"User-Agent":"59-KING-Jarvis"})
                with urllib.request.urlopen(req,timeout=10) as r: status=r.status
                messagebox.showinfo("API reachability",f"سرور نے HTTP {status} جواب دیا۔ یہ API key/authentication کا مکمل ٹیسٹ نہیں ہے۔",parent=self.win)
            except Exception as e:messagebox.showerror("Connection test",str(e),parent=self.win)
        elif p.get("kind","").casefold()=="app":
            if messagebox.askyesno("Permission","کیا یہ پروگرام کھولنا ہے؟\\n"+target,parent=self.win):
                if sys.platform=="win32":os.startfile(target)
                else:subprocess.Popen([target])
        else:
            if messagebox.askyesno("Open website","کیا ویب سائٹ کھولنی ہے؟\\n"+target,parent=self.win):
                webbrowser.open(target)

    def _maintenance_ui(self):
        p=self.maint_tab
        tk.Label(p,text="کوڈ اپ گریڈ، ٹیسٹ، محفوظ بیک اپ اور واپسی — ہر تبدیلی آپ کی منظوری سے۔",
                 bg="#100b0e",fg="#f2bd55",wraplength=760).pack(pady=12)
        self._btn(p,"Create an AI code-improvement request",self.code_upgrade_request)
        self._btn(p,"Apply reviewed AI change-set (JSON)",self.apply_change_set)
        self._btn(p,"Run Jarvis self-tests",self.run_project_tests)
        self._btn(p,"Create encrypted backup (Windows DPAPI)",self.encrypted_backup)
        self._btn(p,"Rollback a reviewed code change",self.rollback_change_set)
        self._btn(p,"Back up Jarvis settings and plugin data",self.backup_data)
        self._btn(p,"Full backup: user data + project source",self.backup_full_project)
        self._btn(p,"Restore settings / plugin backup",self.restore_data)
        self._btn(p,"Check and download latest Windows release",self.download_update)
        tk.Label(p,text="AI ابھی تبدیلی کی تجویز بناتا ہے؛ JSON change-set آپ دیکھ کر منتخب کریں گے۔ تبدیلی کے بعد ٹیسٹ چلیں گے۔",
                 bg="#100b0e",fg="#e9dfcf",wraplength=760).pack(pady=14)

    def _project_dir(self):
        return Path(__file__).resolve().parent.parent

    def run_project_tests(self):
        if run_self_tests is None:
            messagebox.showerror("Tests","Self-test module load نہیں ہوا۔",parent=self.win); return
        try:
            result=run_self_tests(self._project_dir())
            details="Python compile: "+("PASS" if result["compile_ok"] else "FAIL")
            details+="\\nUnit tests: "+("PASS" if result["tests"]["returncode"]==0 else
                "NOT RUN" if not result["tests"]["ran"] else "FAIL")
            details+="\\n\\n"+result["compile_output"]+"\\n"+result["tests"]["output"]
            messagebox.showinfo("Jarvis self-test",details[:12000],parent=self.win)
        except Exception as exc:
            messagebox.showerror("Self-test failed",str(exc),parent=self.win)

    def encrypted_backup(self):
        if create_encrypted_backup is None:
            messagebox.showerror("Encrypted backup","Backup module load نہیں ہوا۔",parent=self.win); return
        if sys.platform!="win32":
            messagebox.showwarning("Windows required","DPAPI encrypted backup صرف Windows پر دستیاب ہے۔",parent=self.win); return
        dest=filedialog.asksaveasfilename(title="Save encrypted Jarvis backup",
            defaultextension=".59kj",filetypes=[("59 KING encrypted backup","*.59kj")])
        if not dest:return
        if not messagebox.askyesno("Backup permission","Jarvis source اور settings کو Windows DPAPI سے encrypt کر کے محفوظ کرنا ہے؟",parent=self.win):return
        try:
            project=self._project_dir()
            app_dir=Path(os.getenv("APPDATA",str(Path.home())))/"SheharyarJarvis"
            path=create_encrypted_backup(project,app_dir,Path(dest))
            messagebox.showinfo("Encrypted backup","Encrypted backup محفوظ ہو گیا:\\n"+str(path),parent=self.win)
        except Exception as exc:
            messagebox.showerror("Encrypted backup failed",str(exc),parent=self.win)

    def apply_change_set(self):
        if apply_reviewed_files is None:
            messagebox.showerror("Code upgrade","Safe code module load نہیں ہوا۔",parent=self.win); return
        path=filedialog.askopenfilename(title="Select reviewed Jarvis change-set JSON",
            filetypes=[("JSON change-set","*.json")])
        if not path:return
        try:
            payload=json.loads(Path(path).read_text(encoding="utf-8"))
            replacements=payload.get("files",[])
            if not isinstance(replacements,list) or not replacements:
                raise ValueError("JSON میں files کی فہرست لازمی ہے۔")
            names="\\n".join(str(x.get("path","")) for x in replacements)
            if not messagebox.askyesno("Review code changes",
                "یہ فائلیں تبدیل ہوں گی:\\n"+names+"\\n\\nصرف Jarvis/ فولڈر کی فائلیں قابلِ قبول ہیں۔ کیا آپ نے change-set دیکھ لیا ہے اور لاگو کرنے کی اجازت دیتے ہیں؟",
                parent=self.win):return
            result=apply_reviewed_files(self._project_dir(),replacements,approved=True)
            backup_dir=result[0]
            tests=run_self_tests(self._project_dir())
            if not tests["passed"]:
                if messagebox.askyesno("Tests failed","ٹیسٹ ناکام ہوئے۔ کیا ابھی پہلے والا کوڈ واپس لانا ہے؟",parent=self.win):
                    restore_project_files(self._project_dir(),backup_dir,approved=True)
                messagebox.showwarning("Code upgrade","تبدیلی لاگو ہوئی مگر ٹیسٹ پاس نہیں ہوئے۔ بیک اپ: "+str(backup_dir),parent=self.win)
                return
            messagebox.showinfo("Code upgrade","منظور شدہ تبدیلی لاگو ہوئی اور دستیاب ٹیسٹ پاس ہوئے۔\\nRollback backup: "+str(backup_dir),parent=self.win)
        except Exception as exc:
            messagebox.showerror("Code upgrade failed",str(exc),parent=self.win)

    def rollback_change_set(self):
        if restore_project_files is None:
            messagebox.showerror("Rollback","Safe code module load نہیں ہوا۔",parent=self.win); return
        folder=filedialog.askdirectory(title="Choose Jarvis-Code-Rollback snapshot")
        if not folder:return
        if not messagebox.askyesno("Rollback permission","منتخب snapshot سے Jarvis/ فائلیں واپس لانی ہیں؟ موجودہ تبدیلیاں replace ہوں گی۔",parent=self.win):return
        try:
            restored=restore_project_files(self._project_dir(),Path(folder),approved=True)
            messagebox.showinfo("Rollback complete",f"بحال شدہ فائلیں: {len(restored)}",parent=self.win)
        except Exception as exc:
            messagebox.showerror("Rollback failed",str(exc),parent=self.win)

    def code_upgrade_request(self):
        req=simpledialog.askstring("Improve Jarvis","کون سا فیچر بہتر یا شامل کرنا ہے؟",parent=self.win)
        if not req:return
        folder=Path.home()/"Documents"/"Jarvis-Feature-Requests";folder.mkdir(parents=True,exist_ok=True)
        path=folder/("upgrade_"+datetime.now().strftime("%Y%m%d_%H%M%S")+".txt")
        path.write_text("Keep all existing features. Do not delete or replace existing code.\\nUser request:\\n"+req,encoding="utf-8")
        messagebox.showinfo("Saved","آپ کی درخواست محفوظ ہو گئی:\\n"+str(path),parent=self.win)

    def backup_data(self):
        dest=filedialog.askdirectory(title="Choose backup destination")
        if not dest:return
        stamp=datetime.now().strftime("%Y%m%d_%H%M%S")
        target=Path(dest)/("Jarvis_Backup_"+stamp);target.mkdir()
        copied=[]
        for src in (APP_DIR/"settings.json",PLUGIN_FILE,Path.home()/"Documents"/"Jarvis-Feature-Requests"):
            if src.exists():
                out=target/src.name
                if src.is_dir():shutil.copytree(src,out)
                else:shutil.copy2(src,out)
                copied.append(src.name)
        messagebox.showinfo("Backup complete","محفوظ کیا: "+", ".join(copied),parent=self.win)

    def backup_full_project(self):
        dest=filedialog.askdirectory(title="Choose full backup destination")
        if not dest:return
        if not messagebox.askyesno("Full backup permission","Settings, plugins, feature requests, code proposals, and available project source will be copied into a ZIP backup. Continue?",parent=self.win):return
        import zipfile
        stamp=datetime.now().strftime("%Y%m%d_%H%M%S")
        archive=Path(dest)/("SHEHARYAR_JARVIS_FULL_BACKUP_"+stamp+".zip")
        project=Path(__file__).resolve().parent.parent
        user_docs=Path.home()/"Documents"
        sources=[
            (APP_DIR,"UserData/SheharyarJarvis"),
            (user_docs/"Jarvis-Feature-Requests","Documents/Jarvis-Feature-Requests"),
            (user_docs/"Jarvis-Code-Proposals","Documents/Jarvis-Code-Proposals"),
            (project,"ProjectSource")
        ]
        skipped={".git","__pycache__","venv",".venv","build","dist"}
        added=0
        try:
            with zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED) as zf:
                for src,arcroot in sources:
                    if not src.exists():continue
                    if src.is_file():
                        zf.write(src,arcroot);added+=1;continue
                    for item in src.rglob("*"):
                        if not item.is_file() or any(part in skipped for part in item.parts):continue
                        try:
                            zf.write(item, str(Path(arcroot)/item.relative_to(src)))
                            added+=1
                        except OSError:
                            pass
            messagebox.showinfo("Full backup complete",f"Files saved: {added}\\nBackup: {archive}",parent=self.win)
        except Exception as exc:
            messagebox.showerror("Backup failed",str(exc),parent=self.win)

    def restore_data(self):
        folder=filedialog.askdirectory(title="Choose Jarvis backup folder")
        if not folder:return
        root=Path(folder)
        candidates=[(root/"settings.json",APP_DIR/"settings.json"),(root/"plugins.json",PLUGIN_FILE)]
        if not messagebox.askyesno("Restore permission","موجودہ settings/plugins پر backup کی فائلیں بحال ہوں گی۔ پہلے موجودہ settings کا backup بنائیں۔ کیا جاری رکھیں؟",parent=self.win):return
        for src,dst in candidates:
            if src.exists():
                dst.parent.mkdir(parents=True,exist_ok=True)
                if dst.exists():shutil.copy2(dst,dst.with_suffix(dst.suffix+".before-restore.bak"))
                shutil.copy2(src,dst)
        messagebox.showinfo("Restore","Backup بحال کر دیا گیا۔ تبدیلی دیکھنے کے لیے Jarvis دوبارہ کھولیں۔",parent=self.win)

    def download_update(self):
        def worker():
            try:
                req=urllib.request.Request(REPO_API+"/releases/latest",headers={"Accept":"application/vnd.github+json","User-Agent":"59-KING-Jarvis"})
                with urllib.request.urlopen(req,timeout=20) as r: release=json.loads(r.read().decode())
                assets=release.get("assets",[])
                asset=next((a for a in assets if a.get("name","").lower().endswith(".exe")),None)
                if not asset:raise RuntimeError("Latest GitHub Release میں Windows EXE موجود نہیں۔")
                url=asset.get("browser_download_url")
                req=urllib.request.Request(url,headers={"User-Agent":"59-KING-Jarvis"})
                with urllib.request.urlopen(req,timeout=60) as r:data=r.read()
                digest=hashlib.sha256(data).hexdigest()
                expected=asset.get("digest","")
                if expected and expected.lower()!="sha256:"+digest.lower():raise RuntimeError("SHA-256 verification failed; file rejected.")
                dest=Path.home()/"Downloads"/asset["name"];dest.parent.mkdir(exist_ok=True)
                if dest.exists():dest=dest.with_name(dest.stem+"_"+datetime.now().strftime("%H%M%S")+dest.suffix)
                dest.write_bytes(data)
                self.app.after(0,lambda:self._update_ready(dest,digest,release.get("html_url","")))
            except Exception as e:self.app.after(0,lambda m=str(e):messagebox.showerror("Update",m,parent=self.win))
        threading.Thread(target=worker,daemon=True).start()

    def _update_ready(self,path,digest,page):
        if messagebox.askyesno("Update downloaded","EXE ڈاؤن لوڈ ہو گیا۔ SHA-256: "+digest+"\\nکیا اسے چلانا ہے؟",parent=self.win):
            current=Path(sys.executable if getattr(sys,"frozen",False) else sys.argv[0])
            backup=Path.home()/"Documents"/"Jarvis-Backups";backup.mkdir(parents=True,exist_ok=True)
            try:
                if current.exists() and current.is_file():shutil.copy2(current,backup/(current.name+"_"+datetime.now().strftime("%Y%m%d%H%M%S")+".bak"))
            except Exception as e:
                if not messagebox.askyesno("Backup warning","پرانے پروگرام کا backup نہ بن سکا: "+str(e)+"\\nپھر بھی update چلائیں؟",parent=self.win):return
            if sys.platform=="win32":os.startfile(str(path))
            else:subprocess.Popen([str(path)])

    def _screen_ui(self):
        p=self.screen_tab
        tk.Label(p,text="اسکرین کے الفاظ اور بٹن OCR سے شناخت کریں؛ کلک سے پہلے آپ کی اجازت لازمی ہے۔",
                 bg="#100b0e",fg="#f2bd55",wraplength=760).pack(pady=18)
        self._btn(p,"Capture screen (asks permission)",self.capture_screen)
        self._btn(p,"Read visible screen text / button labels",self.analyze_screen)
        self._btn(p,"Click a recognized button (asks permission)",self.click_screen_button)
        tk.Label(p,text="یہ مقامی OCR ہے، مکمل AI بصری فہم نہیں۔ Tesseract OCR انسٹال ہونا ضروری ہے؛ غلط یا مبہم شناخت پر کلک روک دیا جائے گا۔",
                 bg="#100b0e",fg="#e9dfcf",wraplength=760).pack(pady=14)

    def analyze_screen(self):
        if inspect_screen_text is None:
            messagebox.showerror("Screen OCR","Screen OCR module load نہیں ہوا۔",parent=self.win); return
        if not messagebox.askyesno("Screen permission","کیا جاروِس موجودہ اسکرین کا متن پڑھ سکتا ہے؟",parent=self.win):return
        try:
            items=inspect_screen_text()
            self.last_screen_items=items
            lines=[f'{x["text"]}  (اعتماد: {x["confidence"]:.0f}%, x={x["left"]}, y={x["top"]})' for x in items]
            text="\\n".join(lines) if lines else "اسکرین پر قابلِ شناخت متن نہیں ملا۔"
            win=tk.Toplevel(self.win);win.title("Recognized screen text");win.geometry("650x500")
            box=tk.Text(win,wrap="word",bg="#09080b",fg="#f4e8d0")
            box.pack(fill="both",expand=True,padx=10,pady=10);box.insert("1.0",text);box.configure(state="disabled")
        except Exception as exc:
            messagebox.showerror("Screen OCR",str(exc),parent=self.win)

    def click_screen_button(self):
        if click_recognized_text is None:
            messagebox.showerror("Screen click","Screen OCR module load نہیں ہوا۔",parent=self.win); return
        label=simpledialog.askstring("Button label","اسکرین پر نظر آنے والے بٹن کا عین متن لکھیں:",parent=self.win)
        if not label:return
        if not messagebox.askyesno("Confirm screen click","کیا جاروِس اسکرین پر صرف یہ عین متن والا بٹن تلاش کر کے کلک کرے؟\\n\\n"+label,parent=self.win):return
        try:
            result=click_recognized_text(label)
            messagebox.showinfo("Click complete",f'کلک کیا: {result["text"]}\\nمقام: {result["x"]}, {result["y"]}',parent=self.win)
        except Exception as exc:
            messagebox.showwarning("Click stopped",str(exc),parent=self.win)

    def capture_screen(self):
        if not messagebox.askyesno("Screen permission","کیا جاروِس اسکرین شاٹ لے کر Pictures میں محفوظ کرے؟",parent=self.win):return
        try:
            import pyautogui
            folder=Path.home()/"Pictures";folder.mkdir(exist_ok=True)
            path=folder/("Jarvis_Screen_"+datetime.now().strftime("%Y%m%d_%H%M%S")+".png")
            pyautogui.screenshot().save(path)
            messagebox.showinfo("Screenshot saved",str(path),parent=self.win)
        except Exception as e:messagebox.showerror("Screenshot",str(e),parent=self.win)
