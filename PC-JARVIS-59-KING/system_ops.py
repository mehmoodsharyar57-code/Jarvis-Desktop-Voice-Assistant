from __future__ import annotations
import os, sys, socket, subprocess, platform, webbrowser
from pathlib import Path

class SystemOps:
    def __init__(self, emit): self.emit=emit

    def launch_app(self, target):
        name=target.strip().strip('"')
        aliases={"chrome":"chrome","google chrome":"chrome","edge":"msedge","microsoft edge":"msedge",
                 "calculator":"calc","notepad":"notepad","task manager":"taskmgr","file explorer":"explorer",
                 "explorer":"explorer","settings":"ms-settings:","paint":"mspaint","command prompt":"cmd"}
        cmd=aliases.get(name.lower(),name)
        try:
            if os.name=="nt":
                if cmd.startswith("ms-settings:"): os.startfile(cmd)
                else: subprocess.Popen(cmd,shell=True)
            elif sys.platform=="darwin": subprocess.Popen(["open","-a",cmd])
            else: subprocess.Popen([cmd])
            return f"پروگرام کھول رہا ہوں: {name}"
        except Exception as exc: return f"پروگرام نہیں کھل سکا: {exc}"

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
