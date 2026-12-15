import json
import os
import threading
import time
import uuid
import webbrowser
from pathlib import Path
from urllib.parse import urlparse, unquote

import requests
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog

APP_NAME = "SHEHARYAR IDM — 59 KING Edition"
ROOT = Path.home() / "Downloads" / "SheharyarIDM"
ROOT.mkdir(parents=True, exist_ok=True)
STATE_FILE = Path.home() / ".sheharyar_idm.json"

class Download:
    def __init__(self, row):
        self.id = row.get("id", str(uuid.uuid4()))
        self.url = row.get("url", "")
        self.name = row.get("name", "download.bin")
        self.path = Path(row.get("path", ROOT / self.name))
        self.total = int(row.get("total", 0))
        self.done = int(row.get("done", 0))
        self.status = row.get("status", "Queued")
        self.speed = 0
        self.eta = "—"
        self.pause = threading.Event()
        self.cancel = threading.Event()
        self.thread = None

    def as_dict(self):
        return {"id": self.id, "url": self.url, "name": self.name,
                "path": str(self.path), "total": self.total,
                "done": self.done, "status": self.status}

class IDMApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_NAME)
        self.geometry("1120x690")
        self.minsize(850, 540)
        self.configure(bg="#071a38")
        self.items = []
        self.limit_kbps = 0
        self._load()
        self._style()
        self._build()
        self._refresh()
        self.after(500, self._tick)
        self.protocol("WM_DELETE_WINDOW", self._close)

    def _style(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure("Treeview", background="#f4f7fb", foreground="#17243b",
                    rowheight=29, fieldbackground="#f4f7fb", font=("Segoe UI", 10))
        s.configure("Treeview.Heading", background="#dce8f7", foreground="#102c55",
                    font=("Segoe UI", 10, "bold"))
        s.map("Treeview", background=[("selected", "#b7d8ff")])
        s.configure("TButton", font=("Segoe UI", 9, "bold"), padding=7)

    def _build(self):
        head = tk.Frame(self, bg="#082b60", height=78)
        head.pack(fill="x")
        tk.Label(head, text="♛  SHEHARYAR IDM", bg="#082b60", fg="white",
                 font=("Segoe UI", 21, "bold")).pack(side="left", padx=20, pady=12)
        tk.Label(head, text="59 KING EDITION  •  FAST  •  SECURE  •  POWERFUL",
                 bg="#082b60", fg="#8edcff", font=("Segoe UI", 9, "bold")).pack(side="left", padx=12)

        bar = tk.Frame(self, bg="#e8f0fa", padx=8, pady=8)
        bar.pack(fill="x")
        for label, cmd in [("＋ Add URL", self.add_url), ("▶ Resume", self.resume),
                           ("Ⅱ Pause", self.pause), ("■ Stop", self.stop),
                           ("✕ Delete", self.delete), ("⚙ Settings", self.settings),
                           ("📂 Open Folder", self.open_folder)]:
            ttk.Button(bar, text=label, command=cmd).pack(side="left", padx=3)

        body = tk.PanedWindow(self, bg="#071a38", sashwidth=5, orient="horizontal")
        body.pack(fill="both", expand=True, padx=10, pady=10)
        side = tk.Frame(body, bg="#102c55", width=180)
        body.add(side, minsize=150)
        tk.Label(side, text="DOWNLOADS", bg="#102c55", fg="#8edcff",
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=14, pady=(16,8))
        self.category = tk.StringVar(value="All Downloads")
        for name in ["All Downloads", "Unfinished", "Finished", "Video", "Music",
                     "Documents", "Compressed", "Programs"]:
            ttk.Radiobutton(side, text=name, value=name, variable=self.category,
                            command=self._refresh).pack(anchor="w", padx=12, pady=4)

        panel = tk.Frame(body, bg="#f4f7fb")
        body.add(panel)
        cols = ("name", "size", "status", "progress", "speed", "eta")
        self.table = ttk.Treeview(panel, columns=cols, show="headings", selectmode="browse")
        for col, title, width in [
            ("name","File name",250),("size","Size",90),("status","Status",105),
            ("progress","Progress",170),("speed","Speed",100),("eta","Time left",90)]:
            self.table.heading(col, text=title)
            self.table.column(col, width=width, anchor="w")
        self.table.pack(fill="both", expand=True, padx=8, pady=8)
        self.table.bind("<Double-1>", lambda e: self.open_selected())

        details = tk.Frame(panel, bg="#e5edf7", padx=10, pady=8)
        details.pack(fill="x", padx=8, pady=(0,8))
        self.detail = tk.StringVar(value="Select a download to view details.")
        tk.Label(details, textvariable=self.detail, bg="#e5edf7", fg="#17345d",
                 anchor="w", justify="left").pack(fill="x")
        self.statusbar = tk.Label(self, text="Ready  |  Multiple downloads  |  59 KING",
                                  bg="#082b60", fg="white", anchor="w", padx=12, pady=7)
        self.statusbar.pack(fill="x")
        self.table.bind("<<TreeviewSelect>>", self._details)

    def _load(self):
        try:
            rows = json.loads(STATE_FILE.read_text(encoding="utf-8"))
            self.items = [Download(x) for x in rows]
            for d in self.items:
                if d.status == "Downloading":
                    d.status = "Paused"
        except Exception:
            self.items = []

    def _save(self):
        try:
            STATE_FILE.write_text(json.dumps([d.as_dict() for d in self.items], indent=2),
                                  encoding="utf-8")
        except Exception:
            pass

    def _selected(self):
        sel = self.table.selection()
        if not sel: return None
        return next((d for d in self.items if d.id == sel[0]), None)

    def add_url(self):
        url = simpledialog.askstring("Add URL", "Paste a direct download URL:")
        if not url: return
        if not url.lower().startswith(("http://", "https://")):
            messagebox.showerror("Invalid URL", "Please enter a valid HTTP or HTTPS URL.")
            return
        name = unquote(os.path.basename(urlparse(url).path)) or "download.bin"
        name = simpledialog.askstring("File name", "Save as:", initialvalue=name) or name
        folder = filedialog.askdirectory(title="Choose download folder")
        if not folder: return
        d = Download({"url":url, "name":name, "path":str(Path(folder)/name)})
        self.items.append(d)
        self._save()
        self._refresh()
        self._start(d)

    def _start(self, d):
        if d.thread and d.thread.is_alive(): return
        d.pause.clear(); d.cancel.clear()
        d.status = "Downloading"
        d.thread = threading.Thread(target=self._worker, args=(d,), daemon=True)
        d.thread.start()
        self._refresh()

    def _worker(self, d):
        try:
            d.path.parent.mkdir(parents=True, exist_ok=True)
            while not d.cancel.is_set() and not d.pause.is_set():
                headers = {"Range": f"bytes={d.done}-"} if d.done else {}
                with requests.get(d.url, headers=headers, stream=True, timeout=(15,30)) as response:
                    if response.status_code not in (200, 206):
                        response.raise_for_status()
                    if d.done and response.status_code == 200:
                        d.done = 0
                    length = int(response.headers.get("Content-Length", "0") or 0)
                    d.total = (d.done + length) if response.status_code == 206 else length
                    mode = "ab" if d.done and response.status_code == 206 else "wb"
                    started = time.time()
                    last_bytes = d.done
                    with open(d.path, mode) as out:
                        for chunk in response.iter_content(128 * 1024):
                            if d.cancel.is_set() or d.pause.is_set(): break
                            if not chunk: continue
                            out.write(chunk); d.done += len(chunk)
                            elapsed = max(time.time()-started, .1)
                            d.speed = int((d.done-last_bytes)/elapsed)
                            if self.limit_kbps and d.speed > self.limit_kbps*1024:
                                time.sleep(min(.5, (d.speed/(self.limit_kbps*1024))*.08))
                    if d.cancel.is_set(): d.status="Stopped"; break
                    if d.pause.is_set(): d.status="Paused"; break
                    if d.total and d.done >= d.total:
                        d.status="Complete"; d.speed=0; break
                    if not d.total:
                        d.status="Complete"; break
            if d.pause.is_set() and not d.cancel.is_set(): d.status="Paused"
        except Exception as e:
            d.status = "Error: " + str(e)[:90]
        self.after(0, self._refresh)
        self.after(0, self._save)

    def pause(self):
        d=self._selected()
        if d and d.status=="Downloading":
            d.pause.set(); d.status="Pausing…"; self._refresh()

    def resume(self):
        d=self._selected()
        if d and d.status in ("Paused","Stopped") or (d and d.status.startswith("Error")):
            self._start(d)

    def stop(self):
        d=self._selected()
        if d:
            d.cancel.set(); d.pause.clear(); d.status="Stopping…"; self._refresh()

    def delete(self):
        d=self._selected()
        if not d: return
        if d.thread and d.thread.is_alive():
            messagebox.showinfo("Download active","Stop the download before deleting it."); return
        if messagebox.askyesno("Delete","Remove this download from the list?"):
            self.items.remove(d); self._save(); self._refresh()

    def settings(self):
        value=simpledialog.askinteger("Speed limit","Maximum speed in KB/s (0 = unlimited):",
                                      initialvalue=self.limit_kbps, minvalue=0)
        if value is not None: self.limit_kbps=value

    def open_folder(self):
        ROOT.mkdir(parents=True,exist_ok=True)
        os.startfile(ROOT) if os.name=="nt" else webbrowser.open(ROOT.as_uri())

    def open_selected(self):
        d=self._selected()
        if d and d.path.exists():
            os.startfile(d.path) if os.name=="nt" else webbrowser.open(d.path.as_uri())

    def _details(self, _=None):
        d=self._selected()
        if d:
            pct=(100*d.done/d.total) if d.total else 0
            self.detail.set(f"URL: {d.url}    |    Saved: {d.path}    |    "
                            f"Downloaded: {d.done:,} / {d.total:,} bytes ({pct:.1f}%)")

    def _refresh(self):
        if not hasattr(self,"table"): return
        for row in self.table.get_children(): self.table.delete(row)
        cat=self.category.get()
        for d in self.items:
            done=d.status=="Complete"
            if cat=="Finished" and not done: continue
            if cat=="Unfinished" and done: continue
            if cat not in ("All Downloads","Finished","Unfinished"):
                ext=Path(d.name).suffix.lower()
                groups={"Video":(".mp4",".mkv",".webm",".mov"),"Music":(".mp3",".wav",".m4a"),
                        "Documents":(".pdf",".doc",".docx",".txt"),"Compressed":(".zip",".rar",".7z"),
                        "Programs":(".exe",".msi",".apk")}
                if ext not in groups.get(cat,()): continue
            size=f"{d.total/1048576:.1f} MB" if d.total else "Unknown"
            progress=f"{(100*d.done/d.total):.1f}%" if d.total else f"{d.done/1048576:.1f} MB"
            speed=f"{d.speed/1024:.1f} KB/s" if d.status=="Downloading" else "—"
            self.table.insert("", "end", iid=d.id, values=(d.name,size,d.status,progress,speed,d.eta))
        self._save()
        self.statusbar.config(text=f"{len(self.items)} downloads  |  Speed limit: {self.limit_kbps or 'Unlimited'} KB/s  |  59 KING")

    def _tick(self):
        if self.winfo_exists():
            self._refresh()
            self.after(1000,self._tick)

    def _close(self):
        self._save()
        for d in self.items:
            if d.thread and d.thread.is_alive(): d.pause.set()
        self.destroy()

if __name__ == "__main__":
    IDMApp().mainloop()
