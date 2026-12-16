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
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
from pathlib import Path
from datetime import datetime

APP = "SHEHARYAR JARVIS AI — 59 KING Edition"
BLUE = "#082b60"
BG = "#071a38"
CYAN = "#8edcff"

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
        try:
            import pyautogui
            self.gui = pyautogui
            self.gui.FAILSAFE = True
            self.gui.PAUSE = 0.15
        except Exception:
            self.gui = None
        if pyttsx3:
            try: self.engine = pyttsx3.init()
            except Exception: self.engine = None
        self._build()
        self.say("السلام علیکم! جاروِس تیار ہے۔ آپ اردو یا انگریزی میں حکم دے سکتے ہیں۔")
        self.after(1500, self.refresh_health)

    def _build(self):
        head=tk.Frame(self,bg=BLUE,height=82); head.pack(fill="x")
        tk.Label(head,text="♛  SHEHARYAR JARVIS AI",bg=BLUE,fg="white",font=("Segoe UI",22,"bold")).pack(side="left",padx=20,pady=12)
        tk.Label(head,text="59 KING EDITION  •  DESKTOP CONTROL",bg=BLUE,fg=CYAN,font=("Segoe UI",10,"bold")).pack(side="left",padx=10)
        body=tk.Frame(self,bg=BG); body.pack(fill="both",expand=True,padx=14,pady=14)
        left=tk.Frame(body,bg="#102c55",width=235); left.pack(side="left",fill="y",padx=(0,12))
        tk.Label(left,text="SYSTEM STATUS",bg="#102c55",fg=CYAN,font=("Segoe UI",11,"bold")).pack(anchor="w",padx=14,pady=(16,8))
        self.health=tk.StringVar(value="چیک ہو رہا ہے...")
        tk.Label(left,textvariable=self.health,bg="#102c55",fg="white",justify="left",wraplength=205,font=("Segoe UI",10)).pack(anchor="w",padx=14)
        ttk.Button(left,text="Refresh system status",command=self.refresh_health).pack(fill="x",padx=12,pady=12)
        tk.Label(left,text="QUICK ACTIONS",bg="#102c55",fg=CYAN,font=("Segoe UI",11,"bold")).pack(anchor="w",padx=14,pady=(12,8))
        for label,cmd in [("Open YouTube",lambda:self.open_url("https://www.youtube.com")),("Open Chrome",self.open_chrome),("Choose file to copy",self.copy_file),("Copy to USB",self.copy_to_usb),("Take screenshot",self.screenshot)]:
            ttk.Button(left,text=label,command=cmd).pack(fill="x",padx=12,pady=4)
        right=tk.Frame(body,bg="#f4f7fb"); right.pack(side="left",fill="both",expand=True)
        tk.Label(right,text="JARVIS COMMAND CENTER",bg="#f4f7fb",fg=BLUE,font=("Segoe UI",15,"bold")).pack(anchor="w",padx=16,pady=(14,4))
        self.log=tk.Text(right,height=20,wrap="word",font=("Segoe UI",10),bg="white",fg="#17243b",relief="flat")
        self.log.pack(fill="both",expand=True,padx=14,pady=8)
        row=tk.Frame(right,bg="#f4f7fb"); row.pack(fill="x",padx=14,pady=(0,8))
        self.command=tk.StringVar()
        ent=ttk.Entry(row,textvariable=self.command,font=("Segoe UI",11)); ent.pack(side="left",fill="x",expand=True,ipady=7)
        ent.bind("<Return>",lambda e:self.run_command())
        ttk.Button(row,text="Run command",command=self.run_command).pack(side="left",padx=6)
        ttk.Button(row,text="🎙 Voice",command=self.listen_voice).pack(side="left")
        tk.Label(right,text="ماؤس: کلک، ڈبل کلک، دائیں کلک، اوپر/نیچے/بائیں/دائیں | کی بورڈ: لکھو ...، انٹر، کاپی، پیسٹ، سب منتخب",bg="#f4f7fb",fg="#52657d",font=("Segoe UI",9)).pack(anchor="w",padx=16,pady=(0,8))
        tk.Label(right,text="مثال: یوٹیوب کھولو | گوگل پر موسم تلاش کرو | سسٹم رپورٹ | اسکرین شاٹ",bg="#f4f7fb",fg="#52657d",font=("Segoe UI",9)).pack(anchor="w",padx=16,pady=(0,12))
        self.status=tk.StringVar(value="Ready • Local desktop assistant")
        tk.Label(self,textvariable=self.status,bg=BLUE,fg="white",anchor="w",padx=12,pady=7).pack(fill="x")

    def log_line(self,text):
        self.log.insert("end",f"[{datetime.now():%H:%M:%S}] {text}\n")
        self.log.see("end")
    def say(self,text):
        self.log_line("JARVIS: "+text)
        if self.engine:
            threading.Thread(target=self._speak,args=(text,),daemon=True).start()
    def _speak(self,text):
        try:self.engine.say(text);self.engine.runAndWait()
        except Exception:pass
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

    def run_command(self):
        q=self.command.get().strip().lower()
        if not q:return
        self.log_line("YOU: "+q); self.command.set("")
        if self.desktop_control(q): return
        if any(x in q for x in ["youtube","یوٹیوب"]):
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
        else:self.say("میں نے آپ کی بات سنی، لیکن مکمل AI گفتگو والا ماڈل ابھی منسلک نہیں۔ آپ ماؤس، کی بورڈ یا دستیاب ڈیسک ٹاپ کمانڈ دے سکتے ہیں۔")

if __name__=="__main__":
    JarvisApp().mainloop()
