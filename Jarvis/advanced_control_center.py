"""Add-on control center for SHEHARYAR JARVIS AI — additive tools with approval gates."""
import os, sys, json, shutil, hashlib, threading, urllib.request, urllib.error, webbrowser, subprocess
from pathlib import Path
from datetime import datetime
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog

try:
    from self_development import SelfDevelopmentWindow
except Exception:
    SelfDevelopmentWindow = None

try:
    from pc_control import PCControlWindow
except Exception:
    PCControlWindow = None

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
        self._btn(p,"FULL PC CONTROL — voice/text command panel",self.open_pc_control)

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


    def open_pc_control(self):
        if PCControlWindow is None:
            messagebox.showerror("Full PC Control", "PC control module load نہیں ہو سکا۔", parent=self.win)
            return
        PCControlWindow(self.app)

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
        tk.Label(p,text="کوڈ اپ گریڈ، اپ ڈیٹ اور بیک اپ — تمام تبدیلیاں آپ کی اجازت سے۔",
                 bg="#100b0e",fg="#f2bd55",wraplength=760).pack(pady=12)
        self._btn(p,"Open Safe Self-Development Engine",self.open_self_development)
        self._btn(p,"Ask Connected AI to Plan a Self-Upgrade",self.ai_self_upgrade)
        self._btn(p,"Create an AI code-improvement request",self.code_upgrade_request)
        self._btn(p,"Full backup before code changes",self.backup_full_project)
        self._btn(p,"Back up Jarvis settings and plugin data",self.backup_data)
        self._btn(p,"Full backup: user data + project source",self.backup_full_project)
        self._btn(p,"Restore settings / plugin backup",self.restore_data)
        self._btn(p,"Check and download latest Windows release",self.download_update)
        tk.Label(p,text="محفوظ Self Development: کوڈ تجزیہ، بیک اپ، منظور شدہ پیچ اور rollback۔",
                 bg="#100b0e",fg="#e9dfcf",wraplength=760).pack(pady=14)

    def open_self_development(self):
        if SelfDevelopmentWindow is None:
            messagebox.showerror("Self Development", "Self-development module load نہیں ہو سکا۔", parent=self.win)
            return
        SelfDevelopmentWindow(self.app)

    def ai_self_upgrade(self):
        req=simpledialog.askstring(
            "59 KING AI Self-Upgrade",
            "کیا چیز اپ گریڈ کرنی ہے؟ مثال: نئی زبان، نیا فیچر، تھیم یا بگ فکس:",
            parent=self.win
        )
        if not req:
            return
        if not getattr(self.app, "settings", {}).get("api_key"):
            messagebox.showwarning(
                "AI connection required",
                "پہلے AI Connections میں ChatGPT یا Gemini کی درست API Key لگا کر Test Connection کریں۔",
                parent=self.win
            )
            return
        folder=Path.home()/"Documents"/"Jarvis-Feature-Requests"
        folder.mkdir(parents=True,exist_ok=True)
        path=folder/("self_upgrade_"+datetime.now().strftime("%Y%m%d_%H%M%S")+".txt")
        path.write_text(
            "59 KING JARVIS SELF-UPGRADE REQUEST\\n"
            "Preserve every existing feature; do not delete or silently replace working functions.\\n"
            "Prepare a minimal, file-by-file implementation plan, dependencies, tests, backup and rollback steps.\\n"
            "Do not claim code has been changed. Require explicit user approval before applying source changes.\\n\\n"
            "User request:\\n"+req,
            encoding="utf-8"
        )
        prompt=(
            "You are the upgrade planner for SHEHARYAR JARVIS AI — 59 KING Edition. "
            "The user wants this self-upgrade: "+req+"\\n"
            "Preserve all existing functions and the current red/black/gold Jarvis interface unless the user explicitly requests a theme change. "
            "Return a practical implementation plan with exact modules/files to inspect, minimal changes, dependencies, tests, backup and rollback. "
            "Clearly distinguish what can be done locally from what needs an API or user permission. "
            "Do not say you edited files or installed anything; this is a proposal only. "
            "Reply in Urdu script."
        )
        self.app.ask_ai(prompt)
        messagebox.showinfo(
            "Upgrade request sent",
            "آپ کی درخواست محفوظ کر دی گئی ہے اور منسلک AI کو اپ گریڈ پلان بنانے کے لیے بھیج دی گئی ہے.\\n"
            "اصل پروگرام کے کوڈ میں تبدیلی ابھی خودکار طور پر لاگو نہیں ہوئی؛ پہلے پلان، بیک اپ، ٹیسٹ اور آپ کی منظوری ضروری ہے.\\n"
            "Saved: "+str(path),
            parent=self.win
        )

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
        tk.Label(p,text="اسکرین شاٹ محفوظ کریں؛ اسے دیکھنے کے بعد آپ فیصلہ کریں کہ کون سا بٹن دبانا ہے۔",
                 bg="#100b0e",fg="#f2bd55",wraplength=760).pack(pady=18)
        self._btn(p,"Capture screen (asks permission)",self.capture_screen)
        tk.Label(p,text="خودکار بصری سمجھ / بٹن شناخت کے لیے vision-model API integration اگلا مرحلہ ہے؛ یہ بٹن ابھی screenshot محفوظ کرتا ہے۔",
                 bg="#100b0e",fg="#e9dfcf",wraplength=760).pack(pady=14)

    def capture_screen(self):
        if not messagebox.askyesno("Screen permission","کیا جاروِس اسکرین شاٹ لے کر Pictures میں محفوظ کرے؟",parent=self.win):return
        try:
            import pyautogui
            folder=Path.home()/"Pictures";folder.mkdir(exist_ok=True)
            path=folder/("Jarvis_Screen_"+datetime.now().strftime("%Y%m%d_%H%M%S")+".png")
            pyautogui.screenshot().save(path)
            messagebox.showinfo("Screenshot saved",str(path),parent=self.win)
        except Exception as e:messagebox.showerror("Screenshot",str(e),parent=self.win)
