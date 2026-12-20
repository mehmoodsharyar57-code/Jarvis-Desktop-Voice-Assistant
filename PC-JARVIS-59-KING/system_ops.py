from __future__ import annotations
import os, sys, socket, subprocess, platform, webbrowser, shutil
from pathlib import Path

class SystemOps:
    def __init__(self, emit): self.emit=emit

    def launch_app(self, target):
        name=target.strip().strip('"')
        aliases={"chrome":"chrome","google chrome":"chrome","edge":"msedge","microsoft edge":"msedge",
                 "calculator":"calc","notepad":"notepad","task manager":"taskmgr","file explorer":"explorer",
                 "explorer":"explorer","settings":"ms-settings:","paint":"mspaint","command prompt":"cmd",
                 "powershell":"powershell","control panel":"control"}
        try:
            cmd=aliases.get(name.lower())
            if os.name=="nt":
                if cmd and cmd.startswith("ms-settings:"): os.startfile(cmd)
                elif cmd: subprocess.Popen([cmd],shell=False)
                else:
                    candidate=Path(name)
                    if candidate.exists(): os.startfile(str(candidate))
                    else:
                        roots=[Path(os.getenv("APPDATA",""))/"Microsoft/Windows/Start Menu/Programs",
                               Path(os.getenv("PROGRAMDATA",""))/"Microsoft/Windows/Start Menu/Programs"]
                        shortcut=None
                        for root in roots:
                            if root.exists():
                                shortcut=next((x for x in root.rglob("*.lnk") if x.stem.lower()==name.lower()),None)
                                if shortcut: break
                        if shortcut: os.startfile(str(shortcut))
                        elif shutil.which(name): subprocess.Popen([shutil.which(name)],shell=False)
                        else: return f"ایپ نہیں ملی: {name}۔ اس کا درست نام یا فائل پاتھ دیں۔"
            elif sys.platform=="darwin": subprocess.Popen(["open","-a",cmd or name])
            else: subprocess.Popen([cmd or name])
            return f"پروگرام کھول رہا ہوں: {name}"
        except Exception as exc: return f"پروگرام نہیں کھل سکا: {exc}"

    def set_wifi(self, enabled):
        if os.name!="nt": return "Wi-Fi toggle currently supports Windows only."
        state="enabled" if enabled else "disabled"
        try:
            p=subprocess.run(["netsh","interface","set","interface","name=Wi-Fi",f"admin={state}"],
                             capture_output=True,text=True,timeout=10)
            return p.stdout.strip() or p.stderr.strip() or ("Wi-Fi آن کر دیا گیا۔" if enabled else "Wi-Fi بند کر دیا گیا۔")
        except Exception as exc: return f"Wi-Fi تبدیل نہیں ہو سکا: {exc}"

    def window_action(self, action):
        try:
            import pyautogui
            pyautogui.FAILSAFE=True
            if action=="left": pyautogui.hotkey("win","left")
            elif action=="right": pyautogui.hotkey("win","right")
            elif action=="desktop": pyautogui.hotkey("win","d")
            return "ونڈو کمانڈ مکمل ہو گئی۔"
        except Exception as exc: return f"ونڈو مینجمنٹ دستیاب نہیں: {exc}"

    def open_url(self,url):
        webbrowser.open(url,new=2)
        return "ویب سائٹ کھول رہا ہوں۔"

    def system_health(self):
        lines=[f"OS: {platform.platform()}",f"Computer: {platform.node()}",f"Python: {platform.python_version()}"]
        try:
            import psutil
            lines += [f"CPU: {psutil.cpu_percent(interval=0.4)}%",f"RAM: {psutil.virtual_memory().percent}%",f"Disk: {psutil.disk_usage(str(Path.home().anchor or '/')).percent}%"]
        except Exception: lines.append("CPU/RAM details require psutil.")
        result="SYSTEM HEALTH\n"+"\n".join(lines)
        self.emit("log",result)
        return result

    def network_status(self):
        try: ip=socket.gethostbyname(socket.gethostname())
        except Exception: ip="unknown"
        try:
            s=socket.create_connection(("1.1.1.1",53),timeout=2); s.close(); internet="Connected"
        except OSError: internet="Offline / no internet"
        result=f"NETWORK STATUS\nInternet: {internet}\nLocal IP: {ip}"
        self.emit("log",result)
        return result

    def battery_status(self):
        try:
            import psutil
            b=psutil.sensors_battery()
            return "Battery information unavailable." if b is None else f"Battery: {b.percent}% | Charging: {b.power_plugged}"
        except Exception: return "Battery status needs psutil and a supported battery device."

    def wifi_status(self):
        if os.name!="nt": return "Wi-Fi listing is currently supported on Windows."
        try:
            p=subprocess.run(["netsh","wlan","show","interfaces"],capture_output=True,text=True,timeout=8)
            return p.stdout.strip() or p.stderr.strip() or "Wi-Fi status unavailable."
        except Exception as exc: return str(exc)

    def screenshot(self):
        try:
            import pyautogui
            from datetime import datetime
            path=Path.home()/"Pictures"/"JarvisScreenshots"
            path.mkdir(parents=True,exist_ok=True)
            file=path/f"screen-{datetime.now():%Y%m%d-%H%M%S}.png"
            pyautogui.screenshot().save(file)
            return "Screenshot saved: "+str(file)
        except Exception as exc: return "Screenshot failed: "+str(exc)
