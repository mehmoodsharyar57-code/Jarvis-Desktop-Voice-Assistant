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
import re
import queue
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
from pathlib import Path

try:
    from plugin_hub import PluginHubWindow
except Exception:
    PluginHubWindow = None
from datetime import datetime

try:
    from advanced_features import AdvancedFeatureServices
except Exception:
    AdvancedFeatureServices = None

# Additive advanced tools; existing Jarvis features remain intact.
try:
    from advanced_control_center import AdvancedControlCenter
except Exception:
    AdvancedControlCenter = None

try:
    from jarvis_new_features import JarvisNewFeatures
except Exception:
    JarvisNewFeatures = None

try:
    from background_browser import BackgroundBrowser
except Exception:
    BackgroundBrowser = None

try:
    from self_development import SelfDevelopment
except Exception:
    SelfDevelopment = None

try:
    from missing_features import MissingFeatureServices
except Exception:
    MissingFeatureServices = None

try:
    from autonomy_suite import AutonomySuite
except Exception:
    AutonomySuite = None

try:
    from media_assistant import MediaAssistant
except Exception:
    MediaAssistant = None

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
        self.settings = {"provider":"OpenAI / ChatGPT","api_key":"","model":"gpt-6.3-astra","base_url":"https://api.openai.com/v1","enabled":True}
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
        self.advanced_features = AdvancedFeatureServices() if AdvancedFeatureServices else None
        self.new_features = JarvisNewFeatures(self.advanced_features.errors if self.advanced_features else None) if JarvisNewFeatures else None
        self.missing_features = MissingFeatureServices(settings=self.settings) if MissingFeatureServices else None
        self.autonomy = AutonomySuite(app=self) if AutonomySuite else None
        if self.autonomy:
            self.autonomy.start_backup_scheduler(notify=lambda msg:self.after(0,lambda:self.say(msg)))
        if self.missing_features:
            self.missing_features.start_scheduler(notify=lambda msg:self.after(0,lambda:self.say("یاد دہانی: "+msg)))
        self.background_browser = BackgroundBrowser() if BackgroundBrowser else None
        self.self_development = SelfDevelopment() if SelfDevelopment else None
        self.media_assistant = MediaAssistant() if MediaAssistant else None
        self.say("السلام علیکم! جاروِس تیار ہے۔ آپ اردو یا انگریزی میں حکم دے سکتے ہیں۔")
        self.after(1500, self.refresh_health)

    def _build(self):
        # 59 KING futuristic dashboard inspired by the supplied reference.
        self.title(APP)
        self.geometry("1500x900")
        self.minsize(1120, 720)
        self.configure(bg="#050609")
        style = ttk.Style(self)
        try: style.theme_use("clam")
        except Exception: pass
        style.configure("TButton", background="#171014", foreground="#f6e6c0",
                        bordercolor="#8e171d", lightcolor="#8e171d", darkcolor="#080609",
                        padding=(10, 7), font=("Segoe UI", 9, "bold"))
        style.map("TButton", background=[("active", "#64131a")],
                  foreground=[("active", "#ffffff")])
        style.configure("TEntry", fieldbackground="#100d10", foreground="#ffffff",
                        insertcolor="#f7d98a", bordercolor="#7b2027", padding=8)
        style.configure("TCombobox", fieldbackground="#100d10", foreground="#ffffff",
                        background="#211216", arrowcolor="#f4cf79")
        style.configure("Treeview", background="#100d10", foreground="#f4e8d0",
                        fieldbackground="#100d10", rowheight=27)
        style.configure("Treeview.Heading", background="#351117", foreground="#f4cf79")
        gold="#f3d58d"; red="#d71920"; panel="#100b0e"; muted="#bba98c"
        outer=tk.Frame(self,bg="#050609"); outer.pack(fill="both",expand=True)
        header=tk.Frame(outer,bg="#090608",height=92,highlightbackground="#71151b",highlightthickness=1)
        header.pack(fill="x"); header.pack_propagate(False)
        brand=tk.Frame(header,bg="#090608"); brand.pack(side="left",padx=22)
        tk.Label(brand,text="◉",bg="#090608",fg=red,font=("Segoe UI Symbol",38,"bold")).pack(side="left",padx=(0,14))
        tk.Label(brand,text="SHEHARYAR\nJARVIS AI",bg="#090608",fg=gold,justify="left",
                 font=("Segoe UI",19,"bold")).pack(side="left")
        tk.Label(header,text="♛  59 KING  EDITION",bg="#090608",fg=gold,
                 font=("Segoe UI",17,"bold")).pack(side="left",expand=True)
        self.top_status=tk.Label(header,text="●  JARVIS ONLINE",bg="#090608",fg="#39e879",
                                 font=("Segoe UI",11,"bold"),padx=18)
        self.top_status.pack(side="right",padx=18)
        body=tk.Frame(outer,bg="#050609"); body.pack(fill="both",expand=True,padx=12,pady=10)
        body.grid_columnconfigure(0,minsize=220,weight=0)
        body.grid_columnconfigure(1,weight=1,minsize=470)
        body.grid_columnconfigure(2,minsize=310,weight=0)
        body.grid_rowconfigure(0,weight=1)
        # Left navigation
        left=tk.Frame(body,bg="#0c080a",highlightbackground="#68151b",highlightthickness=1)
        left.grid(row=0,column=0,sticky="nsew",padx=(0,10))
        tk.Label(left,text="59 KING CONTROL",bg="#0c080a",fg=gold,font=("Segoe UI",12,"bold")).pack(anchor="w",padx=16,pady=(18,12))
        nav_items=[("⌂","Home",lambda:self.refresh_health()),("♬","AI Chat",lambda:self.command_entry.focus_set()),
                   ("♩","Voice Assistant",self.listen_voice),("♧","AI Connections",self.open_settings),
                   ("⬡","Plugins",self.open_plugin_store),("▧","Media",lambda:self.open_url("https://www.youtube.com")),
                   ("⚒","Tools",self.code_lab),("▣","Advanced Control Center",self.open_advanced_control_center),("?","Help",lambda:self.say("میں حاضر ہوں۔ نیچے کمانڈ باکس میں اپنا حکم لکھیں۔"))]
        for ico,label,cmd in nav_items:
            b=tk.Button(left,text=f"{ico}   {label}",command=cmd,anchor="w",bg="#100b0e",fg="#f3e8d5",
                        activebackground="#67131a",activeforeground="white",relief="flat",
                        font=("Segoe UI",11,"bold"),padx=14,pady=11,highlightthickness=1,
                        highlightbackground="#351117")
            b.pack(fill="x",padx=10,pady=4)
        tk.Frame(left,bg="#57151b",height=1).pack(fill="x",padx=14,pady=12)
        tk.Label(left,text="♛\n59 KING",bg="#0c080a",fg=gold,font=("Segoe UI",20,"bold")).pack(pady=(8,2))
        tk.Label(left,text="AI STATUS   ● READY",bg="#0c080a",fg="#39e879",font=("Segoe UI",9,"bold")).pack(pady=4)
        self.health=tk.StringVar(value="سسٹم کی معلومات لوڈ ہو رہی ہیں...")
        tk.Label(left,textvariable=self.health,bg="#0c080a",fg=muted,justify="left",
                 wraplength=190,font=("Segoe UI",9)).pack(anchor="w",padx=14,pady=12)
        ttk.Button(left,text="Refresh system status",command=self.refresh_health).pack(fill="x",padx=12,pady=10)
        # Center reactor and command panel
        center=tk.Frame(body,bg="#08070a",highlightbackground="#68151b",highlightthickness=1)
        center.grid(row=0,column=1,sticky="nsew",padx=(0,10))
        tk.Label(center,text="S H E H A R Y A R",bg="#08070a",fg=gold,font=("Segoe UI",14,"bold")).pack(pady=(24,0))
        tk.Label(center,text="JARVIS AI",bg="#08070a",fg="#f3d58d",font=("Segoe UI",34,"bold")).pack(pady=(0,0))
        tk.Label(center,text="5 9   K I N G   E D I T I O N",bg="#08070a",fg=red,font=("Segoe UI",11,"bold")).pack(pady=(0,8))
        reactor=tk.Canvas(center,height=330,bg="#08070a",highlightthickness=0)
        reactor.pack(fill="x",padx=12)
        reactor.update_idletasks()
        # Option 1 armor silhouette: helmet, shoulders, chest plating and glowing eyes.
        armor_red="#d71920"; armor_dark="#64131a"; armor_glow="#ff3542"
        reactor.create_polygon(278,18,342,18,360,48,355,104,335,132,310,145,
                               285,132,265,104,260,48,fill="#09070a",
                               outline=armor_red,width=3)
        reactor.create_line(278,48,292,58,310,53,328,58,342,48,fill=armor_glow,width=3)
        reactor.create_line(274,76,292,84,310,80,328,84,346,76,fill=armor_red,width=2)
        reactor.create_line(285,111,300,123,310,126,320,123,335,111,fill=armor_red,width=2)
        reactor.create_polygon(260,132,228,145,200,178,190,218,215,247,245,257,
                               260,220,275,190,310,176,345,190,360,220,375,257,
                               405,247,430,218,420,178,392,145,360,132,
                               fill="#09070a",outline=armor_dark,width=4)
        reactor.create_line(260,145,285,164,310,176,335,164,360,145,fill=armor_red,width=3)
        reactor.create_line(245,190,270,210,280,260,310,278,340,260,350,210,375,190,
                           fill=armor_red,width=3)
        reactor.create_line(270,210,292,230,310,238,328,230,350,210,fill=armor_dark,width=3)
        reactor.create_line(210,218,235,232,250,255,fill=armor_red,width=2)
        reactor.create_line(410,218,385,232,370,255,fill=armor_red,width=2)
        cx=310; cy=160
        for r,col,w in [(132,"#5d141a",3),(116,"#c51c24",3),(99,"#6e1a22",2),(80,"#e32a31",4),(62,"#7ccfff",5),(44,"#b5eaff",4),(25,"#ffffff",2)]:
            reactor.create_oval(cx-r,cy-r,cx+r,cy+r,outline=col,width=w)
        reactor.create_oval(cx-18,cy-18,cx+18,cy+18,fill="#ffffff",outline="#bdeaff",width=4)
        for i in range(48):
            import math
            ang=i*math.pi/24
            x1=cx+137*math.cos(ang); y1=cy+137*math.sin(ang)
            x2=cx+149*math.cos(ang); y2=cy+149*math.sin(ang)
            reactor.create_line(x1,y1,x2,y2,fill=red,width=2)
        wave=[]
        for x in range(0,621,5):
            import math
            wave.append((x,cy+int(17*math.sin(x/13)*math.exp(-abs(x-310)/170))))
        for p1,p2 in zip(wave,wave[1:]):
            reactor.create_line(p1[0],p1[1],p2[0],p2[1],fill="#ff333b",width=2)
        # Activity log remains available for all existing assistant features.
        logbox=tk.Frame(center,bg="#0b080a"); logbox.pack(fill="both",expand=True,padx=18,pady=(0,8))
        tk.Label(logbox,text="JARVIS COMMAND CENTER  •  ACTIVITY",bg="#0b080a",fg=gold,
                 font=("Segoe UI",10,"bold")).pack(anchor="w",pady=(4,3))
        self.log=tk.Text(logbox,height=7,wrap="word",font=("Consolas",9),bg="#09090c",fg="#e9e4dc",
                         insertbackground=gold,relief="flat",highlightthickness=1,highlightbackground="#471219")
        self.log.pack(fill="both",expand=True)
        cmdrow=tk.Frame(center,bg="#12090d",highlightbackground="#a51a23",highlightthickness=1)
        cmdrow.pack(fill="x",padx=18,pady=(4,12))
        self.command=tk.StringVar()
        self.command_entry=ttk.Entry(cmdrow,textvariable=self.command,font=("Segoe UI",12))
        self.add_paste_support(self.command_entry)
        self.command_entry.pack(side="left",fill="x",expand=True,padx=8,pady=8)
        self.command_entry.bind("<Return>",lambda e:self.run_command())
        ttk.Button(cmdrow,text="➤ SEND",command=self.run_command).pack(side="right",padx=7,pady=5)
        quick=tk.Frame(center,bg="#08070a"); quick.pack(fill="x",padx=18,pady=(0,14))
        for label,cmd in [("🎙 Voice",self.listen_voice),("💬 AI Chat",lambda:self.command_entry.focus_set()),
                          ("🌐 Web Search",lambda:self.open_url("https://www.google.com")),
                          ("📸 Screenshot",self.screenshot),("🧩 Plugins",self.open_plugin_store),("⚙ Settings",self.open_settings)]:
            ttk.Button(quick,text=label,command=cmd).pack(side="left",expand=True,fill="x",padx=2)
        toolsbar=tk.Frame(center,bg="#08070a"); toolsbar.pack(fill="x",padx=18,pady=(0,10))
        for label,cmd in [("System Info",self.refresh_health),("Calculator",lambda:self.launch_system_tool("calc")),
                          ("Notepad",lambda:self.launch_system_tool("notepad")),("Task Manager",self.show_task_manager),
                          ("Copy File",self.copy_file),("Add App / Website",self.universal_connect),
                          ("Improve Jarvis",self.code_lab),("Advanced Features",self.open_advanced_features),("Voice / Repair / Update",self.open_voice_repair_update),("New 10 Features",self.open_new_features),("Check Updates",self.check_for_updates)]:
            ttk.Button(toolsbar,text=label,command=cmd).pack(side="left",expand=True,fill="x",padx=2)
        # Right side live settings cards
        right=tk.Frame(body,bg="#050609"); right.grid(row=0,column=2,sticky="nsew")
        def card(title):
            box=tk.Frame(right,bg=panel,highlightbackground="#7c1a22",highlightthickness=1)
            box.pack(fill="x",pady=(0,10))
            tk.Label(box,text=title,bg="#1a0d11",fg=gold,anchor="w",font=("Segoe UI",11,"bold"),
                     padx=12,pady=8).pack(fill="x")
            return box
        ai=card("🔗  AI CONNECTION")
        provider=tk.StringVar(value=self.settings.get("provider","OpenAI / ChatGPT"))
        tk.Label(ai,text="Provider",bg=panel,fg=gold).pack(anchor="w",padx=12,pady=(9,2))
        ttk.Combobox(ai,textvariable=provider,values=["OpenAI / ChatGPT","Google Gemini","DeepSeek AI","Claude AI","Cloud AI / Custom","Custom OpenAI-compatible"],
                     state="readonly").pack(fill="x",padx=12)
        tk.Label(ai,text="API KEY",bg=panel,fg=gold).pack(anchor="w",padx=12,pady=(8,2))
        self.api_preview=tk.StringVar(value="••••••••••••••••" if self.settings.get("api_key") else "Not configured — open Settings")
        tk.Label(ai,textvariable=self.api_preview,bg="#09080a",fg="#c9c2b7",anchor="w",
                 padx=8,pady=7).pack(fill="x",padx=12)
        ttk.Button(ai,text="Test / Configure Connection",command=self.open_settings).pack(fill="x",padx=12,pady=10)
        voice=card("🎙  VOICE ASSISTANT")
        tk.Label(voice,text="Voice Output: Windows system voice",bg=panel,fg="#e9dfcf").pack(anchor="w",padx=12,pady=(10,4))
        ttk.Button(voice,text="▶  Test Jarvis Voice",command=lambda:self.say("السلام علیکم! جاروِس کی آواز کا ٹیسٹ ہے۔")).pack(fill="x",padx=12,pady=5)
        ttk.Button(voice,text="🎤  Start Listening",command=self.listen_voice).pack(fill="x",padx=12,pady=(3,10))
        plugins=card("🧩  PLUGINS & QUICK LINKS")
        for label,url in [("▶ YouTube","https://www.youtube.com"),("♪ TikTok","https://www.tiktok.com"),
                          ("♫ Spotify","https://open.spotify.com"),("☏ WhatsApp","https://web.whatsapp.com"),
                          ("▣ Google Drive","https://drive.google.com"),("◎ Translate","https://translate.google.com"),
                          ("＋ More Plugins",None)]:
            fn=self.open_plugin_store if url is None else lambda u=url:self.open_url(u)
            ttk.Button(plugins,text=label,command=fn).pack(fill="x",padx=12,pady=3)
        ttk.Button(right,text="⚒  Code Lab",command=self.code_lab).pack(fill="x",pady=3)
        ttk.Button(right,text="🎨  Change Theme",command=self.customize_interface).pack(fill="x",pady=3)
        status=tk.Frame(outer,bg="#090608",highlightbackground="#75171d",highlightthickness=1)
        status.pack(fill="x")
        self.status=tk.StringVar(value="READY  •  SHEHARYAR JARVIS AI — 59 KING EDITION")
        tk.Label(status,textvariable=self.status,bg="#090608",fg=gold,anchor="w",
                 font=("Segoe UI",9,"bold"),padx=14,pady=8).pack(side="left",fill="x",expand=True)
        tk.Label(status,text="CPU / RAM MONITOR  •  v1.0",bg="#090608",fg=muted,
                 font=("Segoe UI",9)).pack(side="right",padx=14)

    def open_advanced_features(self):
        if self.advanced_features is None:
            messagebox.showerror("Advanced Features", "Advanced feature services could not be loaded.")
            return
        win = tk.Toplevel(self)
        win.title("59 KING — Advanced Features")
        win.geometry("720x620")
        win.configure(bg="#090608")
        tk.Label(win, text="59 KING ADVANCED FEATURE HUB", bg="#090608", fg="#f3d58d",
                 font=("Segoe UI", 17, "bold")).pack(pady=14)
        tk.Label(win, text="پرانے فنکشنز برقرار ہیں۔ نئے ٹولز الگ سروس ماڈیول میں شامل کیے گئے ہیں۔",
                 bg="#090608", fg="#e9dfcf", wraplength=650).pack(pady=4)
        body = tk.Frame(win, bg="#090608")
        body.pack(fill="both", expand=True, padx=16, pady=12)
        names = self.advanced_features.FEATURE_NAMES
        for i, name in enumerate(names):
            status = "سروس شامل" if i in (0,1,2,4,5,6,7,8,9,10,11,13,14) else "اختیاری انضمام درکار"
            tk.Label(body, text=f"{i+1:02d}. {name}  —  {status}", anchor="w",
                     bg="#140b0e", fg="#f3e8d5", padx=12, pady=7).pack(fill="x", pady=2)
        actions = tk.Frame(win, bg="#090608")
        actions.pack(fill="x", padx=16, pady=10)
        def remember():
            value = simpledialog.askstring("Smart Memory", "کیا بات یاد رکھنی ہے؟", parent=win)
            if value:
                self.advanced_features.memory.remember(value)
                messagebox.showinfo("Smart Memory", "یادداشت محفوظ ہو گئی۔", parent=win)
        def search_files():
            folder = filedialog.askdirectory(parent=win, title="Choose folder to search")
            if not folder: return
            query = simpledialog.askstring("File Search AI", "فائل کے نام کا حصہ لکھیں:", parent=win)
            if not query: return
            try:
                matches = self.advanced_features.file_search.search(folder, query)
                messagebox.showinfo("File Search", "\\n".join(matches[:30]) or "کوئی فائل نہیں ملی۔", parent=win)
            except Exception as exc:
                self.advanced_features.errors.record("file-search", exc)
                messagebox.showerror("File Search", str(exc), parent=win)
        def clipboard():
            try:
                value = self.advanced_features.clipboard.capture_once()
                messagebox.showinfo("Clipboard Manager", value[:1500] or "Clipboard خالی ہے۔", parent=win)
            except Exception as exc:
                messagebox.showwarning("Clipboard Manager", str(exc), parent=win)
        def toggle_offline():
            enabled = self.advanced_features.set_offline_mode(not self.advanced_features.offline_mode)
            messagebox.showinfo("Offline Mode", "Offline Mode: " + ("ON" if enabled else "OFF"), parent=win)
        for label, fn in [("یادداشت محفوظ کریں", remember), ("فائل تلاش کریں", search_files),
                          ("Clipboard پڑھیں", clipboard), ("Offline Mode تبدیل کریں", toggle_offline)]:
            ttk.Button(actions, text=label, command=fn).pack(side="left", expand=True, fill="x", padx=4)
        ttk.Button(win, text="Close", command=win.destroy).pack(pady=(0,12))


    def open_voice_repair_update(self):
        if not self.advanced_features:
            messagebox.showerror("59 KING", "Advanced services لوڈ نہیں ہوئے۔")
            return
        win = tk.Toplevel(self)
        win.title("59 KING — Voice Authentication / Auto Repair / Self Update")
        win.geometry("760x650")
        win.configure(bg="#090608")
        tk.Label(win, text="VOICE AUTHENTICATION • AUTO ERROR REPAIR • SELF UPDATE",
                 bg="#090608", fg="#f3d58d", font=("Segoe UI", 14, "bold"),
                 wraplength=700).pack(pady=14)
        tk.Label(win, text="وائس پروفائل صرف تجرباتی مقامی شناخت ہے؛ اسے ونڈوز پاس ورڈ یا حقیقی سکیورٹی لاک کا متبادل نہ سمجھیں۔",
                 bg="#090608", fg="#e9dfcf", wraplength=700).pack(pady=5)

        voice = tk.LabelFrame(win, text="Voice Authentication", bg="#100b0e", fg="#f3d58d")
        voice.pack(fill="x", padx=14, pady=8)
        def enroll_voice():
            if not messagebox.askyesno("اجازت", "مائیکروفون سے آپ کی آواز کے تین نمونے ریکارڈ ہوں گے۔ جاری رکھیں؟", parent=win):
                return
            def work():
                try:
                    self.advanced_features.voice_auth.enroll()
                    self.after(0, lambda: messagebox.showinfo("Voice", "آواز کا مقامی پروفائل محفوظ ہو گیا۔", parent=win))
                except Exception as exc:
                    self.advanced_features.errors.record("voice-enroll", exc)
                    self.after(0, lambda e=str(exc): messagebox.showerror("Voice", e, parent=win))
            threading.Thread(target=work, daemon=True).start()
        def verify_voice():
            if not messagebox.askyesno("اجازت", "مائیکروفون سے آواز کا نمونہ لیا جائے گا؟", parent=win):
                return
            def work():
                try:
                    result = self.advanced_features.voice_auth.verify()
                    msg = "آواز مل گئی" if result["matched"] else "آواز میچ نہیں ہوئی"
                    self.after(0, lambda: messagebox.showinfo("Voice Authentication", f"{msg}\nاسکور: {result['score']}", parent=win))
                except Exception as exc:
                    self.advanced_features.errors.record("voice-verify", exc)
                    self.after(0, lambda e=str(exc): messagebox.showerror("Voice", e, parent=win))
            threading.Thread(target=work, daemon=True).start()
        ttk.Button(voice, text="اپنی آواز رجسٹر کریں", command=enroll_voice).pack(side="left", padx=8, pady=8)
        ttk.Button(voice, text="آواز کی تصدیق کریں", command=verify_voice).pack(side="left", padx=8, pady=8)

        repair = tk.LabelFrame(win, text="Smart Error Detection / Auto Error Repair", bg="#100b0e", fg="#f3d58d")
        repair.pack(fill="x", padx=14, pady=8)
        def inspect_errors():
            lines = self.advanced_features.auto_repair.inspect()
            messagebox.showinfo("Error Log", "\n".join(lines[-60:]) or "ابھی کوئی ایرر لاگ نہیں ہے۔", parent=win)
        def reviewed_repair():
            target = filedialog.askopenfilename(parent=win, title="Python فائل منتخب کریں", filetypes=[("Python files", "*.py")])
            if not target: return
            try:
                original = Path(target).read_text(encoding="utf-8")
            except Exception as exc:
                messagebox.showerror("Repair", str(exc), parent=win); return
            editor = tk.Toplevel(win)
            editor.title("Reviewed Repair")
            editor.geometry("850x600")
            tk.Label(editor, text="AI یا developer سے درست کیا ہوا مکمل Python کوڈ یہاں پیسٹ کریں؛ لاگو کرنے سے پہلے syntax چیک اور backup بنے گا۔",
                     wraplength=800).pack(padx=10, pady=8)
            box = tk.Text(editor, wrap="none", font=("Consolas", 9))
            box.pack(fill="both", expand=True, padx=10, pady=8)
            box.insert("1.0", original)
            def apply():
                replacement = box.get("1.0", "end-1c")
                try:
                    self.advanced_features.auto_repair.validate_python(replacement)
                    if not messagebox.askyesno("تصدیق", "کیا syntax چیک شدہ تبدیلی لاگو کرنی ہے؟ اصل فائل کا backup بنے گا۔", parent=editor):
                        return
                    backup = self.advanced_features.auto_repair.apply_reviewed_python(target, replacement)
                    messagebox.showinfo("Repair", "تبدیلی لاگو ہو گئی۔ Backup: " + backup, parent=editor)
                    editor.destroy()
                except Exception as exc:
                    messagebox.showerror("Repair", str(exc), parent=editor)
            ttk.Button(editor, text="Syntax چیک اور لاگو کریں", command=apply).pack(pady=8)
        ttk.Button(repair, text="ایرر لاگ دیکھیں", command=inspect_errors).pack(side="left", padx=8, pady=8)
        ttk.Button(repair, text="Reviewed Python Repair", command=reviewed_repair).pack(side="left", padx=8, pady=8)

        update = tk.LabelFrame(win, text="Verified Self-Update", bg="#100b0e", fg="#f3d58d")
        update.pack(fill="x", padx=14, pady=8)
        url_var = tk.StringVar()
        hash_var = tk.StringVar()
        tk.Label(update, text="HTTPS update file URL", bg="#100b0e", fg="#e9dfcf").pack(anchor="w", padx=8)
        url_entry = ttk.Entry(update, textvariable=url_var)
        url_entry.pack(fill="x", padx=8, pady=3)
        self.add_paste_support(url_entry)
        tk.Label(update, text="SHA-256 (64 hexadecimal characters)", bg="#100b0e", fg="#e9dfcf").pack(anchor="w", padx=8)
        hash_entry = ttk.Entry(update, textvariable=hash_var)
        hash_entry.pack(fill="x", padx=8, pady=3)
        self.add_paste_support(hash_entry)
        def download_update():
            url, digest = url_var.get().strip(), hash_var.get().strip()
            if not url or not digest:
                messagebox.showwarning("Update", "URL اور SHA-256 دونوں درکار ہیں۔", parent=win); return
            destination = filedialog.asksaveasfilename(parent=win, title="Verified update محفوظ کریں", defaultextension=".zip",
                                                       filetypes=[("Update package", "*.zip *.exe"), ("All files", "*.*")])
            if not destination: return
            if not messagebox.askyesno("اجازت", "اپ ڈیٹ ڈاؤنلوڈ کر کے SHA-256 سے تصدیق کرنی ہے؟ انسٹال خودکار نہیں ہوگا۔", parent=win):
                return
            def work():
                try:
                    result = self.advanced_features.self_updater.download_verified(url, digest, destination)
                    self.after(0, lambda: messagebox.showinfo("Update", "فائل کی SHA-256 تصدیق کامیاب۔\n" + result, parent=win))
                except Exception as exc:
                    self.advanced_features.errors.record("self-update", exc)
                    self.after(0, lambda e=str(exc): messagebox.showerror("Update", e, parent=win))
            threading.Thread(target=work, daemon=True).start()
        ttk.Button(update, text="محفوظ طریقے سے اپ ڈیٹ ڈاؤنلوڈ کریں", command=download_update).pack(padx=8, pady=8)
        tk.Label(win, text="نوٹ: خودکار AI کوڈ لکھنا/خود انسٹال ہونا ابھی فعال نہیں؛ مرمت میں آپ کی منظوری اور اپ ڈیٹ میں معتبر SHA-256 لازمی ہے۔",
                 bg="#090608", fg="#e9dfcf", wraplength=700).pack(pady=12)
        ttk.Button(win, text="Close", command=win.destroy).pack(pady=8)

    def open_advanced_control_center(self):
        if AdvancedControlCenter is None:
            messagebox.showerror("Advanced Control Center","اضافی ماڈیول لوڈ نہیں ہو سکا۔ Jarvis فولڈر میں advanced_control_center.py موجود ہونا چاہیے۔")
            return
        AdvancedControlCenter(self)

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
    def open_new_features(self):
        if not self.new_features:
            messagebox.showerror("59 KING", "نئے فیچر ماڈیول لوڈ نہیں ہوئے۔")
            return
        win=tk.Toplevel(self)
        win.title("59 KING — New 10 Features")
        win.geometry("760x700")
        win.configure(bg="#090608")
        tk.Label(win,text="♛  59 KING — NEW 10 FEATURES + OWNER VOICE ID",
                 bg="#090608",fg="#f3d58d",font=("Segoe UI",15,"bold")).pack(pady=12)
        body=tk.Frame(win,bg="#090608"); body.pack(fill="both",expand=True,padx=16,pady=8)
        def launch():
            name=simpledialog.askstring("Smart App Launcher","پروگرام کا نام لکھیں، مثلاً Notepad یا Chrome:",parent=win)
            if not name:return
            try:
                self.new_features.launch_app(name); self.say("پروگرام کھولنے کی کمانڈ دے دی گئی۔")
            except Exception as exc:
                self.advanced_features.errors.record("app-launch",exc)
                messagebox.showerror("App Launcher",str(exc),parent=win)
        def arrange(layout):
            try:
                n=self.new_features.arrange_windows(layout)
                messagebox.showinfo("Window Management",f"{n} ونڈوز ترتیب دی گئیں۔",parent=win)
            except Exception as exc: messagebox.showwarning("Window Management",str(exc),parent=win)
        def battery():
            try:
                data=self.new_features.battery_status()
                messagebox.showinfo("Battery & Power",json.dumps(data,ensure_ascii=False,indent=2),parent=win)
            except Exception as exc: messagebox.showwarning("Battery",str(exc),parent=win)
        def wifi():
            try: messagebox.showinfo("Wi-Fi Status",self.new_features.wifi_status(),parent=win)
            except Exception as exc: messagebox.showwarning("Wi-Fi",str(exc),parent=win)
        def duplicates():
            folder=filedialog.askdirectory(parent=win,title="Choose folder to scan")
            if not folder:return
            try:
                groups=self.new_features.find_duplicates(folder)
                messagebox.showinfo("Duplicate File Finder",
                    "\n\n".join("\n".join(g) for g in groups[:30]) or "کوئی ڈپلیکیٹ فائل نہیں ملی۔",parent=win)
            except Exception as exc: messagebox.showerror("Duplicate Finder",str(exc),parent=win)
        def health():
            data=self.new_features.system_health()
            messagebox.showinfo("System Health",json.dumps(data,ensure_ascii=False,indent=2),parent=win)
        def backup():
            source=filedialog.askdirectory(parent=win,title="Select folder to back up")
            if not source:return
            destination=filedialog.askdirectory(parent=win,title="Choose backup destination")
            if not destination:return
            try:
                path=self.new_features.backup_folder(source,destination)
                messagebox.showinfo("Smart Backup","بیک اپ محفوظ ہو گیا:\n"+path,parent=win)
            except Exception as exc: messagebox.showerror("Smart Backup",str(exc),parent=win)
        def history():
            rows=self.new_features.voice_history(100)
            messagebox.showinfo("Voice Command History",
                "\n".join(f"{x.get('time')} | {'قبول' if x.get('accepted') else 'رد'} | {x.get('text')}" for x in rows[-50:]) or "ابھی وائس ہسٹری خالی ہے۔",parent=win)
        def wake():
            try:
                self.advanced_features.start_wake_word(
                    lambda:self.after(0,self.listen_voice),phrase="hello jarvis")
                messagebox.showinfo("Wake Word","ہمہ وقت سننا شروع ہو گیا۔ بند کرنے کے لیے Stop Wake Word دبائیں۔",parent=win)
            except Exception as exc: messagebox.showerror("Wake Word",str(exc),parent=win)
        def stop_wake():
            self.advanced_features.stop_wake_word()
            messagebox.showinfo("Wake Word","سننا بند کر دیا گیا۔",parent=win)
        rows=[
            ("91  Smart App Launcher — پروگرام کھولیں",launch),
            ("92  Window Management — ونڈوز ٹائل کریں",lambda:arrange("tile")),
            ("92  Window Management — ونڈوز کاسکیڈ کریں",lambda:arrange("cascade")),
            ("93  Battery & Power Manager",battery),
            ("94  Wi-Fi Manager — اسٹیٹس",wifi),
            ("95  Voice Command History",history),
            ("96  Smart Backup — منتخب فولڈر",backup),
            ("97  Duplicate File Finder — صرف اسکین",duplicates),
            ("98  System Health Monitor",health),
            ("99  Permission & Security Guard — حساس کمانڈ پر تصدیق",lambda:messagebox.showinfo("Permission Guard","حساس کاموں کے لیے اجازت کی تصدیق استعمال کی جائے گی۔",parent=win)),
            ("100 Automatic Recovery — ری ٹرائی سروس",lambda:messagebox.showinfo("Automatic Recovery","ناکام ٹاسک کو محدود 3 کوششوں تک دوبارہ چلانے کی سروس شامل ہے۔",parent=win)),
        ]
        for label,fn in rows:
            ttk.Button(body,text=label,command=fn).pack(fill="x",pady=4)
        ttk.Button(body,text="101  Self Development & Auto Upgrade — کوڈ اسکین اور نیا فیچر پلان",command=self.open_self_development).pack(fill="x",pady=4)
        ttk.Button(body,text="102  Background Website Automation — بیک گراؤنڈ ویب سائٹ کنٹرول",command=self.open_background_website).pack(fill="x",pady=4)
        ttk.Button(body,text="103  YouTube Search & Playback — ویڈیو/گانا چلائیں",command=self.open_youtube_playback).pack(fill="x",pady=4)
        ttk.Button(body,text="104  Video Download Assistant — کوالٹی منتخب کریں",command=self.open_video_download).pack(fill="x",pady=4)
        voice=tk.LabelFrame(body,text="Owner Voice Identity / Wake Word",bg="#100b0e",fg="#f3d58d")
        voice.pack(fill="x",pady=10)
        ttk.Button(voice,text="اپنی آواز رجسٹر کریں (تین نمونے)",command=self.open_voice_repair_update).pack(fill="x",padx=8,pady=4)
        ttk.Button(voice,text="Start: “Hello Jarvis”",command=wake).pack(fill="x",padx=8,pady=4)
        ttk.Button(voice,text="Stop Wake Word",command=stop_wake).pack(fill="x",padx=8,pady=4)
        tk.Label(win,text="نوٹ: آواز کی شناخت تجرباتی ہے؛ یہ ریکارڈنگ/AI voice clone کے خلاف مکمل تحفظ نہیں۔ حساس کاموں کے لیے الگ اجازت برقرار رہے گی۔",
                 bg="#090608",fg="#d8c8b0",wraplength=700).pack(pady=8)
        ttk.Button(win,text="Close",command=win.destroy).pack(pady=8)

    def open_self_development(self):
        if not self.self_development:
            messagebox.showerror("Self Development","Self-development module لوڈ نہیں ہوا۔")
            return
        request=simpledialog.askstring("59 KING Self Development",
            "کون سا نیا فیچر شامل یا بہتر کرنا ہے؟ تمام پرانے فنکشنز برقرار رہیں گے:",parent=self)
        if not request:return
        try:
            path, files=self.self_development.save_upgrade_request(request)
            inventory="\n".join(f"- {x['file']} ({x['lines']} lines)" for x in files[:30])
            prompt=("You are the self-development engineer for SHEHARYAR JARVIS AI — 59 KING Edition. "
                    "Inspect this module inventory and prepare a safe, file-by-file implementation plan for: "+request+
                    ". Preserve all existing functions. Include exact code changes, dependencies, syntax/tests, backup and rollback. "
                    "Do not claim code has been changed. Do not suggest unreviewed self-modification. "
                    "Reply in Urdu script.\n\nModules:\n"+inventory)
            if self.settings.get("api_key"):
                self.ask_ai(prompt)
            messagebox.showinfo("Self Development",
                "ماڈیولز اسکین کر لیے گئے اور اپ گریڈ درخواست محفوظ ہے:\n"+str(path)+
                ("\nمنسلک AI کو پلان کے لیے بھیج دی گئی۔" if self.settings.get("api_key") else
                 "\nAI پلان کے لیے پہلے AI Connections میں API Key لگائیں۔"),parent=self)
        except Exception as exc:
            if self.advanced_features:self.advanced_features.errors.record("self-development",exc)
            messagebox.showerror("Self Development",str(exc),parent=self)

    def open_background_website(self):
        if not self.background_browser:
            messagebox.showerror("Background Website","Background browser module لوڈ نہیں ہوا۔")
            return
        win=tk.Toplevel(self)
        win.title("59 KING — Background Website Automation")
        win.geometry("720x620")
        win.configure(bg="#090608")
        tk.Label(win,text="102  BACKGROUND WEBSITE AUTOMATION",
                 bg="#090608",fg="#f3d58d",font=("Segoe UI",15,"bold")).pack(pady=10)
        url=tk.StringVar()
        row=tk.Frame(win,bg="#090608");row.pack(fill="x",padx=14,pady=8)
        ttk.Entry(row,textvariable=url).pack(side="left",fill="x",expand=True,padx=4)
        def run(fn,success="کام مکمل ہو گیا۔"):
            try:
                result=fn()
                if isinstance(result,(dict,list)): result=json.dumps(result,ensure_ascii=False,indent=2)
                if result is not None: output.insert("end",str(result)+"\n\n");output.see("end")
                self.status.set(success)
            except Exception as exc:
                if self.advanced_features:self.advanced_features.errors.record("background-browser",exc)
                messagebox.showerror("Background Website",str(exc),parent=win)
        ttk.Button(row,text="Open in Background",command=lambda:run(lambda:self.background_browser.open(url.get()))).pack(side="left",padx=4)
        output=tk.Text(win,bg="#100b0e",fg="#e9dfcf",wrap="word")
        output.pack(fill="both",expand=True,padx=14,pady=8)
        def read_page():
            text=self.background_browser.read_text()
            output.insert("end",text+"\n\n");output.see("end")
        def click():
            selector=simpledialog.askstring("Click","CSS selector، مثلاً button[type=submit]:",parent=win)
            if selector:run(lambda:self.background_browser.click(selector))
        def fill():
            selector=simpledialog.askstring("Fill form","CSS selector، مثلاً input[name=email]:",parent=win)
            if not selector:return
            value=simpledialog.askstring("Fill form","اس فیلڈ میں کیا لکھنا ہے؟",parent=win)
            if value is not None:run(lambda:self.background_browser.fill(selector,value))
        def screenshot():
            path=Path.home()/"Pictures"/("Jarvis_Background_"+datetime.now().strftime("%Y%m%d_%H%M%S")+".png")
            run(lambda:self.background_browser.screenshot(path))
        actions=tk.Frame(win,bg="#090608");actions.pack(fill="x",padx=12,pady=8)
        buttons=[
            ("Read Page",lambda:run(read_page)),("Scroll Down",lambda:run(lambda:self.background_browser.scroll("down"))),
            ("Scroll Up",lambda:run(lambda:self.background_browser.scroll("up"))),("Click",click),("Fill Form",fill),
            ("Back",lambda:run(self.background_browser.back)),("Forward",lambda:run(self.background_browser.forward)),
            ("Wait 2 sec",lambda:run(lambda:self.background_browser.wait(2))),("Screenshot",screenshot),
            ("Close Background Browser",lambda:run(self.background_browser.close,"بیک گراؤنڈ براؤزر بند ہو گیا۔"))
        ]
        for i,(label,fn) in enumerate(buttons):
            ttk.Button(actions,text=label,command=fn).grid(row=i//2,column=i%2,sticky="ew",padx=3,pady=3)
        actions.columnconfigure(0,weight=1);actions.columnconfigure(1,weight=1)
        tk.Label(win,text="نوٹ: لاگ اِن، فارم جمع کرانے یا حساس ویب کارروائی سے پہلے صارف کی اجازت ضروری ہے۔",
                 bg="#090608",fg="#d8c8b0",wraplength=680).pack(pady=4)
        win.protocol("WM_DELETE_WINDOW",lambda:(self.background_browser.close(),win.destroy()))

    def listen_voice(self):
        if not sr:
            messagebox.showinfo("Voice","Voice recognition package missing. Reinstall using requirements.")
            return
        def worker():
            try:
                if not self.advanced_features:
                    raise RuntimeError("Voice authentication service دستیاب نہیں۔")
                profile=self.advanced_features.voice_auth.path
                if not profile.exists():
                    self.after(0,lambda:messagebox.showwarning(
                        "Owner Voice Setup","پہلے Voice / Repair / Update میں اپنی آواز کے تین نمونے رجسٹر کریں۔"))
                    return
                auth=self.advanced_features.voice_auth.verify()
                if not auth.get("matched"):
                    self.new_features.record_voice_command("[blocked: unrecognized speaker]",False,
                                                           "speaker verification failed")
                    self.after(0,lambda:self.status.set("Unknown speaker — ignored"))
                    return
                self.after(0,lambda:self.say("جی سر، JARVIS تیار ہے۔"))
                recog=sr.Recognizer()
                with sr.Microphone() as source:
                    self.after(0,lambda:self.status.set("Listening..."))
                    audio=recog.listen(source,timeout=5,phrase_time_limit=8)
                text=None
                errors=[]
                # Try common language models; the AI chat can then understand mixed Urdu/Roman Urdu/English.
                for lang in ("ur-PK","en-US","pa-IN","hi-IN","ar-SA","fr-FR","de-DE","es-ES","it-IT","tr-TR","zh-CN","ja-JP","ko-KR","ru-RU","pt-BR","bn-BD"):
                    try:
                        text=recog.recognize_google(audio,language=lang)
                        if text: break
                    except Exception as err: errors.append(str(err))
                if not text: raise RuntimeError("آواز سمجھ نہیں آئی۔ دوبارہ بولیں یا ٹیکسٹ لکھیں۔")
                self.new_features.record_voice_command(text,True,"owner voice matched")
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
            if not messagebox.askyesno("اجازت درکار ہے","کیا جاروِس کو ماؤس پر یہ عمل کرنے کی اجازت ہے؟\n\n"+q):
                self.say("ٹھیک ہے، یہ عمل منسوخ کر دیا۔")
                return True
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
            if not messagebox.askyesno("اجازت درکار ہے","کیا جاروِس کو کی بورڈ پر یہ عمل کرنے کی اجازت ہے؟\n\n"+q):
                self.say("ٹھیک ہے، یہ عمل منسوخ کر دیا۔")
                return True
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
        """Open the Anything App / Plugin Hub. API secrets stay in memory only."""
        if PluginHubWindow is None:
            messagebox.showerror("59 KING Plugin Hub", "Plugin Hub module load نہیں ہوا۔ plugin_hub.py کو Jarvis فولڈر میں رکھیں۔")
            return
        PluginHubWindow(self)

    def launch_system_tool(self,tool):
        labels={"calc":"کیلکولیٹر","notepad":"نوٹ پیڈ","taskmgr":"ٹاسک مینیجر"}
        self.say(labels.get(tool,tool)+" کھول رہا ہوں۔")
        try:
            if sys.platform=="win32": subprocess.Popen([tool])
            elif tool=="calc": subprocess.Popen(["gnome-calculator"])
            else: subprocess.Popen(["gedit"])
            self.say(labels.get(tool,tool)+" کھل گیا ہے۔")
        except Exception as exc:
            self.say(labels.get(tool,tool)+" نہیں کھل سکا۔")
            messagebox.showerror("System tool",str(exc))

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
            if any(x.get("name","").lower()==n.lower() for x in items):
                messagebox.showwarning("Already exists","یہ نام پہلے سے موجود ہے۔ پرانی انٹری محفوظ رکھی گئی ہے۔ نیا نام منتخب کریں۔",parent=win)
                return
            items.append({"name":n,"target":t})
            self.settings["custom_plugins"]=items
            self.config_path.write_text(json.dumps(self.settings,ensure_ascii=False,indent=2),encoding="utf-8")
            messagebox.showinfo("Saved","Connection saved."); win.destroy()
        ttk.Button(win,text="Save connection",command=save).pack(pady=6)
        ttk.Button(win,text="Request a new feature / save for later",command=self.save_feature_request).pack(pady=4)
        tk.Label(win,text="Saved connections (existing entries are preserved)",font=("Segoe UI",11,"bold")).pack(pady=8)
        for item in self.settings.get("custom_plugins",[]):
            def launch(x=item):
                try:
                    if x["target"].startswith(("http://","https://")): self.open_url(x["target"])
                    else: subprocess.Popen([x["target"]])
                except Exception as e: messagebox.showerror("Launch",str(e))
            ttk.Button(win,text="Open • "+item.get("name","App"),command=launch).pack(fill="x",padx=18,pady=3)

    def save_feature_request(self):
        request=simpledialog.askstring("Jarvis Feature Request","جاروِس میں کون سا نیا فیچر، ایپ یا ویب سائٹ شامل یا بہتر کرنی ہے؟")
        if not request or not request.strip(): return
        folder=Path.home()/"Documents"/"Jarvis-Feature-Requests"
        folder.mkdir(parents=True,exist_ok=True)
        path=folder/"pending_requests.json"
        try:
            items=json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
            items.append({"request":request.strip(),"created":datetime.now().isoformat(timespec="seconds"),"status":"pending"})
            path.write_text(json.dumps(items,ensure_ascii=False,indent=2),encoding="utf-8")
            self.say("آپ کی تبدیلی کی درخواست محفوظ ہو گئی ہے۔ انٹرنیٹ کے بغیر بھی بعد میں اس پر کام کیا جا سکتا ہے۔")
        except Exception as exc: messagebox.showerror("Feature request",str(exc))

    def check_for_updates(self):
        self.status.set("اپ ڈیٹ چیک ہو رہی ہے...")
        def worker():
            try:
                url="https://api.github.com/repos/mehmoodsharyar57-code/Jarvis-Desktop-Voice-Assistant/releases/latest"
                req=urllib.request.Request(url,headers={"Accept":"application/vnd.github+json","User-Agent":"59-KING-Jarvis"})
                with urllib.request.urlopen(req,timeout=12) as response: release=json.loads(response.read().decode("utf-8"))
                tag=release.get("tag_name","")
                assets=release.get("assets",[])
                if not tag: raise RuntimeError("ابھی کوئی باقاعدہ ریلیز شائع نہیں ہوئی۔")
                names="\\n".join(a.get("name","") for a in assets) or "اس ریلیز میں ڈاؤن لوڈ فائل موجود نہیں۔"
                page=release.get("html_url","https://github.com/mehmoodsharyar57-code/Jarvis-Desktop-Voice-Assistant/releases")
                self.after(0,lambda:self._show_update_result(tag,names,page))
            except Exception as exc:
                self.after(0,lambda e=str(exc):messagebox.showinfo("Update check","آن لائن اپ ڈیٹ چیک نہیں ہو سکی۔ آف لائن فیچرز چلتے رہیں گے۔\\n"+e))
            finally:self.after(0,lambda:self.status.set("Ready"))
        threading.Thread(target=worker,daemon=True).start()

    def _show_update_result(self,tag,assets,page):
        win=tk.Toplevel(self); win.title("59 KING • Update Center"); win.geometry("500x300")
        tk.Label(win,text="JARVIS UPDATE CENTER",font=("Segoe UI",16,"bold"),fg="#f2bd55").pack(pady=14)
        tk.Label(win,text="Latest release: "+tag,font=("Segoe UI",11,"bold")).pack(pady=5)
        tk.Label(win,text="Available files:\\n"+assets,wraplength=450,justify="left").pack(pady=8)
        tk.Label(win,text="اپ ڈیٹ سے پہلے بیک اپ رکھیں۔ انسٹالیشن آپ کی اجازت سے ہوگی۔",wraplength=450).pack(pady=6)
        ttk.Button(win,text="Open official update page",command=lambda:self.open_url(page)).pack(pady=10)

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
                    model=self.settings.get("model","gpt-6.3-astra"); key=self.settings.get("api_key","")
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
        controls=tk.Frame(win); controls.pack(pady=8)
        ttk.Button(controls,text="Generate code proposal (online)",command=generate).pack(side="left",padx=5)
        ttk.Button(controls,text="Save request for later (offline)",command=self.save_feature_request).pack(side="left",padx=5)
        tk.Label(win,text="جاروِس موجودہ فائلیں خودکار طور پر تبدیل یا حذف نہیں کرے گا؛ تبدیلی سے پہلے بیک اپ، ٹیسٹ اور آپ کی منظوری ضروری ہے۔",
                 wraplength=610).pack(padx=12,pady=4)

    def open_youtube_playback(self):
        if not self.media_assistant:
            messagebox.showerror("YouTube", "Media Assistant ماڈیول دستیاب نہیں۔")
            return
        query=simpledialog.askstring("103 — YouTube Playback",
            "گانے یا ویڈیو کا نام بتائیں، مثال: Atif Aslam song:",parent=self)
        if not query:return
        try:
            url=self.media_assistant.play_youtube(query)
            self.say("یوٹیوب پر آپ کی ویڈیو تلاش کر رہا ہوں۔")
            self.log_line("JARVIS: YouTube search opened: "+url)
        except Exception as exc:
            messagebox.showerror("YouTube",str(exc),parent=self)

    def open_video_download(self):
        if not self.media_assistant:
            messagebox.showerror("Video Download", "Media Assistant ماڈیول دستیاب نہیں۔")
            return
        url=simpledialog.askstring("104 — Video Download",
            "ویڈیو کا براہِ راست لنک دیں۔ YouTube لنکس کے لیے YouTube کی اپنی Download سہولت استعمال کریں:",parent=self)
        if not url:return
        win=tk.Toplevel(self);win.title("Choose Video Quality");win.geometry("390x220")
        win.configure(bg="#090608")
        tk.Label(win,text="ویڈیو کی کوالٹی منتخب کریں",bg="#090608",fg="#f3d58d",
                 font=("Segoe UI",13,"bold")).pack(pady=16)
        quality=tk.StringVar(value="1080")
        ttk.Combobox(win,textvariable=quality,state="readonly",
                     values=["360","420","480","720","1080","1440","2160"]).pack(pady=8)
        def start():
            try:
                result=self.media_assistant.download_authorized_video(url,int(quality.get()))
                messagebox.showinfo("Download Complete",
                    f"{result['title']}\nکوالٹی: {result.get('height') or quality.get()}p\nفولڈر: {result['folder']}",parent=win)
                self.say("ویڈیو ڈاؤنلوڈ مکمل ہو گیا۔")
                win.destroy()
            except Exception as exc:
                messagebox.showwarning("Download محدود ہے",str(exc),parent=win)
        ttk.Button(win,text="Start Download",command=start).pack(pady=12)

    def run_command(self):
        q=self.command.get().strip().lower()
        if not q:return
        self.log_line("YOU: "+q); self.command.set("")
        # Additive commands for the 15 new services; legacy command routes remain below.
        extra = getattr(self, "missing_features", None)
        if extra:
            try:
                if q.startswith("remember ") or q.startswith("یاد رکھو "):
                    raw=q.split(" ",1)[1]
                    if " as " in raw: key,value=raw.split(" as ",1)
                    elif " کو " in raw and " یاد " in raw:
                        key,value=raw.split(" کو ",1); value=value.replace(" یاد رکھو","").strip()
                    else: raise ValueError("استعمال: remember key as value")
                    extra.remember(key,value); self.say("یہ بات Smart Memory میں محفوظ ہو گئی۔"); return
                if q in ("recall memory","میری یادداشت دکھاؤ","یادداشت دکھاؤ"):
                    self.say(json.dumps(extra.recall(),ensure_ascii=False) if extra.recall() else "Smart Memory خالی ہے۔"); return
                if q.startswith("forget memory ") or q.startswith("یادداشت بھلاؤ "):
                    key=q.split(" ",2)[-1]; self.say("یادداشت حذف کر دی گئی۔" if extra.forget(key) else "یہ یادداشت نہیں ملی۔"); return
                if q.startswith("remind me in ") or q.startswith("مجھے یاد دلانا "):
                    match=re.match(r"remind me in\s+(\d+)\s+(seconds?|minutes?|hours?)\s+(.+)",q)
                    if not match: raise ValueError("استعمال: remind me in 10 minutes message")
                    amount=int(match.group(1)); unit=match.group(2)
                    seconds=amount*(3600 if unit.startswith("hour") else 60 if unit.startswith("minute") else 1)
                    item=extra.schedule_reminder(match.group(3),seconds,notify=lambda msg:self.after(0,lambda:self.say("یاد دہانی: "+msg)))
                    self.say("یاد دہانی محفوظ ہو گئی۔"); return
                if q.startswith("search files ") or q.startswith("فائلوں میں تلاش "):
                    term=q.split(" ",2)[-1]; hits=extra.search_files(term)
                    self.say("فائل تلاش کے نتائج: "+json.dumps(hits[:10],ensure_ascii=False)); return
                if q in ("offline mode","آف لائن موڈ","offline help"):
                    self.say(extra.offline_answer("help")); return
                if q in ("show jarvis errors","جاروِس کی غلطیاں دکھاؤ"):
                    self.say(json.dumps(extra.recent_errors(),ensure_ascii=False)); return
                if q in ("clipboard read","کلپ بورڈ پڑھو"):
                    self.say(extra.clipboard_get(self)); return
                if q.startswith("clipboard write ") or q.startswith("کلپ بورڈ میں لکھو "):
                    extra.clipboard_set(self,q.split(" ",2)[-1]); self.say("کلپ بورڈ اپ ڈیٹ ہو گیا۔"); return
                if q in ("start screen recording","اسکرین ریکارڈنگ شروع کرو"):
                    output=Path.home()/"Videos"/("JARVIS_"+datetime.now().strftime("%Y%m%d_%H%M%S")+".mp4")
                    extra.start_screen_recording(output); self.say("اسکرین ریکارڈنگ شروع ہو گئی۔"); return
                if q in ("stop screen recording","اسکرین ریکارڈنگ بند کرو"):
                    self.say("ریکارڈنگ بند کر دی گئی۔" if extra.stop_screen_recording() else "اس وقت ریکارڈنگ جاری نہیں۔"); return
                if q in ("list local plugins","پلگ ان فہرست دکھاؤ"):
                    self.say("مقامی پلگ ان: "+", ".join(extra.plugin_catalog())); return
                if q in ("check jarvis release","جاروِس کا نیا ورژن چیک کرو"):
                    def check_release():
                        try:
                            result=extra.check_update()
                            self.after(0,lambda:self.say("تازہ ریلیز: "+str(result.get("tag"))+" — "+str(result.get("url"))))
                        except Exception as exc:
                            extra.record_error("update-check",exc)
                            self.after(0,lambda:self.say("اپ ڈیٹ چیک نہیں ہو سکا: "+str(exc)))
                    extra.executor.submit(check_release); self.say("ریلیز چیک شروع کر دیا ہے۔"); return
                if q in ("start wake word","ویک ورڈ شروع کرو"):
                    extra.start_wake_word(lambda:self.after(0,lambda:self.say("جی سر، میں سن رہا ہوں۔")))
                    self.say("Wake Word listener شروع کر دیا۔"); return
            except Exception as exc:
                extra.record_error("command-dispatch",exc)
                self.say("اس فیچر میں مسئلہ آیا: "+str(exc)); return
        # Extended browser, PC-control, backup and self-development commands.
        suite=getattr(self,"autonomy",None)
        browser=getattr(self,"background_browser",None)
        if suite:
            try:
                if q.startswith("web open ") or q.startswith("بیک گراؤنڈ ویب سائٹ کھولو "):
                    url=q.split(" ",2)[-1].strip()
                    result=browser.open(url) if browser else None
                    self.say("بیک گراؤنڈ براؤزر میں ویب سائٹ کھل گئی: "+str(result)); return
                if q in ("web read","صفحے کا متن پڑھو") and browser:
                    self.say(browser.read_text()); return
                if q.startswith("web scroll ") and browser:
                    direction=q.split(" ",2)[-1]; self.say(str(browser.scroll(direction))); return
                if q in ("web back","پچھلا صفحہ") and browser:
                    self.say(str(browser.back())); return
                if q in ("web forward","اگلا صفحہ") and browser:
                    self.say(str(browser.forward())); return
                if q.startswith("web wait ") and browser:
                    self.say(str(browser.wait(float(q.split()[-1])))); return
                if q.startswith("web screenshot ") and browser:
                    self.say("ویب سائٹ اسکرین شاٹ: "+browser.screenshot(q.split(" ",2)[-1])); return
                if q in ("web close","بیک گراؤنڈ براؤزر بند کرو") and browser:
                    browser.close(); self.say("بیک گراؤنڈ براؤزر بند کر دیا۔"); return
                if q.startswith("web fill ") and browser:
                    parts=q[len("web fill "):].split("|",1)
                    if len(parts)!=2: raise ValueError("استعمال: web fill CSS-selector | value")
                    browser.fill(parts[0].strip(),parts[1].strip()); self.say("فارم فیلڈ بھر دی گئی؛ فارم خودکار طور پر جمع نہیں کیا۔"); return
                if q.startswith("web submit ") and browser:
                    if not messagebox.askyesno("Website Form","کیا آپ منتخب فارم/بٹن جمع کرنا چاہتے ہیں؟"): return
                    browser.submit(q[len("web submit "):].strip()); self.say("منتخب فارم بٹن پر کلک کر دیا۔"); return
                if q.startswith("web key ") and browser:
                    browser.keyboard(q.split(" ",2)[-1]); self.say("ویب کی بورڈ کمانڈ چلا دی۔"); return
                if q.startswith("web type ") and browser:
                    browser.type_text(q.split(" ",2)[-1]); self.say("ویب صفحے پر متن لکھ دیا۔"); return
                if q.startswith("pc type ") or q.startswith("کمپیوٹر پر لکھو "):
                    suite.type_computer_text(q.split(" ",2)[-1]); self.say("کمپیوٹر پر متن لکھ دیا۔"); return
                if q.startswith("pc hotkey "):
                    suite.keyboard_shortcut(*q.split()[2:]); self.say("کی بورڈ شارٹ کٹ چلا دیا۔"); return
                if q.startswith("pc click"):
                    parts=q.split()
                    if len(parts)==3: suite.mouse_click(int(parts[1]),int(parts[2]))
                    else: suite.mouse_click()
                    self.say("ماؤس کلک مکمل۔"); return
                if q.startswith("pc scroll "):
                    suite.mouse_scroll(int(q.split()[-1])); self.say("ماؤس اسکرول مکمل۔"); return
                if q in ("pc processes","چلتے پروگرام دکھاؤ"):
                    rows=suite.running_programs()
                    self.say(json.dumps(rows[:40],ensure_ascii=False)); return
                if q in ("pc ocr","اسکرین کا متن پڑھو"):
                    self.say(suite.read_screen_ocr() or "اسکرین پر قابلِ شناخت متن نہیں ملا۔"); return
                if q.startswith("pc settings "):
                    self.say("Windows Settings کھول رہا ہوں: "+suite.open_windows_settings(q.split()[-1])); return
                if q.startswith("pc copy ") or q.startswith("pc move "):
                    action,rest=q.split(" ",1); parts=rest[5:].split("|",1)
                    if len(parts)!=2: raise ValueError("استعمال: pc copy source | destination")
                    result=suite.copy_file(*[x.strip() for x in parts]) if action=="pc" and rest.startswith("copy ") else suite.move_file(*[x.strip() for x in parts])
                    self.say("فائل آپریشن مکمل: "+result); return
                if q.startswith("offline ai "):
                    self.say(suite.ollama_chat(q[len("offline ai "):])); return
                if q.startswith("backup folder "):
                    sources=[x.strip() for x in q[len("backup folder "):].split("|") if x.strip()]
                    result=suite.full_backup(sources)
                    self.say("بیک اپ مکمل اور verification: "+json.dumps(result,ensure_ascii=False)); return
                if q.startswith("backup schedule "):
                    parts=q[len("backup schedule "):].split("|")
                    if len(parts)<2: raise ValueError("استعمال: backup schedule seconds | folder1;folder2")
                    result=suite.schedule_backup([x.strip() for x in parts[1].split(";") if x.strip()],int(parts[0]))
                    self.say("مقررہ بیک اپ محفوظ: "+json.dumps(result,ensure_ascii=False)); return
                if q.startswith("camera backup "):
                    if not messagebox.askyesno("Camera Backup","کیا آپ ابھی کیمرہ استعمال کرنے اور ایک تصویر محفوظ کرنے کی اجازت دیتے ہیں؟"): return
                    path=suite.camera_backup(q[len("camera backup "):].strip(),approved=True)
                    self.say("کیمرہ بیک اپ محفوظ ہو گیا: "+path); return
                if q.startswith("build exe "):
                    entry=q[len("build exe "):].strip()
                    if not messagebox.askyesno("Build Windows EXE","کیا آپ PyInstaller کے ذریعے Windows EXE بنانا چاہتے ہیں؟"): return
                    result=suite.build_windows_exe(entry,approved=True); self.say("EXE build فولڈر: "+result); return
                if q.startswith("build portable zip "):
                    parts=q[len("build portable zip "):].split("|",1)
                    if len(parts)!=2: raise ValueError("استعمال: build portable zip source-folder | output.zip")
                    if not messagebox.askyesno("Portable ZIP","کیا آپ منتخب فولڈر کو Portable ZIP میں پیک کرنا چاہتے ہیں؟"): return
                    result=suite.build_portable_zip(parts[0].strip(),parts[1].strip(),approved=True)
                    self.say("Portable ZIP تیار: "+result); return
                if q.startswith("appearance theme "):
                    self.say(json.dumps(suite.set_appearance(theme=q[len("appearance theme "):]),ensure_ascii=False)); return
                if q.startswith("appearance logo "):
                    self.say(json.dumps(suite.set_appearance(logo=q[len("appearance logo "):]),ensure_ascii=False)); return
                if q.startswith("appearance animation "):
                    self.say(json.dumps(suite.set_appearance(animation=q[len("appearance animation "):]),ensure_ascii=False)); return
                if q.startswith("JARVIS add feature ") or q.startswith("jarvis add feature ") or q.startswith("یہ فیچر جاروِس میں شامل کرو "):
                    request=q.split(" ",3)[-1] if q.lower().startswith("jarvis add feature ") else q[len("یہ فیچر جاروِس میں شامل کرو "):]
                    plan=suite.prepare_self_development(request)
                    self.say("سیلف ڈویلپمنٹ نے درخواست اور موجودہ ماڈیولز محفوظ کر لیے ہیں۔ اب میں اس فیچر کا اردو میں پلان تیار کر رہا ہوں۔")
                    self.ask_ai("You are JARVIS self-development engineer. User request: "+request+
                        ". Inspect this module inventory: "+json.dumps(plan,ensure_ascii=False)+
                        ". Explain exact missing capability, files to change, preserve every existing feature, tests, backup and rollback. Do not claim code was changed. Ask for explicit approval before applying any patch. Reply in Urdu script.")
                    return
            except Exception as exc:
                if getattr(self,"missing_features",None): self.missing_features.record_error("autonomy-command",exc)
                self.say("یہ کام مکمل نہیں ہو سکا: "+str(exc)); return

        # Text-command shortcuts: the same command box accepts typed commands.
        if any(x in q for x in ["download this video","download video","ویڈیو ڈاؤنلوڈ","اس ویڈیو کو ڈاؤنلوڈ"]):
            self.open_video_download(); return
        if any(x in q for x in ["play on youtube","play youtube","یوٹیوب پر چلاؤ","یوٹیوب پر چلا دو","گانا چلاؤ","ویڈیو چلاؤ"]):
            term=q
            for token in ["play on youtube","play youtube","یوٹیوب پر چلاؤ","یوٹیوب پر چلا دو","گانا چلاؤ","ویڈیو چلاؤ","کروم کھولو","کروم اوپن کرو"]:
                term=term.replace(token,"")
            self.open_youtube_playback() if not term.strip() else self.media_assistant.play_youtube(term.strip())
            return
        if any(x in q for x in ["open downloads","downloads folder","ڈاؤنلوڈ فولڈر کھولو"]):
            target=Path.home()/"Downloads"
            target.mkdir(parents=True,exist_ok=True)
            try:
                self.say("میں آپ کے لیے Downloads فولڈر کھول رہا ہوں۔")
                if sys.platform=="win32": os.startfile(str(target))
                elif sys.platform=="darwin": subprocess.Popen(["open",str(target)])
                else: subprocess.Popen(["xdg-open",str(target)])
                self.say("Downloads فولڈر کھل گیا ہے۔")
            except Exception as exc: self.say("فولڈر نہیں کھل سکا: "+str(exc))
            return
        if any(x in q for x in ["open desktop","desktop folder","ڈیسک ٹاپ کھولو"]):
            target=Path.home()/"Desktop"
            try:
                self.say("میں آپ کے لیے Desktop فولڈر کھول رہا ہوں۔")
                if sys.platform=="win32": os.startfile(str(target))
                elif sys.platform=="darwin": subprocess.Popen(["open",str(target)])
                else: subprocess.Popen(["xdg-open",str(target)])
                self.say("Desktop فولڈر کھل گیا ہے۔")
            except Exception as exc: self.say("فولڈر نہیں کھل سکا: "+str(exc))
            return
        if any(x in q for x in ["open documents","documents folder","دستاویزات کھولو"]):
            target=Path.home()/"Documents"
            try:
                self.say("میں آپ کے لیے Documents فولڈر کھول رہا ہوں۔")
                if sys.platform=="win32": os.startfile(str(target))
                elif sys.platform=="darwin": subprocess.Popen(["open",str(target)])
                else: subprocess.Popen(["xdg-open",str(target)])
                self.say("Documents فولڈر کھل گیا ہے۔")
            except Exception as exc: self.say("فولڈر نہیں کھل سکا: "+str(exc))
            return
        if any(x in q for x in ["advanced control center","control center کھولو","ایڈوانس کنٹرول سینٹر"]):
            self.open_advanced_control_center(); return
        if any(x in q for x in ["backup full project","full jarvis backup","مکمل جاروِس بیک اپ"]):
            self.open_advanced_control_center()
            self.say("Advanced Control Center میں Full backup والا بٹن دبائیں۔")
            return
        if any(x in q for x in ["check updates","check for updates","اپ ڈیٹ چیک کرو"]):
            self.check_for_updates(); return
        if any(x in q for x in ["understand my screen","read screen","اسکرین سمجھو","اسکرین پڑھو"]):
            self.read_screen_text(); return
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
        provider_box=ttk.Combobox(win,textvariable=provider,
            values=["OpenAI / ChatGPT","Google Gemini","DeepSeek AI","Claude AI","Cloud AI / Custom","Custom OpenAI-compatible"],
            state="readonly")
        provider_box.pack(fill="x",padx=22)
        provider_defaults={
            "OpenAI / ChatGPT":("gpt-6.3-astra","https://api.openai.com/v1"),
            "Google Gemini":("gemini-3.8-flash","https://generativelanguage.googleapis.com"),
            "DeepSeek AI":("deepseek-chat","https://api.deepseek.com"),
            "Claude AI":("claude-sonnet-5-5","https://api.anthropic.com")}
        def provider_changed(_event=None):
            if provider.get() in provider_defaults:
                model.set(provider_defaults[provider.get()][0])
                base.set(provider_defaults[provider.get()][1])
        provider_box.bind("<<ComboboxSelected>>",provider_changed)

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
            if provider.get() in ("Custom OpenAI-compatible","Cloud AI / Custom"):
                url=updated["base_url"]
                if not url.startswith(("https://","http://")):
                    messagebox.showerror("Base URL","درست http:// یا https:// Base URL درج کریں۔",parent=win)
                    return
            elif provider.get() in provider_defaults:
                updated["base_url"]=provider_defaults[provider.get()][1]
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

    @staticmethod
    def _safe_api_error(exc, secret=""):
        if isinstance(exc, urllib.error.HTTPError):
            try: detail=exc.read(1200).decode("utf-8",errors="replace")
            except Exception: detail="Provider returned an HTTP error."
            if exc.code==401: message="HTTP 401: API Key غلط، منسوخ، یا غیر مجاز ہے۔"
            elif exc.code==403: message="HTTP 403: API Key یا اکاؤنٹ کی اجازت چیک کریں۔"
            elif exc.code==404: message="HTTP 404: Model ID یا API endpoint دستیاب نہیں۔"
            elif exc.code==429: message="HTTP 429: API quota، billing یا rate limit پوری ہو گئی ہے۔"
            elif exc.code>=500: message=f"HTTP {exc.code}: AI سروس عارضی طور پر دستیاب نہیں۔"
            else: message=f"HTTP {exc.code}: {detail}"
        elif isinstance(exc, urllib.error.URLError):
            message="نیٹ ورک کنکشن ناکام: "+str(getattr(exc,"reason",exc))
        else: message=str(exc)
        if secret: message=message.replace(secret,"[API KEY HIDDEN]")
        return message[:1400]

    def test_ai_connection(self,provider,model,key,base,parent):
        self.status.set("AI connection test...")
        def worker():
            try:
                if provider=="Google Gemini":
                    payload={"contents":[{"role":"user","parts":[{"text":"Reply with OK"}]}],"generationConfig":{"maxOutputTokens":8}}
                    url="https://generativelanguage.googleapis.com/v1beta/models/"+urllib.parse.quote(model,safe="")+":generateContent?key="+urllib.parse.quote(key)
                    req=urllib.request.Request(url,data=json.dumps(payload).encode(),headers={"Content-Type":"application/json"},method="POST")
                    with urllib.request.urlopen(req,timeout=25) as response: data=json.loads(response.read().decode("utf-8"))
                    if not data.get("candidates"): raise RuntimeError("Provider نے کوئی جواب نہیں دیا۔")
                elif provider=="Claude AI":
                    payload={"model":model,"max_tokens":16,"messages":[{"role":"user","content":"Reply with OK"}]}
                    req=urllib.request.Request("https://api.anthropic.com/v1/messages",data=json.dumps(payload).encode(),
                        headers={"Content-Type":"application/json","x-api-key":key,"anthropic-version":"2023-06-01"},method="POST")
                    with urllib.request.urlopen(req,timeout=25) as response: data=json.loads(response.read().decode("utf-8"))
                    if not data.get("content"): raise RuntimeError("Claude نے کوئی جواب نہیں دیا۔")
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
                safe=self._safe_api_error(exc,key)
                self.after(0,lambda s=safe:messagebox.showerror("Connection test failed",
                    "کنکشن کامیاب نہیں ہوا۔ وجہ:\\n\\n"+s,parent=parent))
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
                system=("You are SHEHARYAR JARVIS, a helpful multilingual Windows desktop assistant. Understand and reply naturally in the user's language, including Urdu script, Roman Urdu, Punjabi, English and other languages. "
                "Never claim full unrestricted access. Return ONLY JSON with keys reply and action. For ordinary conversation action=null. "
                "Allowed actions: mouse_move with direction right/left/up/down; mouse_click with button left/right/double; "
                "mouse_scroll with direction up/down; key_press with key enter/esc/tab/space; hotkey with keys array limited to ctrl+c,ctrl+v,ctrl+a,ctrl+s,alt+left; "
                "type_text with text. Never invent an action outside this allowlist. Never execute code, shell commands, install drivers, change security settings, access passwords, or bypass permissions. "
                "The desktop app will ask the user to approve every AI-proposed mouse or keyboard action. If the user asks for deletion, sending messages, purchases, shutdown, restart, or risky changes, explain and request separate confirmation.")
                history=self.chat_history[-10:]
                if provider=="Google Gemini":
                    contents=[{"role":"user" if item["role"]=="user" else "model","parts":[{"text":item["content"]}]} for item in history]
                    contents.append({"role":"user","parts":[{"text":user_text}]})
                    payload={"system_instruction":{"parts":[{"text":system}]},"contents":contents,"generationConfig":{"temperature":0.3}}
                    url="https://generativelanguage.googleapis.com/v1beta/models/"+urllib.parse.quote(model,safe="")+":generateContent?key="+urllib.parse.quote(key)
                    req=urllib.request.Request(url,data=json.dumps(payload).encode(),headers={"Content-Type":"application/json"},method="POST")
                    with urllib.request.urlopen(req,timeout=45) as resp:data=json.loads(resp.read().decode())
                    answer=data["candidates"][0]["content"]["parts"][0]["text"]
                elif provider=="Claude AI":
                    msgs=[{"role":x["role"],"content":x["content"]} for x in history if x["role"] in ("user","assistant")]
                    msgs.append({"role":"user","content":user_text})
                    payload={"model":model,"max_tokens":1200,"system":system,"messages":msgs}
                    req=urllib.request.Request("https://api.anthropic.com/v1/messages",data=json.dumps(payload).encode(),
                        headers={"Content-Type":"application/json","x-api-key":key,"anthropic-version":"2023-06-01"},method="POST")
                    with urllib.request.urlopen(req,timeout=45) as resp:data=json.loads(resp.read().decode())
                    answer="".join(p.get("text","") for p in data.get("content",[]) if p.get("type")=="text")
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
            except Exception as e:
                msg=self._safe_api_error(e,self.settings.get("api_key",""))
                self.after(0,lambda m=msg:self.say("AI رابطہ ناکام ہوا: "+m))
            finally:self.after(0,lambda:self.status.set("Ready"))
        threading.Thread(target=worker,daemon=True).start()

    def handle_ai_result(self, result):
        action=result.get("action")
        reply=str(result.get("reply","جی، میں حاضر ہوں۔"))
        if action and self.gui:
            # Every AI-proposed desktop action is shown to the user before execution.
            summary=json.dumps(action,ensure_ascii=False)
            if not messagebox.askyesno("جاروِس کی اجازت","کیا آپ اس کمپیوٹر ایکشن کی اجازت دیتے ہیں؟\n\n"+summary):
                self.say(reply+" (آپ کی اجازت نہ ملنے پر کوئی کمپیوٹر ایکشن نہیں کیا گیا۔)")
                return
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
