"""Additive autonomous tools for SHEHARYAR JARVIS AI — 59 KING Edition.
Destructive actions are explicit, camera access requires consent, and updates are
review-first. Optional Windows/desktop packages are imported only when needed.
"""
from __future__ import annotations
import hashlib, json, os, shutil, subprocess, sys, time, zipfile, threading
from datetime import datetime
from pathlib import Path
from urllib.request import Request, urlopen

APP_DIR = Path(os.getenv("APPDATA", str(Path.home()))) / "SheharyarJarvis"
APP_DIR.mkdir(parents=True, exist_ok=True)


class AutonomySuite:
    def __init__(self, app=None, project_root=None):
        self.app = app
        self.project_root = Path(project_root or Path(__file__).resolve().parent.parent)
        self.profile = APP_DIR / "autonomy"
        self.profile.mkdir(parents=True, exist_ok=True)
        self.theme_file = self.profile / "appearance.json"
        self.backup_dir = self.profile / "backups"
        self.backup_dir.mkdir(exist_ok=True)
        self._backup_stop=threading.Event()
        self._backup_thread=None

    # ---------- Windows / whole-PC controls ----------
    def _gui(self):
        try:
            import pyautogui
            pyautogui.FAILSAFE = True
            return pyautogui
        except Exception as exc:
            raise RuntimeError("PC control کے لیے pyautogui انسٹال ہونا ضروری ہے۔") from exc

    def type_computer_text(self, text):
        self._gui().write(str(text), interval=0.015)
        return True

    def keyboard_shortcut(self, *keys):
        if not keys: raise ValueError("کم از کم ایک کی بورڈ key دیں۔")
        self._gui().hotkey(*[str(k).lower() for k in keys])
        return True

    def mouse_click(self, x=None, y=None, button="left", clicks=1):
        gui = self._gui()
        if x is None or y is None: gui.click(button=button, clicks=max(1,min(int(clicks),3)))
        else: gui.click(int(x), int(y), button=button, clicks=max(1,min(int(clicks),3)))
        return True

    def mouse_scroll(self, amount):
        self._gui().scroll(max(-20,min(int(amount),20)))
        return True

    def running_programs(self):
        try:
            import psutil
            rows=[]
            for p in psutil.process_iter(["pid","name","status"]):
                try: rows.append(p.info)
                except (psutil.NoSuchProcess, psutil.AccessDenied): pass
            return sorted(rows,key=lambda x:(x.get("name") or "").casefold())
        except Exception as exc:
            raise RuntimeError("چلتے پروگراموں کی فہرست کے لیے psutil درکار ہے۔") from exc

    def open_windows_settings(self, page="home"):
        if os.name != "nt": raise RuntimeError("یہ کمانڈ Windows کے لیے ہے۔")
        allowed={"home","display","sound","network","bluetooth","windowsupdate","privacy","apps","about","wifi"}
        key=str(page).casefold()
        if key not in allowed: raise ValueError("یہ Windows Settings صفحہ منظور شدہ فہرست میں نہیں۔")
        uri="ms-settings:" + ("" if key=="home" else key)
        os.startfile(uri)
        return uri

    def copy_file(self, source, destination):
        src=Path(source).expanduser()
        dst=Path(destination).expanduser()
        if not src.is_file(): raise FileNotFoundError(str(src))
        dst.parent.mkdir(parents=True,exist_ok=True)
        if dst.exists(): raise FileExistsError("منزل پر فائل پہلے سے موجود ہے؛ اسے خودکار overwrite نہیں کیا۔")
        shutil.copy2(src,dst)
        return str(dst)

    def move_file(self, source, destination):
        src=Path(source).expanduser()
        dst=Path(destination).expanduser()
        if not src.exists(): raise FileNotFoundError(str(src))
        if dst.exists(): raise FileExistsError("منزل پہلے سے موجود ہے؛ خودکار overwrite نہیں کیا۔")
        dst.parent.mkdir(parents=True,exist_ok=True)
        return str(shutil.move(str(src),str(dst)))

    def read_screen_ocr(self):
        try:
            import pytesseract
            image=self._gui().screenshot()
            return pytesseract.image_to_string(image)
        except Exception as exc:
            raise RuntimeError("OCR کے لیے pytesseract اور Windows Tesseract OCR انسٹال/کنفیگر کریں۔") from exc

    # ---------- Local AI / offline ----------
    def ollama_chat(self, prompt, model="llama3.2", base_url="http://127.0.0.1:11434"):
        payload=json.dumps({"model":str(model),"messages":[{"role":"user","content":str(prompt)}],"stream":False}).encode()
        req=Request(base_url.rstrip("/")+"/api/chat",data=payload,headers={"Content-Type":"application/json"})
        try:
            with urlopen(req,timeout=90) as response: data=json.loads(response.read().decode("utf-8"))
            return data.get("message",{}).get("content","")
        except Exception as exc:
            raise RuntimeError("مقامی Ollama AI دستیاب نہیں؛ پہلے Ollama اور منتخب ماڈل انسٹال/چلائیں۔") from exc

    # ---------- Appearance customization ----------
    def appearance(self):
        try: return json.loads(self.theme_file.read_text(encoding="utf-8"))
        except Exception: return {"theme":"59 KING","logo":"","animation":"default","custom":{}}

    def set_appearance(self, theme=None, logo=None, animation=None, custom=None):
        data=self.appearance()
        if theme is not None: data["theme"]=str(theme)
        if logo is not None:
            p=Path(logo).expanduser()
            if not p.is_file(): raise FileNotFoundError(str(p))
            data["logo"]=str(p.resolve())
        if animation is not None: data["animation"]=str(animation)
        if custom is not None:
            if not isinstance(custom,dict): raise ValueError("Custom appearance JSON object ہونا چاہیے۔")
            data["custom"].update(custom)
        tmp=self.theme_file.with_suffix(".tmp")
        tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf-8")
        tmp.replace(self.theme_file)
        return data

    # ---------- Backups / verified rollback ----------
    def _hash(self,path):
        h=hashlib.sha256()
        with Path(path).open("rb") as stream:
            for chunk in iter(lambda:stream.read(1024*1024),b""): h.update(chunk)
        return h.hexdigest()

    def full_backup(self, sources, label="manual"):
        if not sources: raise ValueError("بیک اپ کے لیے کم از کم ایک فولڈر/فائل منتخب کریں۔")
        stamp=datetime.now().strftime("%Y%m%d_%H%M%S")
        target=self.backup_dir/(f"{label}_{stamp}.zip")
        manifest={}
        with zipfile.ZipFile(target,"w",zipfile.ZIP_DEFLATED) as archive:
            for item in sources:
                p=Path(item).expanduser()
                if not p.exists(): continue
                files=[p] if p.is_file() else [x for x in p.rglob("*") if x.is_file()]
                for file in files:
                    try:
                        arc=str(Path(p.name)/file.relative_to(p)) if p.is_dir() else p.name
                        archive.write(file,arc)
                        manifest[arc]=self._hash(file)
                    except (OSError,PermissionError): continue
            archive.writestr("59KING_BACKUP_MANIFEST.json",json.dumps(manifest,indent=2))
        return {"path":str(target),"files":len(manifest),"verified":self.verify_backup(target)}

    def verify_backup(self, archive_path):
        path=Path(archive_path).expanduser()
        with zipfile.ZipFile(path,"r") as z:
            manifest=json.loads(z.read("59KING_BACKUP_MANIFEST.json").decode("utf-8"))
            for name,digest in manifest.items():
                if hashlib.sha256(z.read(name)).hexdigest()!=digest: return False
        return True

    def verified_rollback(self, archive_path, destination, approved=False):
        if not approved: raise PermissionError("Rollback سے پہلے صارف کی واضح اجازت درکار ہے۔")
        archive=Path(archive_path).expanduser()
        if not self.verify_backup(archive): raise ValueError("بیک اپ verification ناکام؛ restore روک دیا گیا۔")
        dest=Path(destination).expanduser()
        dest.mkdir(parents=True,exist_ok=True)
        with zipfile.ZipFile(archive,"r") as z:
            for name in z.namelist():
                if name=="59KING_BACKUP_MANIFEST.json": continue
                target=(dest/name).resolve()
                if dest.resolve() not in target.parents and target!=dest.resolve():
                    raise ValueError("غیر محفوظ archive path روکا گیا۔")
                if target.exists(): raise FileExistsError(f"Rollback فائل پہلے سے موجود ہے: {target}")
            z.extractall(dest)
        return {"restored_to":str(dest),"verified":True}

    def camera_backup(self, output_file, approved=False, camera_index=0):
        if not approved: raise PermissionError("کیمرہ چلانے سے پہلے واضح اجازت ضروری ہے۔")
        try: import cv2
        except Exception as exc: raise RuntimeError("Camera backup کے لیے opencv-python درکار ہے۔") from exc
        camera=cv2.VideoCapture(int(camera_index))
        try:
            if not camera.isOpened(): raise RuntimeError("کیمرہ دستیاب نہیں۔")
            ok,frame=camera.read()
            if not ok: raise RuntimeError("کیمرے سے تصویر نہیں ملی۔")
            path=Path(output_file).expanduser(); path.parent.mkdir(parents=True,exist_ok=True)
            if not cv2.imwrite(str(path),frame): raise RuntimeError("کیمرہ بیک اپ محفوظ نہیں ہو سکا۔")
            return str(path)
        finally: camera.release()

    # ---------- Scheduled backup ----------
    def schedule_backup(self, sources, seconds, label="scheduled"):
        seconds=max(60,min(int(seconds),365*24*3600))
        tasks=self.profile/"backup_schedule.json"
        try: rows=json.loads(tasks.read_text(encoding="utf-8"))
        except Exception: rows=[]
        row={"id":str(int(time.time()*1000)),"sources":[str(x) for x in sources],
             "due":time.time()+seconds,"label":str(label)}
        rows.append(row)
        tasks.write_text(json.dumps(rows,indent=2),encoding="utf-8")
        return row

    def start_backup_scheduler(self, notify=None):
        if self._backup_thread and self._backup_thread.is_alive(): return
        def worker():
            schedule=self.profile/"backup_schedule.json"
            while not self._backup_stop.wait(15):
                try: rows=json.loads(schedule.read_text(encoding="utf-8")) if schedule.exists() else []
                except Exception: rows=[]
                changed=False
                for row in rows:
                    if not row.get("done") and float(row.get("due",0))<=time.time():
                        try:
                            result=self.full_backup(row.get("sources",[]),row.get("label","scheduled"))
                            row["done"]=True; row["result"]=result; changed=True
                            if notify: notify("مقررہ بیک اپ مکمل: "+str(result.get("path")))
                        except Exception as exc:
                            row["error"]=str(exc); row["done"]=True; changed=True
                            if notify: notify("مقررہ بیک اپ ناکام: "+str(exc))
                if changed:
                    try: schedule.write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding="utf-8")
                    except OSError: pass
        self._backup_thread=threading.Thread(target=worker,daemon=True,name="JarvisBackupScheduler")
        self._backup_thread.start()

    def stop(self):
        self._backup_stop.set()

    # ---------- App packaging helpers ----------
    def build_windows_exe(self, entry_script, approved=False):
        if not approved: raise PermissionError("EXE build شروع کرنے کے لیے واضح اجازت درکار ہے۔")
        script=Path(entry_script).expanduser()
        if not script.is_file(): raise FileNotFoundError(str(script))
        subprocess.run([sys.executable,"-m","PyInstaller","--noconfirm","--clean","--windowed","--name","SHEHARYAR-JARVIS-59-KING",str(script)],cwd=str(self.project_root),check=True)
        return str(self.project_root/"dist"/"SHEHARYAR-JARVIS-59-KING")

    def build_portable_zip(self, source_dir, output_zip, approved=False):
        if not approved: raise PermissionError("Portable ZIP بنانے کے لیے واضح اجازت درکار ہے۔")
        source=Path(source_dir).expanduser()
        if not source.is_dir(): raise NotADirectoryError(str(source))
        output=Path(output_zip).expanduser(); output.parent.mkdir(parents=True,exist_ok=True)
        with zipfile.ZipFile(output,"w",zipfile.ZIP_DEFLATED) as z:
            for p in source.rglob("*"):
                if p.is_file(): z.write(p,p.relative_to(source))
        return str(output)

    # ---------- Self-development request pipeline ----------
    def prepare_self_development(self, request):
        request=str(request).strip()
        if not request: raise ValueError("فیچر کی درخواست خالی ہے۔")
        inventory=[]
        for p in (self.project_root/"Jarvis").glob("*.py"):
            try: inventory.append({"file":str(p.relative_to(self.project_root)),"bytes":p.stat().st_size})
            except OSError: pass
        path=self.profile/("upgrade_request_"+datetime.now().strftime("%Y%m%d_%H%M%S")+".json")
        data={"request":request,"created":datetime.now().isoformat(),"inventory":inventory,
              "rules":["پرانے فیچرز حذف نہ ہوں","کم سے کم تبدیلی","پہلے بیک اپ","خودکار ٹیسٹ","صارف کی منظوری کے بغیر کوڈ نافذ نہ ہو","ناکامی پر rollback"]}
        path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf-8")
        return {"request_file":str(path),"modules":len(inventory),"next":"AI implementation plan, review, tests and user-approved apply"}
