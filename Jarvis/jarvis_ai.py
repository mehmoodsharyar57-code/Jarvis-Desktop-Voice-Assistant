import os
import sys
import shutil
import threading
import subprocess
import webbrowser
import urllib.parse
import urllib.request
import platform
import socket
import json
import queue
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
from pathlib import Path
from datetime import datetime

APP = "SHEHARYAR JARVIS AI — 59 KING Edition"
BLUE = "#8b1e1e"  # armor red
BG = "#101316"   # graphite
CYAN = "#f2bd55" # gold

try:
    import psutil
except Exception:
    psutil = None
try:
    import pyttsx3
except Exception:
    pyttsx3 = None
try:
    import speech_recognition as sr
except Exception:
    sr = None

class JarvisApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP)
        self.geometry("1050x700")
        self.minsize(820, 570)
        self.configure(bg=BG)
        self.engine = None
        self.speech_queue = queue.Queue()
        self.speech_thread = threading.Thread(target=self._speech_worker, daemon=True)
        self.speech_thread.start()
        self.config_path = Path(os.getenv("APPDATA", str(Path.home()))) / "SheharyarJarvis" / "settings.json"
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        self.settings = {"provider":"OpenAI / ChatGPT","api_key":"","model":"gpt-4o-mini","base_url":"https://api.openai.com/v1","enabled":True}
        try:
            if self.config_path.exists():
                self.settings.update(json.loads(self.config_path.read_text(encoding="utf-8")))
        except Exception:
            pass
        self.chat_history = []
        try:
            import pyautogui
            self.gui = pyautogui
            self.gui.FAILSAFE = True
            self.gui.PAUSE = 0.15
        except Exception:
            self.gui = None
        self._build()
        self.say("السلام علیکم! جاروِس تیار ہے۔ آپ اردو یا انگریزی میں حکم دے سکتے ہیں۔")
        self.after(1500, self.refresh_health)

    def _build(self):
        head=tk.Frame(self,bg=BLUE,height=82); head.pack(fill="x")
        tk.Label(head,text="♛  SHEHARYAR JARVIS AI",bg=BLUE,fg="white",font=("Segoe UI",22,"bold")).pack(side="left",padx=20,pady=12)
        tk.Label(head,text="59 KING EDITION  •  DESKTOP CONTROL",bg=BLUE,fg=CYAN,font=("Segoe UI",10,"bold")).pack(side="left",padx=10)
        body=tk.Frame(self,bg=BG); body.pack(fill="both",expand=True,padx=14,pady=14)
        left=tk.Frame(body,bg="#25191a",width=235); left.pack(side="left",fill="y",padx=(0,12))
        tk.Label(left,text="SYSTEM STATUS",bg="#102c55",fg=CYAN,font=("Segoe UI",11,"bold")).pack(anchor="w",padx=14,pady=(16,8))
        self.health=tk.StringVar(value="چیک ہو رہا ہے...")
        tk.Label(left,textvariable=self.health,bg="#102c55",fg="white",justify="left",wraplength=205,font=("Segoe UI",10)).pack(anchor="w",padx=14)
        ttk.Button(left,text="Refresh system status",command=self.refresh_health).pack(fill="x",padx=12,pady=12)
        tk.Label(left,text="QUICK ACTIONS",bg="#102c55",fg=CYAN,font=("Segoe UI",11,"bold")).pack(anchor="w",padx=14,pady=(12,8))
        for label,cmd in [("Open YouTube",lambda:self.open_url("https://www.youtube.com")),("Open Chrome",self.open_chrome),("Choose file to copy",self.copy_file),("Copy to USB",self.copy_to_usb),("Take screenshot",self.screenshot)]:
            ttk.Button(left,text=label,command=cmd).pack(fill="x",padx=12,pady=4)
        right=tk.Frame(body,bg="#15191f"); right.pack(side="left",fill="both",expand=True)
        tk.Label(right,text="JARVIS COMMAND CENTER",bg="#f4f7fb",fg=BLUE,font=("Segoe UI",15,"bold")).pack(anchor="w",padx=16,pady=(14,4))
        self.log=tk.Text(right,height=20,wrap="word",font=("Segoe UI",10),bg="#0b0e12",fg="#edf2f7",relief="flat")
        self.log.pack(fill="both",expand=True,padx=14,pady=8)
        row=tk.Frame(right,bg="#f4f7fb"); row.pack(fill="x",padx=14,pady=(0,8))
        self.command=tk.StringVar()
        ent=ttk.Entry(row,textvariable=self.command,font=("Segoe UI",11)); self.add_paste_support(ent); ent.pack(side="left",fill="x",expand=True,ipady=7)
        ent.bind("<Return>",lambda e:self.run_command())
        ttk.Button(row,text="Run command",command=self.run_command).pack(side="left",padx=6)
        ttk.Button(row,text="🎙 Voice",command=self.listen_voice).pack(side="left")
        ttk.Button(row,text="⚙ AI / Plugins",command=self.open_settings).pack(side="left",padx=6)
        ttk.Button(row,text="🔌 Connect",command=self.universal_connect).pack(side="left",padx=3)
        ttk.Button(row,text="🧠 Code Lab",command=self.code_lab).pack(side="left",padx=3)
        ttk.Button(row,text="🎨 Theme",command=self.customize_interface).pack(side="left",padx=3)
        tk.Label(right,text="ماؤس: کلک، ڈبل کلک، دائیں کلک، اوپر/نیچے/بائیں/دائیں | کی بورڈ: لکھو ...، انٹر، کاپی، پیسٹ، سب منتخب",bg="#f4f7fb",fg="#aeb8c4",font=("Segoe UI",9)).pack(anchor="w",padx=16,pady=(0,8))
        tk.Label(right,text="مثال: یوٹیوب کھولو | گوگل پر موسم تلاش کرو | سسٹم رپورٹ | اسکرین شاٹ",bg="#f4f7fb",fg="#52657d",font=("Segoe UI",9)).pack(anchor="w",padx=16,pady=(0,12))
        self.status=tk.StringVar(value="Ready • Local desktop assistant")
        tk.Label(self,textvariable=self.status,bg=BLUE,fg="white",anchor="w",padx=12,pady=7).pack(fill="x")

    def add_paste_support(self, widget):
        """Reliable clipboard paste for Tk/ttk single-line input fields."""
        def paste(_event=None):
            try:
                value = widget.clipboard_get()
                try:
                    start = widget.index("sel.first")
                    end = widget.index("sel.last")
                    widget.delete(start, end)
                except Exception:
                    pass
                widget.insert("insert", value)
                return "break"
            except Exception:
                try:
                    widget.event_generate("<<Paste>>")
                except Exception:
                    pass
                return "break"

        def select_all(_event=None):
            try:
                widget.select_range(0, "end")
                widget.icursor("end")
                return "break"
            except Exception:
                return None

        widget.bind("<Control-v>", paste)
        widget.bind("<Control-V>", paste)
        widget.bind("<Shift-Insert>", paste)
        widget.bind("<Control-a>", select_all)
        widget.bind("<Control-A>", select_all)

        menu = tk.Menu(widget, tearoff=0)
        menu.add_command(label="Paste", command=paste)
        menu.add_command(label="Select all", command=select_all)
        menu.add_command(label="Copy", command=lambda: widget.event_generate("<<Copy>>"))
        menu.add_command(label="Cut", command=lambda: widget.event_generate("<<Cut>>"))
        def show_menu(event):
            try:
                widget.focus_set()
                menu.tk_popup(event.x_root, event.y_root)
            finally:
                try:
                    menu.grab_release()
                except Exception:
                    pass
        widget.bind("<Button-3>", show_menu)
        return widget

    def log_line(self,text):
        self.log.insert("end",f"[{datetime.now():%H:%M:%S}] {text}\n")
        self.log.see("end")
    def say(self,text):
        self.log_line("JARVIS: "+text)
        if pyttsx3:
            self.speech_queue.put(str(text))

    def _speech_worker(self):
        """Create and use the speech engine on one dedicated thread (SAPI-safe)."""
        try:
            if pyttsx3:
                self.engine = pyttsx3.init()
                self.engine.setProperty("rate", 175)
                self.engine.setProperty("volume", 1.0)
        except Exception as exc:
            self.engine = None
            try: self.after(0, lambda e=str(exc): self.log_line("VOICE ERROR: "+e))
            except Exception: pass
        while True:
            text = self.speech_queue.get()
            if text is None:
                self.speech_queue.task_done()
                break
            try:
                if self.engine:
                    self.engine.say(text)
                    self.engine.runAndWait()
                else:
                    try: self.after(0, lambda: self.log_line("VOICE ERROR: Speech engine is unavailable."))
                    except Exception: pass
            except Exception as exc:
                try: self.after(0, lambda e=str(exc): self.log_line("VOICE ERROR: "+e))
                except Exception: pass
            finally:
                self.speech_queue.task_done()
    def open_url(self,url):
        webbrowser.open(url); self.say("ویب سائٹ کھول رہا ہوں۔")
    def open_chrome(self):
        candidates=["chrome","google-chrome","chromium"]
        if sys.platform=="win32":
            paths=[os.path.expandvars(r"%ProgramFiles%\Google\Chrome\Application\chrome.exe"),os.path.expandvars(r"%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"),os.path.expandvars(r"%LocalAppData%\Google\Chrome\Application\chrome.exe")]
            for p in paths:
                if os.path.exists(p): subprocess.Popen([p]); self.say("کروم کھول دیا۔"); return
        for c in candidates:
            try: subprocess.Popen([c]); self.say("کروم کھول دیا۔"); return
            except Exception: pass
        self.open_url("https://www.google.com")
    def refresh_health(self):
        lines=[f"OS: {platform.system()} {platform.release()}",f"Computer: {platform.node()}"]
        if psutil:
            lines += [f"CPU: {psutil.cpu_percent(interval=0.2)}%",f"RAM: {psutil.virtual_memory().percent}% used",f"Disk: {psutil.disk_usage(Path.home().anchor).percent}% used"]
            try: lines.append(f"Battery: {psutil.sensors_battery().percent}%" if psutil.sensors_battery() else "Battery: N/A")
            except Exception: pass
        else: lines.append("Install psutil for CPU/RAM/disk metrics")
        self.health.set("\n".join(lines)); self.log_line("System status refreshed.")
    def screenshot(self):
        try:
            import pyautogui
            folder=Path.home()/"Pictures"; folder.mkdir(exist_ok=True)
            path=folder/f"Jarvis_{datetime.now():%Y%m%d_%H%M%S}.png"
            pyautogui.screenshot().save(path); self.say(f"اسکرین شاٹ محفوظ ہو گیا: {path}")
        except Exception as e: messagebox.showerror("Screenshot",str(e))
    def copy_file(self):
        src=filedialog.askopenfilename(title="Select a file")
        if not src:return
        dest=filedialog.askdirectory(title="Choose destination folder")
        if not dest:return
        try:
            target=Path(dest)/Path(src).name
            if target.exists() and not messagebox.askyesno("Overwrite?","یہ فائل پہلے سے موجود ہے۔ کیا بدل دوں؟"):return
            shutil.copy2(src,target); self.say("فائل کامیابی سے کاپی ہو گئی۔")
        except Exception as e: messagebox.showerror("Copy failed",str(e))
    def copy_to_usb(self):
        src=filedialog.askopenfilename(title="Select file to copy to USB")
        if not src:return
        drives=[]
        if sys.platform=="win32":
            import string
            for d in string.ascii_uppercase:
                p=f"{d}:\\"
                if os.path.exists(p): drives.append(p)
        dest=filedialog.askdirectory(title="Select USB drive/folder")
        if not dest:return
        try:
            shutil.copy2(src,Path(dest)/Path(src).name); self.say("فائل منتخب USB فولڈر میں کاپی ہو گئی۔")
        except Exception as e: messagebox.showerror("USB copy failed",str(e))
    def download_direct(self,url):
        if not url.startswith(("https://","http://")): return
        folder=filedialog.askdirectory(title="Choose download folder")
        if not folder:return
        name=Path(urllib.parse.urlparse(url).path).name or "download.bin"
        dest=Path(folder)/name
        def worker():
            try:
                urllib.request.urlretrieve(url,dest)
                self.after(0,lambda:self.say(f"ڈاؤنلوڈ مکمل: {dest}"))
            except Exception as e:self.after(0,lambda:messagebox.showerror("Download failed",str(e)))
        threading.Thread(target=worker,daemon=True).start()
        self.say("براہ راست فائل ڈاؤنلوڈ شروع ہے۔")
    def listen_voice(self):
        if not sr:
            messagebox.showinfo("Voice","Voice recognition package missing. Reinstall using requirements.")
            return
        def worker():
            try:
                recog=sr.Recognizer()
                with sr.Microphone() as source:
                    self.after(0,lambda:self.status.set("Listening..."))
                    audio=recog.listen(source,timeout=5,phrase_time_limit=8)
                text=recog.recognize_google(audio,language="ur-PK")
                self.after(0,lambda:(self.command.set(text),self.run_command()))
            except Exception as e:self.after(0,lambda:messagebox.showwarning("Voice input",str(e)))
            finally:self.after(0,lambda:self.status.set("Ready"))
        threading.Thread(target=worker,daemon=True).start()
    def desktop_control(self, q):
        if not self.gui:
            self.say("ماؤس اور کی بورڈ کنٹرول کے لیے PyAutoGUI دستیاب نہیں۔")
            return True
        g = self.gui
        if any(x in q for x in ["ماؤس","mouse","کرسر","cursor","کلک","click","اسکرول","scroll"]):
            px, py = g.position()
            step = 80
            if any(w in q for w in ["ڈبل","double"]): g.doubleClick()
            elif any(w in q for w in ["دائیں کلک","right click"]): g.rightClick()
            elif any(w in q for w in ["اسکرول اوپر","scroll up"]): g.scroll(5)
            elif any(w in q for w in ["اسکرول نیچے","scroll down"]): g.scroll(-5)
            elif any(w in q for w in ["اوپر","up"]): g.moveTo(px, max(0, py-step))
            elif any(w in q for w in ["نیچے","down"]): g.moveTo(px, py+step)
            elif any(w in q for w in ["بائیں","left"]): g.moveTo(max(0, px-step), py)
            elif any(w in q for w in ["دائیں","right"]): g.moveTo(px+step, py)
            elif any(w in q for w in ["کلک","click"]): g.click()
            else:
                self.say("ماؤس کا حکم واضح نہیں۔ کہیں: ماؤس اوپر، نیچے، بائیں، دائیں، کلک یا ڈبل کلک۔")
                return True
            self.say("ماؤس کا حکم مکمل ہو گیا۔")
            return True
        if any(w in q for w in ["کی بورڈ","keyboard","انٹر","enter","ایسکیپ","escape","کاپی","copy","پیسٹ","paste","سب منتخب","select all","لکھو ","type "]):
            if "لکھو " in q or "type " in q:
                marker = "لکھو " if "لکھو " in q else "type "
                value = q.split(marker,1)[1].strip()
                if value:
                    self.clipboard_clear()
                    self.clipboard_append(value)
                    g.hotkey("ctrl","v")
                    self.say("آپ کا متن لکھ دیا ہے۔")
                return True
            keys = {
                "انٹر":"enter", "enter":"enter", "ایسکیپ":"esc", "escape":"esc",
                "کاپی":"ctrl+c", "copy":"ctrl+c", "پیسٹ":"ctrl+v", "paste":"ctrl+v",
                "سب منتخب":"ctrl+a", "select all":"ctrl+a",
                "محفوظ":"ctrl+s", "save":"ctrl+s", "واپس":"alt+left", "back":"alt+left"
            }
            for phrase, key in keys.items():
                if phrase in q:
                    if "+" in key: g.hotkey(*key.split("+"))
                    else: g.press(key)
                    self.say("کی بورڈ کا حکم مکمل ہو گیا۔")
                    return True
            self.say("کی بورڈ حکم واضح نہیں۔ مثال: انٹر دباؤ، کاپی، پیسٹ، سب منتخب یا لکھو السلام علیکم۔")
            return True
        return False


    def open_extra_service(self, name):
        urls = {"WhatsApp":"https://web.whatsapp.com","Telegram":"https://web.telegram.org"}
        self.open_url(urls[name])

    def open_plugin_store(self):
        win=tk.Toplevel(self); win.title("59 KING Plugin Store"); win.geometry("480x420")
        tk.Label(win,text="59 KING • QUICK CONNECT",font=("Segoe UI",16,"bold"),fg=BLUE).pack(pady=12)
        tk.Label(win,text="یہ صرف ویب شارٹ کٹس ہیں، حقیقی API پلگ اِن کنکشن نہیں۔").pack(pady=4)
        for name,url in [("WhatsApp Web","https://web.whatsapp.com"),("Telegram Web","https://web.telegram.org"),("VLC Player","https://www.videolan.org/vlc/"),("Discord","https://discord.com/app"),("Shotstack","https://shotstack.io/")]:
            ttk.Button(win,text="Open "+name,command=lambda u=url:self.open_url(u)).pack(fill="x",padx=25,pady=5)

    def open_installed_app(self):
        roots=[Path(os.getenv("ProgramData","C:/ProgramData"))/"Microsoft/Windows/Start Menu/Programs",Path(os.getenv("APPDATA",""))/"Microsoft/Windows/Start Menu/Programs"]
        shortcuts=[]
        for root in roots:
            if root.exists(): shortcuts.extend(root.rglob("*.lnk"))
        name=simpledialog.askstring("Open installed app","ایپ کا نام لکھیں:")
        if not name:return
        found=[p for p in shortcuts if name.lower() in p.stem.lower()]
        if found:
            try: os.startfile(str(found[0])); self.say(found[0].stem+" کھول دی۔")
            except Exception as e:self.say(str(e))
        else:self.say("اس نام کی ایپ اسٹارٹ مینیو میں نہیں ملی۔")

    def delete_selected_file(self):
        path=filedialog.askopenfilename(title="فائل منتخب کریں")
        if path and messagebox.askyesno("تصدیق","کیا یہ فائل مستقل حذف کرنی ہے؟\n"+path):
            try: Path(path).unlink(); self.say("فائل حذف کر دی گئی۔")
            except Exception as e:messagebox.showerror("Delete",str(e))

    def show_task_manager(self):
        if not psutil:self.say("اس فیچر کے لیے psutil درکار ہے۔"); return
        win=tk.Toplevel(self); win.title("59 KING Task Manager"); win.geometry("600x460")
        tree=ttk.Treeview(win,columns=("pid","ram"),show="tree headings")
        tree.heading("#0",text="Process"); tree.heading("pid",text="PID"); tree.heading("ram",text="RAM MB")
        tree.pack(fill="both",expand=True,padx=10,pady=10)
        for p in psutil.process_iter(["pid","name","memory_info"]):
            try: tree.insert("","end",text=p.info["name"] or "?",values=(p.info["pid"],round(p.info["memory_info"].rss/1048576)))
            except Exception: pass
        def stop():
            sel=tree.selection()
            if not sel:return
            pid=int(tree.item(sel[0],"values")[0]); pname=tree.item(sel[0],"text")
            if messagebox.askyesno("تصدیق","کیا "+pname+" کو بند کرنا ہے؟"):
                try: psutil.Process(pid).terminate(); self.say("پروگرام بند کرنے کی درخواست بھیج دی۔")
                except Exception as e:messagebox.showerror("Task Manager",str(e))
        ttk.Button(win,text="End selected task",command=stop).pack(pady=8)

    def install_software(self):
        if sys.platform!="win32":self.say("یہ سہولت صرف ونڈوز پر ہے۔"); return
        package=simpledialog.askstring("Winget install","Winget package ID لکھیں، مثال VideoLAN.VLC:")
        if package and messagebox.askyesno("تصدیق","کیا یہ پروگرام winget سے انسٹال کرنا ہے؟\n"+package):
            try: subprocess.Popen(["winget","install","--id",package,"--exact","--accept-package-agreements","--accept-source-agreements"])
            except Exception as e:messagebox.showerror("Install",str(e))

    def read_screen_text(self):
        try:
            import pytesseract
            shot=self.gui.screenshot() if self.gui else None
            if shot is None:raise RuntimeError("PyAutoGUI دستیاب نہیں")
            result=pytesseract.image_to_string(shot)
            self.log_line("SCREEN OCR: "+result[:2500])
            self.say("اسکرین کا پڑھا ہوا متن لاگ میں شامل کر دیا ہے۔")
        except ImportError:self.say("اسکرین پڑھنے کے لیے Tesseract OCR اور pytesseract الگ انسٹال کرنا ہوں گے۔")
        except Exception as e:self.say("اسکرین پڑھنے میں مسئلہ: "+str(e))

    def system_settings(self, page):
        try: os.startfile("ms-settings:"+page)
        except Exception as e:self.say(str(e))

    def browser_shortcut(self, *keys):
        if self.gui:
            try:self.gui.hotkey(*keys); self.say("براؤزر شارٹ کٹ بھیج دیا۔")
            except Exception as e:self.say(str(e))

    def vlc_key(self, key):
        if self.gui:
            try:self.gui.press(key); self.say("VLC میڈیا کمانڈ بھیج دی۔")
            except Exception as e:self.say(str(e))


    def universal_connect(self):
        win=tk.Toplevel(self); win.title("59 KING Universal Connect"); win.geometry("520x480")
        tk.Label(win,text="ADD APP OR WEBSITE",font=("Segoe UI",15,"bold"),fg=BLUE).pack(pady=12)
        name=tk.StringVar(); target=tk.StringVar()
        tk.Label(win,text="Connection name").pack(anchor="w",padx=18)
        name_entry=ttk.Entry(win,textvariable=name); self.add_paste_support(name_entry); name_entry.pack(fill="x",padx=18,pady=4)
        tk.Label(win,text="Website URL or EXE path").pack(anchor="w",padx=18)
        target_entry=ttk.Entry(win,textvariable=target); self.add_paste_support(target_entry); target_entry.pack(fill="x",padx=18,pady=4)
        def browse():
            p=filedialog.askopenfilename(filetypes=[("Windows apps","*.exe")])
            if p: target.set(p)
        ttk.Button(win,text="Browse EXE",command=browse).pack(pady=4)
        def save():
            n=name.get().strip(); t=target.get().strip()
            if not n or not t: return
            valid=t.startswith("https://") or t.startswith("http://") or (Path(t).is_file() and t.lower().endswith(".exe"))
            if not valid:
                messagebox.showerror("Invalid","Use a website URL or an existing EXE file."); return
            items=self.settings.get("custom_plugins",[])
            items=[x for x in items if x.get("name","").lower()!=n.lower()]
            items.append({"name":n,"target":t})
            self.settings["custom_plugins"]=items
            self.config_path.write_text(json.dumps(self.settings,ensure_ascii=False,indent=2),encoding="utf-8")
            messagebox.showinfo("Saved","Connection saved."); win.destroy()
        ttk.Button(win,text="Save connection",command=save).pack(pady=6)
        tk.Label(win,text="Saved connections",font=("Segoe UI",11,"bold")).pack(pady=8)
        for item in self.settings.get("custom_plugins",[]):
            def launch(x=item):
                try:
                    if x["target"].startswith(("http://","https://")): self.open_url(x["target"])
                    else: subprocess.Popen([x["target"]])
                except Exception as e: messagebox.showerror("Launch",str(e))
            ttk.Button(win,text="Open • "+item.get("name","App"),command=launch).pack(fill="x",padx=18,pady=3)

    def customize_interface(self):
        win=tk.Toplevel(self); win.title("59 KING Theme Studio"); win.geometry("420x280"); win.configure(bg="#15191f")
        theme=tk.StringVar(value=self.settings.get("theme","Iron Man Armor"))
        tk.Label(win,text="CHOOSE JARVIS ARMOR THEME",font=("Segoe UI",14,"bold"),fg="#f2bd55",bg="#15191f").pack(pady=18)
        ttk.Combobox(win,textvariable=theme,values=["Iron Man Armor","Royal Blue","Dark","Light"],state="readonly").pack(fill="x",padx=24,pady=8)
        def save():
            self.settings["theme"]=theme.get()
            self.config_path.write_text(json.dumps(self.settings,ensure_ascii=False,indent=2),encoding="utf-8")
            messagebox.showinfo("Saved","Theme preference محفوظ ہو گئی ہے۔ نئی رنگت اگلی بار ایپ کھولنے پر مکمل لاگو ہوگی۔")
            win.destroy()
        ttk.Button(win,text="Save theme",command=save).pack(pady=12)

    def code_lab(self):
        win=tk.Toplevel(self); win.title("59 KING AI Code Lab"); win.geometry("650x500")
        tk.Label(win,text="AI CODE IMPROVEMENT LAB",font=("Segoe UI",15,"bold"),fg=BLUE).pack(pady=12)
        tk.Label(win,text="Describe the feature or code improvement you want:").pack(anchor="w",padx=16)
        prompt=tk.Text(win,height=5,wrap="word"); prompt.pack(fill="x",padx=16,pady=6)
        output=tk.Text(win,wrap="word"); output.pack(fill="both",expand=True,padx=16,pady=6)
        def generate():
            request=prompt.get("1.0","end").strip()
            if not request:return
            if not self.settings.get("api_key"):
                messagebox.showwarning("API key","Configure your AI API key first."); return
            output.delete("1.0","end"); output.insert("end","Generating proposal...")
            def worker():
                try:
                    provider=self.settings.get("provider","OpenAI / ChatGPT")
                    model=self.settings.get("model","gpt-4o-mini"); key=self.settings.get("api_key","")
                    system=("You are a senior Python desktop application engineer. For the user's request, provide an implementation plan, exact code snippets, dependencies and tests. Never claim code was changed. Never auto-apply code. Require human review. Do not provide malware, credential theft, stealth, security bypass or destructive automation.")
                    if provider=="Google Gemini":
                        payload={"system_instruction":{"parts":[{"text":system}]},"contents":[{"role":"user","parts":[{"text":request}]}]}
                        url="https://generativelanguage.googleapis.com/v1beta/models/"+urllib.parse.quote(model,safe="")+":generateContent?key="+urllib.parse.quote(key)
                        req=urllib.request.Request(url,data=json.dumps(payload).encode(),headers={"Content-Type":"application/json"})
                        with urllib.request.urlopen(req,timeout=60) as resp: data=json.loads(resp.read().decode())
                        answer=data["candidates"][0]["content"]["parts"][0]["text"]
                    else:
                        base=self.settings.get("base_url","https://api.openai.com/v1")
                        payload={"model":model,"messages":[{"role":"system","content":system},{"role":"user","content":request}],"temperature":0.2}
                        req=urllib.request.Request(base+"/chat/completions",data=json.dumps(payload).encode(),headers={"Content-Type":"application/json","Authorization":"Bearer "+key})
                        with urllib.request.urlopen(req,timeout=60) as resp: data=json.loads(resp.read().decode())
                        answer=data["choices"][0]["message"]["content"]
                    folder=Path.home()/"Documents"/"Jarvis-Code-Proposals"; folder.mkdir(parents=True,exist_ok=True)
                    path=folder/("Proposal_"+datetime.now().strftime("%Y%m%d_%H%M%S")+".txt")
                    path.write_text(answer,encoding="utf-8")
                    self.after(0,lambda:(output.delete("1.0","end"),output.insert("end",answer+"\n\nSaved: "+str(path))))
                except Exception as e:
                    self.after(0,lambda:(output.delete("1.0","end"),output.insert("end","AI error: "+str(e))))
            threading.Thread(target=worker,daemon=True).start()
        ttk.Button(win,text="Generate code proposal",command=generate).pack(pady=8)

    def run_command(self):
        q=self.command.get().strip().lower()
        if not q:return
        self.log_line("YOU: "+q); self.command.set("")
        if self.desktop_control(q): return
        if any(x in q for x in ["connect app","پلگ ان شامل","ایپ کنیکٹ","ویب سائٹ شامل"]): self.universal_connect()
        elif any(x in q for x in ["improve your code","اپنا کوڈ بہتر","اپنا فیچر ایڈٹ","نیا فیچر تجویز"]): self.code_lab()
        elif any(x in q for x in ["change theme","تھیم تبدیل","انٹرفیس تبدیل"]): self.customize_interface()
        elif any(x in q for x in ["plugin store","پلگ ان اسٹور","پلگ اِن اسٹور"]): self.open_plugin_store()
        elif any(x in q for x in ["installed app","ایپ کھولو","انسٹال شدہ ایپ"]): self.open_installed_app()
        elif any(x in q for x in ["whatsapp","واٹس ایپ"]): self.open_extra_service("WhatsApp")
        elif any(x in q for x in ["telegram","ٹیلیگرام"]): self.open_extra_service("Telegram")
        elif any(x in q for x in ["task manager","ٹاسک مینیجر"]): self.show_task_manager()
        elif any(x in q for x in ["delete file","فائل ڈیلیٹ","فائل حذف"]): self.delete_selected_file()
        elif any(x in q for x in ["install software","سافٹ ویئر انسٹال"]): self.install_software()
        elif any(x in q for x in ["read screen","اسکرین پڑھو","اسکرین سمجھو"]): self.read_screen_text()
        elif any(x in q for x in ["wifi settings","وائی فائی سیٹنگ"]): self.system_settings("network-wifi")
        elif any(x in q for x in ["bluetooth settings","بلوٹوتھ سیٹنگ"]): self.system_settings("bluetooth")
        elif any(x in q for x in ["vlc play","وی ایل سی پلے"]): self.vlc_key("space")
        elif any(x in q for x in ["vlc next","اگلا گانا"]): self.vlc_key("n")
        elif any(x in q for x in ["vlc previous","پچھلا گانا"]): self.vlc_key("p")
        elif any(x in q for x in ["browser new tab","نیا ٹیب"]): self.browser_shortcut("ctrl","t")
        elif any(x in q for x in ["browser close tab","ٹیب بند"]): self.browser_shortcut("ctrl","w")
        elif any(x in q for x in ["browser next tab","اگلا ٹیب"]): self.browser_shortcut("ctrl","tab")
        elif any(x in q for x in ["youtube","یوٹیوب"]):
            if any(x in q for x in ["search","تلاش","ڈھونڈ"]):
                term=q
                for x in ["youtube","یوٹیوب","پر","تلاش کرو","تلاش","ڈھونڈو","ڈھونڈ"]:term=term.replace(x,"")
                self.open_url("https://www.youtube.com/results?search_query="+urllib.parse.quote_plus(term.strip()))
            else:self.open_url("https://www.youtube.com")
        elif any(x in q for x in ["google","گوگل"]):
            term=q.replace("google","").replace("گوگل","").replace("پر تلاش کرو","").strip()
            self.open_url("https://www.google.com/search?q="+urllib.parse.quote_plus(term))
        elif any(x in q for x in ["chrome","کروم"]):self.open_chrome()
        elif any(x in q for x in ["system report","سسٹم رپورٹ","کمپیوٹر کی حالت"]):self.refresh_health();self.say("سسٹم رپورٹ اپ ڈیٹ کر دی ہے۔")
        elif any(x in q for x in ["screenshot","اسکرین شاٹ"]):self.screenshot()
        elif any(x in q for x in ["copy file","فائل کاپی"]):self.copy_file()
        elif any(x in q for x in ["usb","یو ایس بی","فلیش"]):self.copy_to_usb()
        elif any(x in q for x in ["download","ڈاؤنلوڈ"]):
            url=simpledialog.askstring("Direct download","Paste a direct file URL (not a protected streaming page):")
            if url:self.download_direct(url)
        elif any(x in q for x in ["shutdown","بند کر دو","کمپیوٹر بند"]):
            if messagebox.askyesno("Confirm shutdown","کیا واقعی کمپیوٹر بند کرنا ہے؟"):
                subprocess.Popen("shutdown /s /t 5",shell=True)
        elif any(x in q for x in ["restart","ری اسٹارٹ"]):
            if messagebox.askyesno("Confirm restart","کیا واقعی کمپیوٹر ری اسٹارٹ کرنا ہے؟"):
                subprocess.Popen("shutdown /r /t 5",shell=True)
        elif any(x in q for x in ["help","مدد","کیا کر سکتے"]):
            self.say("میں یوٹیوب اور ویب سرچ کھول سکتا ہوں، سسٹم رپورٹ دکھا سکتا ہوں، اسکرین شاٹ لے سکتا ہوں اور فائلیں کاپی کر سکتا ہوں۔")
        elif any(x in q for x in ["السلام علیکم","ہیلو","hello","hi"]):
            self.say("وعلیکم السلام! میں حاضر ہوں۔ آپ مجھ سے عام اردو میں بات کر سکتے ہیں اور ڈیسک ٹاپ کے کاموں کے لیے حکم دے سکتے ہیں۔")
        elif any(x in q for x in ["آپ کون","تم کون","who are you"]):
            self.say("میں شیہریار جاروِس ہوں، آپ کا ڈیسک ٹاپ اسسٹنٹ۔")
        elif any(x in q for x in ["وقت کیا","ٹائم","time"]):
            self.say("اس وقت " + datetime.now().strftime("%I:%M %p") + " ہو رہے ہیں۔")
        else:
            self.ask_ai(q)

    def open_settings(self):
        win=tk.Toplevel(self)
        win.title("JARVIS • AI Connections")
        win.geometry("560x590")
        win.configure(bg="#15191f")
        win.transient(self)
        win.grab_set()

        tk.Label(win,text="♛  JARVIS AI CONNECTIONS",bg="#15191f",fg="#f2bd55",
                 font=("Segoe UI",16,"bold")).pack(anchor="w",padx=20,pady=(18,12))
        provider=tk.StringVar(value=self.settings.get("provider","OpenAI / ChatGPT"))
        model=tk.StringVar(value=self.settings.get("model","gpt-4o-mini"))
        key=tk.StringVar(value=self.settings.get("api_key",""))
        base=tk.StringVar(value=self.settings.get("base_url","https://api.openai.com/v1"))
        enabled=tk.BooleanVar(value=self.settings.get("enabled",True))
        reveal=tk.BooleanVar(value=False)

        def field(label,var,show=None):
            tk.Label(win,text=label,bg="#15191f",fg="#e6edf3",
                     font=("Segoe UI",10,"bold")).pack(anchor="w",padx=22,pady=(9,3))
            e=ttk.Entry(win,textvariable=var,show=show,font=("Segoe UI",10))
            self.add_paste_support(e)
            e.pack(fill="x",padx=22,ipady=5)
            return e

        tk.Label(win,text="AI سروس منتخب کریں",bg="#15191f",fg="#e6edf3").pack(anchor="w",padx=22,pady=(4,3))
        ttk.Combobox(win,textvariable=provider,
            values=["OpenAI / ChatGPT","Google Gemini","Custom OpenAI-compatible"],
            state="readonly").pack(fill="x",padx=22)

        field("Model name",model)
        key_entry=field("API Key (Paste / Ctrl+V supported)",key,"*")
        def toggle_key():
            key_entry.configure(show="" if reveal.get() else "*")
        ttk.Checkbutton(win,text="Show API key",variable=reveal,command=toggle_key).pack(anchor="w",padx=22,pady=(5,0))
        field("API Base URL (Custom provider کے لیے)",base)

        ttk.Checkbutton(win,text="AI گفتگو فعال رکھیں",variable=enabled).pack(anchor="w",padx=22,pady=12)
        tk.Label(win,text="API Key آپ کے اپنے کمپیوٹر پر محفوظ ہوگی۔ اسے کسی کے ساتھ شیئر نہ کریں۔ API استعمال پر provider کے چارجز لاگو ہو سکتے ہیں۔",
                 bg="#15191f",fg="#aeb8c4",wraplength=510,justify="left").pack(padx=22,pady=5)

        buttons=tk.Frame(win,bg="#15191f"); buttons.pack(fill="x",padx=22,pady=12)
        def test():
            if not key.get().strip():
                messagebox.showwarning("API key","پہلے API Key پیسٹ یا درج کریں۔",parent=win)
                key_entry.focus_set()
                return
            self.test_ai_connection(provider.get(),model.get().strip(),key.get().strip(),base.get().strip(),win)
        ttk.Button(buttons,text="Test connection",command=test).pack(side="left")
        ttk.Button(buttons,text="Test Jarvis voice",command=lambda:self.say("السلام علیکم! جاروِس کی آواز کا ٹیسٹ ہے۔")).pack(side="left",padx=6)
        def save():
            updated=dict(self.settings)
            updated.update({
                "provider":provider.get(),
                "model":model.get().strip(),
                "api_key":key.get().strip(),
                "base_url":base.get().strip().rstrip("/"),
                "enabled":enabled.get()
            })
            if not updated["model"]:
                messagebox.showwarning("Model","Model name خالی نہیں ہو سکتا۔",parent=win)
                return
            if provider.get()=="Custom OpenAI-compatible":
                url=updated["base_url"]
                if not url.startswith(("https://","http://")):
                    messagebox.showerror("Base URL","درست http:// یا https:// Base URL درج کریں۔",parent=win)
                    return
            try:
                self.config_path.write_text(json.dumps(updated,ensure_ascii=False,indent=2),encoding="utf-8")
            except Exception as e:
                messagebox.showerror("Settings",str(e),parent=win)
                return
            self.settings=updated
            self.chat_history=[]
            self.say("AI کنکشن کی سیٹنگ محفوظ ہو گئی۔")
            win.destroy()
        ttk.Button(buttons,text="Save settings",command=save).pack(side="right")
        ttk.Button(buttons,text="Cancel",command=win.destroy).pack(side="right",padx=8)

    def test_ai_connection(self,provider,model,key,base,parent):
        self.status.set("AI connection test...")
        def worker():
            try:
                if provider=="Google Gemini":
                    payload={"contents":[{"role":"user","parts":[{"text":"Reply with OK"}]}],
                             "generationConfig":{"maxOutputTokens":8}}
                    url=("https://generativelanguage.googleapis.com/v1beta/models/"
                         +urllib.parse.quote(model,safe="")+":generateContent?key="+urllib.parse.quote(key))
                    req=urllib.request.Request(url,data=json.dumps(payload).encode(),
                        headers={"Content-Type":"application/json"},method="POST")
                    with urllib.request.urlopen(req,timeout=25) as response:
                        data=json.loads(response.read().decode("utf-8"))
                    if not data.get("candidates"):
                        raise RuntimeError("Provider نے کوئی جواب نہیں دیا۔")
                else:
                    root=(base or "https://api.openai.com/v1").rstrip("/")
                    if not root.startswith(("https://","http://")):
                        raise ValueError("Base URL کو http:// یا https:// سے شروع ہونا چاہیے۔")
                    payload={"model":model,"messages":[{"role":"user","content":"Reply with OK"}],"max_tokens":8}
                    req=urllib.request.Request(root+"/chat/completions",data=json.dumps(payload).encode(),
                        headers={"Content-Type":"application/json","Authorization":"Bearer "+key},method="POST")
                    with urllib.request.urlopen(req,timeout=25) as response:
                        data=json.loads(response.read().decode("utf-8"))
                    if not data.get("choices"):
                        raise RuntimeError("Provider نے کوئی جواب نہیں دیا۔")
                self.after(0,lambda:messagebox.showinfo("Connection test","کنکشن کامیاب ہے۔ API جواب موصول ہو گیا۔",parent=parent))
            except Exception as exc:
                safe=str(exc)
                self.after(0,lambda:messagebox.showerror("Connection test failed",
                    "کنکشن کامیاب نہیں ہوا۔ API Key، Model، Base URL اور انٹرنیٹ چیک کریں۔\\n\\n"+safe,parent=parent))
            finally:
                self.after(0,lambda:self.status.set("Ready"))
        threading.Thread(target=worker,daemon=True).start()

    def ask_ai(self, user_text):
        if not self.settings.get("enabled") or not self.settings.get("api_key"):
            self.say("قدرتی AI گفتگو کے لیے AI / Plugins کھولیں، ChatGPT یا Gemini منتخب کریں اور اپنی API Key درج کریں۔")
            return
        self.status.set("AI سوچ رہا ہے...")
        self.log_line("JARVIS: آپ کی بات سمجھ رہا ہوں...")
        def worker():
            try:
                provider=self.settings.get("provider","OpenAI / ChatGPT")
                model=self.settings.get("model","gpt-4o-mini")
                key=self.settings.get("api_key","")
                system=("You are SHEHARYAR JARVIS, a helpful desktop assistant. Understand Urdu, Roman Urdu, Punjabi and English. "
                "Return ONLY JSON with keys reply and action. For ordinary conversation action=null. "
                "Allowed actions: mouse_move with direction right/left/up/down; mouse_click with button left/right/double; "
                "mouse_scroll with direction up/down; key_press with key enter/esc/tab/space; hotkey with keys array limited to ctrl+c,ctrl+v,ctrl+a,ctrl+s,alt+left; "
                "type_text with text. Never invent an action outside this allowlist. If the user asks to delete files, send messages, make purchases, shut down, or perform risky changes, do not execute; ask for confirmation in reply.")
                history=self.chat_history[-10:]
                if provider=="Google Gemini":
                    contents=[]
                    for item in history:
                        contents.append({"role":"user" if item["role"]=="user" else "model","parts":[{"text":item["content"]}]})
                    contents.append({"role":"user","parts":[{"text":user_text}]})
                    payload={"system_instruction":{"parts":[{"text":system}]},"contents":contents,"generationConfig":{"temperature":0.3}}
                    url="https://generativelanguage.googleapis.com/v1beta/models/"+urllib.parse.quote(model,safe="") + ":generateContent?key="+urllib.parse.quote(key)
                    req=urllib.request.Request(url,data=json.dumps(payload).encode(),headers={"Content-Type":"application/json"},method="POST")
                    with urllib.request.urlopen(req,timeout=45) as resp:data=json.loads(resp.read().decode())
                    answer=data["candidates"][0]["content"]["parts"][0]["text"]
                else:
                    base=(self.settings.get("base_url","https://api.openai.com/v1") or "https://api.openai.com/v1").strip().rstrip("/")
                    if not base.startswith(("https://","http://")):
                        raise ValueError("API Base URL must start with https:// or http://")
                    payload={"model":model,"messages":[{"role":"system","content":system}]+history+[{"role":"user","content":user_text}],"temperature":0.3}
                    req=urllib.request.Request(base+"/chat/completions",data=json.dumps(payload).encode(),headers={"Content-Type":"application/json","Authorization":"Bearer "+key},method="POST")
                    with urllib.request.urlopen(req,timeout=45) as resp:data=json.loads(resp.read().decode())
                    answer=data["choices"][0]["message"]["content"]
                start=answer.find("{"); end=answer.rfind("}")
                result=json.loads(answer[start:end+1]) if start>=0 and end>start else {"reply":answer,"action":None}
                self.chat_history.extend([{"role":"user","content":user_text},{"role":"assistant","content":answer}])
                self.after(0,lambda:self.handle_ai_result(result))
            except urllib.error.HTTPError as e:
                try: detail=e.read().decode("utf-8",errors="replace")
                except Exception: detail=str(e)
                detail=detail[:900]
                self.after(0,lambda d=detail,c=e.code:self.say(f"AI API error {c}: "+d))
            except Exception as e:
                msg=str(e)
                self.after(0,lambda m=msg:self.say("AI رابطہ ناکام ہوا: "+m))
            finally:self.after(0,lambda:self.status.set("Ready"))
        threading.Thread(target=worker,daemon=True).start()

    def handle_ai_result(self, result):
        action=result.get("action")
        reply=str(result.get("reply","جی، میں حاضر ہوں۔"))
        if action and self.gui:
            g=self.gui; kind=action.get("type")
            try:
                if kind=="mouse_move":
                    x,y=g.position(); d=action.get("direction")
                    if d=="right":g.moveTo(x+100,y)
                    elif d=="left":g.moveTo(max(0,x-100),y)
                    elif d=="up":g.moveTo(x,max(0,y-100))
                    elif d=="down":g.moveTo(x,y+100)
                elif kind=="mouse_click":
                    b=action.get("button")
                    if b=="right":g.rightClick()
                    elif b=="double":g.doubleClick()
                    else:g.click()
                elif kind=="mouse_scroll":g.scroll(5 if action.get("direction")=="up" else -5)
                elif kind=="key_press":g.press(action.get("key","enter"))
                elif kind=="hotkey":
                    keys=action.get("keys",[])
                    allowed={"ctrl+c":["ctrl","c"],"ctrl+v":["ctrl","v"],"ctrl+a":["ctrl","a"],"ctrl+s":["ctrl","s"],"alt+left":["alt","left"]}
                    chord="+".join(keys) if isinstance(keys,list) else str(keys)
                    if chord in allowed:g.hotkey(*allowed[chord])
                elif kind=="type_text":
                    self.clipboard_clear(); self.clipboard_append(str(action.get("text",""))); g.hotkey("ctrl","v")
                else: action=None
                if action: reply += " (کمپیوٹر پر عمل کر دیا ہے۔)"
            except Exception as e:reply += " (عمل میں مسئلہ: "+str(e)+")"
        elif action:
            reply += " (ماؤس/کی بورڈ کنٹرول دستیاب نہیں۔)"
        self.say(reply)

if __name__=="__main__":
    JarvisApp().mainloop()
