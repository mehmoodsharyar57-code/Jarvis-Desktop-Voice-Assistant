from __future__ import annotations
import os, sys, json, time, shutil, socket, hashlib, zipfile, subprocess, platform, threading, urllib.parse, urllib.request
from pathlib import Path
from datetime import datetime
from system_ops import SystemOps

APP_DIR = Path(os.getenv("APPDATA", str(Path.home()))) / "SheharyarJarvis59"
APP_DIR.mkdir(parents=True, exist_ok=True)
SETTINGS = APP_DIR / "settings.json"
HISTORY = APP_DIR / "command_history.json"

class JarvisEngine:
    def __init__(self, emit):
        self.emit = emit
        self.ops = SystemOps(emit)
        self.pending = None
        self._voice_stop = False
        self.settings = {"provider":"OpenAI-compatible","model":"","base_url":"https://api.openai.com/v1","api_key":"","voice_language":"en-US","offline_mode":False}
        try: self.settings.update(json.loads(SETTINGS.read_text(encoding="utf-8")))
        except Exception:
            backup=SETTINGS.with_suffix(".json.bak")
            try:
                if backup.exists(): self.settings.update(json.loads(backup.read_text(encoding="utf-8")))
            except Exception: pass

    def say(self, text):
        self.emit("log", "JARVIS: " + text)
        try:
            import pyttsx3
            engine=pyttsx3.init()
            engine.say(text); engine.runAndWait(); engine.stop()
        except Exception: pass

    def _history(self, command, result):
        try:
            rows=json.loads(HISTORY.read_text(encoding="utf-8")) if HISTORY.exists() else []
            rows.append({"time":datetime.now().isoformat(timespec="seconds"),"command":command,"result":result})
            HISTORY.write_text(json.dumps(rows[-500:],ensure_ascii=False,indent=2),encoding="utf-8")
        except Exception: pass

    def command_history(self):
        try:
            return [f'{r.get("time","")} | {r.get("command","")} → {r.get("result","")}' for r in json.loads(HISTORY.read_text(encoding="utf-8"))]
        except Exception: return []

    def get_settings(self): return dict(self.settings)
    def save_settings(self, values):
        self.settings.update(values)
        SETTINGS.write_text(json.dumps(self.settings,ensure_ascii=False,indent=2),encoding="utf-8")

    def handle(self, command):
        q=command.strip(); low=q.lower()
        if not q: return
        try:
            if any(x in low for x in ["system health","system status","سسٹم کی صحت","سسٹم اسٹیٹس"]):
                result=self.system_health()
            elif any(x in low for x in ["network status","internet status","نیٹ ورک اسٹیٹس","انٹرنیٹ"]):
                result=self.network_status()
            elif any(x in low for x in ["battery","power status","بیٹری","پاور"]):
                result=self.ops.battery_status()
            elif any(x in low for x in ["wifi status","wifi networks","وائی فائی","وائی فائی نیٹ ورک"]):
                result=self.ops.wifi_status()
            elif low in ["wifi off","turn wifi off","وائی فائی بند کرو"]:
                self.pending=lambda:self._finish_permission(self.ops.set_wifi(False))
                self.emit("confirm","کیا آپ JARVIS کو Wi-Fi بند کرنے کی اجازت دیتے ہیں؟")
                result="Wi-Fi بند کرنے کے لیے اجازت درکار ہے۔"
            elif low in ["wifi on","turn wifi on","وائی فائی آن کرو"]:
                self.pending=lambda:self._finish_permission(self.ops.set_wifi(True))
                self.emit("confirm","کیا آپ JARVIS کو Wi-Fi آن کرنے کی اجازت دیتے ہیں؟")
                result="Wi-Fi آن کرنے کے لیے اجازت درکار ہے۔"
            elif low in ["snap left","window left","ونڈو بائیں"]:
                result=self.ops.window_action("left")
            elif low in ["snap right","window right","ونڈو دائیں"]:
                result=self.ops.window_action("right")
            elif low in ["minimize all","show desktop","تمام ونڈوز چھوٹی کرو"]:
                result=self.ops.window_action("desktop")
            elif any(x in low for x in ["open task manager","task manager","ٹاسک مینیجر"]):
                result=self.ops.launch_app("taskmgr")
            elif any(x in low for x in ["open calculator","calculator","کیلکولیٹر"]):
                result=self.ops.launch_app("calc")
            elif any(x in low for x in ["open notepad","notepad","نوٹ پیڈ"]):
                result=self.ops.launch_app("notepad")
            elif any(x in low for x in ["screenshot","screen shot","اسکرین شاٹ"]):
                result=self.ops.screenshot()
            elif low.startswith(("open ","launch ","start ","کھولو ","چلاؤ ")):
                target=q.split(" ",1)[1].strip()
                result=self.open_target(target)
            elif low.startswith(("search web ","google ","ویب پر تلاش ")):
                target=q.split(" ",2)[-1]
                result=self.ops.open_url("https://www.google.com/search?q="+urllib.parse.quote(target))
            elif any(x in low for x in ["backup folder","بیک اپ بناؤ"]):
                self.say("بیک اپ کے لیے ایپ کے Smart Backup بٹن سے فولڈر منتخب کریں۔")
                result="Backup selection required."
            elif any(x in low for x in ["self development","self update","اپ ڈیٹ خود","خود کو اپ گریڈ"]):
                result="Self-development is review-first: inspect update, back up, show diff, request approval; no silent self-modification."
            else:
                result=self.ask_ai(q)
            self._history(q,str(result))
            if result: self.say(str(result))
        except Exception as exc:
            self._history(q,"ERROR: "+str(exc))
            self.say("اس حکم پر عمل نہیں ہو سکا: "+str(exc))

    def open_target(self, target):
        p=Path(os.path.expandvars(os.path.expanduser(target.strip('" '))))
        if p.exists(): return self.open_path(str(p))
        if Path(target).name == target:
            roots=[Path.home()/"Desktop",Path.home()/"Documents",Path.home()/"Downloads"]
            for root in roots:
                if root.exists():
                    try:
                        match=next(root.rglob(target),None)
                        if match and match.is_file(): return self.open_path(str(match))
                    except (OSError,PermissionError): pass
        return self.ops.launch_app(target)

    def _finish_permission(self, result):
        self.emit("log",str(result))
        self.say(str(result))

    def open_path(self, path):
        p=Path(path)
        if not p.exists(): return self.say("یہ فائل یا فولڈر نہیں ملا: "+str(path))
        if os.name=="nt": os.startfile(str(p))
        elif sys.platform=="darwin": subprocess.Popen(["open",str(p)])
        else: subprocess.Popen(["xdg-open",str(p)])
        return "فائل کھول رہا ہوں: "+p.name

    def listen_once(self):
        try:
            import speech_recognition as sr
            r=sr.Recognizer()
            with sr.Microphone() as source:
                self.emit("status","● LISTENING")
                self.say("میں سن رہا ہوں۔")
                r.adjust_for_ambient_noise(source,duration=0.4)
                audio=r.listen(source,timeout=6,phrase_time_limit=12)
            lang=self.settings.get("voice_language") or "en-US"
            try: text=r.recognize_google(audio,language=lang)
            except Exception: text=r.recognize_google(audio)
            self.emit("log","Voice: "+text)
            self.handle(text)
        except Exception as exc:
            self.say("وائس ان پٹ دستیاب نہیں۔ مائیکروفون اور آڈیو ڈرائیور چیک کریں۔ "+str(exc))
        finally: self.emit("status","● READY")

    def system_health(self):
        result=self.ops.system_health()
        self.emit("log",result)
        return result

    def network_status(self):
        result=self.ops.network_status()
        self.emit("log",result)
        return result

    def find_duplicates(self, folder):
        self.say("ڈپلیکیٹ فائلیں تلاش کر رہا ہوں۔")
        groups={}; count=0
        for root,_,files in os.walk(folder):
            for name in files:
                path=Path(root)/name
                try:
                    if path.stat().st_size==0: continue
                    h=hashlib.sha256()
                    with path.open("rb") as f:
                        for chunk in iter(lambda:f.read(1024*1024),b""): h.update(chunk)
                    groups.setdefault((path.stat().st_size,h.hexdigest()),[]).append(str(path)); count+=1
                except (OSError,PermissionError): pass
        duplicates=[paths for paths in groups.values() if len(paths)>1]
        self.emit("log",f"Scan complete: {count} files checked; {sum(len(x)-1 for x in duplicates)} duplicate copies in {len(duplicates)} groups. Nothing was deleted.")
        return "ڈپلیکیٹ فائلوں کی تلاش مکمل۔ کوئی فائل حذف نہیں کی گئی۔"

    def backup_folder(self, folder, destination):
        src=Path(folder); dest=Path(destination)
        stamp=datetime.now().strftime("%Y%m%d-%H%M%S")
        archive=dest/f"JarvisBackup-{src.name}-{stamp}.zip"
        with zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED) as z:
            for item in src.rglob("*"):
                if item.is_file():
                    try: z.write(item,item.relative_to(src.parent))
                    except OSError: pass
        self.say("بیک اپ مکمل ہو گیا: "+str(archive))
        return str(archive)

    def ask_ai(self, prompt):
        if self.settings.get("offline_mode"): return "آف لائن موڈ فعال ہے۔ اس حکم کے لیے مقامی کمانڈ دستیاب نہیں۔"
        key=self.settings.get("api_key","")
        if not key: return "یہ حکم سمجھنے کے لیے AI کنکشن درکار ہے۔ Settings میں اپنا provider اور key درج کریں۔ مقامی PC کمانڈز بغیر key کے بھی چلتی ہیں۔"
        provider=self.settings.get("provider","OpenAI-compatible").lower()
        base=self.settings.get("base_url","").rstrip("/")
        model=self.settings.get("model","")
        if not model: return "Settings میں AI model مکمل کریں۔"
        system="You are a PC assistant. Never claim a local action was completed unless a local tool actually completed it. Do not execute destructive actions; request explicit user confirmation."
        if "gemini" in provider:
            base=base or "https://generativelanguage.googleapis.com/v1beta"
            url=f"{base}/models/{urllib.parse.quote(model)}:generateContent?key={urllib.parse.quote(key)}"
            payload=json.dumps({"systemInstruction":{"parts":[{"text":system}]},"contents":[{"role":"user","parts":[{"text":prompt}]}]}).encode()
            req=urllib.request.Request(url,data=payload,headers={"Content-Type":"application/json"})
            with urllib.request.urlopen(req,timeout=30) as response: data=json.loads(response.read().decode())
            return data["candidates"][0]["content"]["parts"][0]["text"]
        base=base or "https://api.openai.com/v1"
        payload=json.dumps({"model":model,"messages":[{"role":"system","content":system},{"role":"user","content":prompt}]}).encode()
        req=urllib.request.Request(base+"/chat/completions",data=payload,headers={"Authorization":"Bearer "+key,"Content-Type":"application/json"})
        with urllib.request.urlopen(req,timeout=30) as response: data=json.loads(response.read().decode())
        return data["choices"][0]["message"]["content"]

    def confirm_pending(self):
        if self.pending: self.pending()
        self.pending=None
    def cancel_pending(self): self.pending=None
    def close(self): pass
