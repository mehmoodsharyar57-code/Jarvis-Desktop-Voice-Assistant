"""59 KING Anything App / Plugin Hub.

Connect local EXE apps, websites, and generic REST API endpoints.
API keys are intentionally kept in memory only and are not written to disk.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import threading
import urllib.request
import urllib.error
import webbrowser
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox, filedialog


class PluginHubWindow:
    def __init__(self, app):
        self.app = app
        self.win = tk.Toplevel(app)
        self.win.title("59 KING — Anything App / Plugin Hub")
        self.win.geometry("760x620")
        self.win.minsize(650, 500)
        self.win.configure(bg="#08070a")
        self.catalog_path = Path(os.getenv("APPDATA", str(Path.home()))) / "SheharyarJarvis" / "plugins_hub.json"
        self.catalog_path.parent.mkdir(parents=True, exist_ok=True)
        self.items = self._load()
        self.api_secrets = {}
        self._build()
        self.refresh()

    def _load(self):
        try:
            data = json.loads(self.catalog_path.read_text(encoding="utf-8"))
            return data if isinstance(data, list) else []
        except (OSError, ValueError):
            return []

    def _save(self):
        # Never persist API keys or secret headers.
        safe = [{k: item.get(k) for k in ("name", "kind", "target", "method", "enabled")}
                if isinstance(item, dict) else {} for item in self.items]
        self.catalog_path.write_text(json.dumps(safe, ensure_ascii=False, indent=2), encoding="utf-8")

    def _build(self):
        gold = "#f3d58d"
        tk.Label(self.win, text="♛ 59 KING — ANYTHING APP / PLUGIN HUB",
                 bg="#08070a", fg=gold, font=("Segoe UI", 17, "bold")).pack(pady=(14, 4))
        tk.Label(self.win, text="Connect apps • websites • REST APIs • manage your connections",
                 bg="#08070a", fg="#c7b9a3", font=("Segoe UI", 9)).pack(pady=(0, 12))

        form = tk.LabelFrame(self.win, text="ADD ANY APP OR PLUGIN", bg="#100b0e", fg=gold,
                             padx=10, pady=8)
        form.pack(fill="x", padx=14, pady=6)
        self.name = tk.StringVar()
        self.kind = tk.StringVar(value="App (EXE)")
        self.target = tk.StringVar()
        self.method = tk.StringVar(value="GET")
        self.key = tk.StringVar()
        tk.Label(form, text="Name", bg="#100b0e", fg="#eee2cf").grid(row=0, column=0, sticky="w")
        ttk.Entry(form, textvariable=self.name).grid(row=0, column=1, sticky="ew", padx=6, pady=4)
        tk.Label(form, text="Type", bg="#100b0e", fg="#eee2cf").grid(row=0, column=2, sticky="w")
        ttk.Combobox(form, textvariable=self.kind, state="readonly",
                     values=["App (EXE)", "Website", "REST API"]).grid(row=0, column=3, sticky="ew", padx=6, pady=4)
        tk.Label(form, text="Path / URL / API endpoint", bg="#100b0e", fg="#eee2cf").grid(row=1, column=0, sticky="w")
        ttk.Entry(form, textvariable=self.target).grid(row=1, column=1, columnspan=3, sticky="ew", padx=6, pady=4)
        tk.Label(form, text="API method", bg="#100b0e", fg="#eee2cf").grid(row=2, column=0, sticky="w")
        ttk.Combobox(form, textvariable=self.method, state="readonly",
                     values=["GET", "POST"]).grid(row=2, column=1, sticky="ew", padx=6, pady=4)
        tk.Label(form, text="API key (optional; memory only)", bg="#100b0e", fg="#eee2cf").grid(row=2, column=2, sticky="w")
        ttk.Entry(form, textvariable=self.key, show="•").grid(row=2, column=3, sticky="ew", padx=6, pady=4)
        form.grid_columnconfigure(1, weight=1)
        form.grid_columnconfigure(3, weight=1)

        controls = tk.Frame(form, bg="#100b0e")
        controls.grid(row=3, column=0, columnspan=4, sticky="ew", pady=(6, 0))
        ttk.Button(controls, text="Browse EXE", command=self.browse).pack(side="left", padx=3)
        ttk.Button(controls, text="Add Connection", command=self.add).pack(side="left", padx=3)
        ttk.Button(controls, text="Test API", command=self.test_api).pack(side="left", padx=3)

        listing = tk.LabelFrame(self.win, text="CONNECTED APPS & PLUGINS", bg="#100b0e", fg=gold,
                                padx=8, pady=8)
        listing.pack(fill="both", expand=True, padx=14, pady=8)
        self.tree = ttk.Treeview(listing, columns=("kind", "target", "status"), show="headings", height=12)
        for col, title, width in (("kind", "TYPE", 100), ("target", "TARGET", 390), ("status", "STATUS", 100)):
            self.tree.heading(col, text=title)
            self.tree.column(col, width=width, anchor="w")
        self.tree.pack(fill="both", expand=True)
        row = tk.Frame(listing, bg="#100b0e")
        row.pack(fill="x", pady=(8, 0))
        ttk.Button(row, text="Open / Run", command=self.launch).pack(side="left", padx=3)
        ttk.Button(row, text="Test selected API", command=self.test_selected).pack(side="left", padx=3)
        ttk.Button(row, text="Remove", command=self.remove).pack(side="left", padx=3)
        ttk.Button(row, text="Refresh", command=self.refresh).pack(side="left", padx=3)
        tk.Label(self.win, text="Safety: API keys are not saved to disk. Only connect services you trust; API calls may incur provider charges.",
                 bg="#08070a", fg="#c7b9a3", wraplength=700, font=("Segoe UI", 9)).pack(pady=(0, 10))

    def browse(self):
        path = filedialog.askopenfilename(parent=self.win, title="Choose Windows application",
                                          filetypes=[("Windows applications", "*.exe"), ("All files", "*.*")])
        if path:
            self.target.set(path)
            if not self.name.get().strip():
                self.name.set(Path(path).stem)

    def add(self):
        name, target, kind = self.name.get().strip(), self.target.get().strip(), self.kind.get()
        if not name or not target:
            messagebox.showwarning("Missing details", "نام اور Path/URL لازمی ہیں۔", parent=self.win)
            return
        if kind == "Website" and not target.startswith(("https://", "http://")):
            messagebox.showerror("Invalid URL", "Website کے لیے درست HTTP یا HTTPS URL دیں۔", parent=self.win)
            return
        if kind == "App (EXE)" and not (Path(target).is_file() and target.lower().endswith(".exe")):
            messagebox.showerror("Invalid app", "موجودہ EXE فائل منتخب کریں۔", parent=self.win)
            return
        if kind == "REST API" and not target.startswith("https://"):
            messagebox.showerror("Secure API required", "API کنکشن کے لیے HTTPS endpoint استعمال کریں۔", parent=self.win)
            return
        if any(x.get("name", "").casefold() == name.casefold() for x in self.items):
            messagebox.showwarning("Already exists", "یہ نام پہلے سے موجود ہے۔", parent=self.win)
            return
        item = {"name": name, "kind": kind, "target": target,
                "method": self.method.get(), "enabled": True}
        self.items.append(item)
        if self.key.get():
            self.api_secrets[name] = self.key.get()
        self._save()
        self.name.set(""); self.target.set(""); self.key.set("")
        self.refresh()

    def refresh(self):
        for node in self.tree.get_children():
            self.tree.delete(node)
        for i, item in enumerate(self.items):
            self.tree.insert("", "end", iid=str(i), values=(item.get("kind", ""),
                             item.get("target", ""), "Added"))

    def selected(self):
        chosen = self.tree.selection()
        if not chosen:
            messagebox.showinfo("Select connection", "پہلے فہرست سے ایک کنکشن منتخب کریں۔", parent=self.win)
            return None
        return int(chosen[0])

    def launch(self):
        idx = self.selected()
        if idx is None:
            return
        item = self.items[idx]
        try:
            if item["kind"] == "Website":
                webbrowser.open(item["target"])
            elif item["kind"] == "App (EXE)":
                if sys.platform == "win32":
                    os.startfile(item["target"])
                else:
                    subprocess.Popen([item["target"]])
            else:
                messagebox.showinfo("REST API", "یہ API endpoint ہے؛ اسے Test API سے چیک کریں۔", parent=self.win)
        except Exception as exc:
            messagebox.showerror("Launch failed", str(exc), parent=self.win)

    def _request_api(self, item):
        endpoint = item["target"]
        headers = {"Accept": "application/json", "User-Agent": "59-KING-Jarvis-PluginHub"}
        secret = self.api_secrets.get(item["name"], "")
        if secret:
            headers["Authorization"] = "Bearer " + secret
        method = item.get("method", "GET").upper()
        data = b"{}" if method == "POST" else None
        if data:
            headers["Content-Type"] = "application/json"
        req = urllib.request.Request(endpoint, data=data, headers=headers, method=method)
        with urllib.request.urlopen(req, timeout=15) as response:
            payload = response.read(2048).decode("utf-8", errors="replace")
            return response.status, payload

    def test_api(self):
        item = {"name": self.name.get().strip() or "Temporary API",
                "kind": self.kind.get(), "target": self.target.get().strip(),
                "method": self.method.get()}
        if item["kind"] != "REST API" or not item["target"].startswith("https://"):
            messagebox.showwarning("API test", "Type کو REST API منتخب کریں اور HTTPS endpoint لکھیں۔", parent=self.win)
            return
        if self.key.get():
            self.api_secrets[item["name"]] = self.key.get()
        self._test_worker(item)

    def test_selected(self):
        idx = self.selected()
        if idx is not None:
            item = self.items[idx]
            if item.get("kind") != "REST API":
                messagebox.showinfo("API test", "منتخب کنکشن REST API نہیں ہے۔", parent=self.win)
                return
            if self.key.get():
                self.api_secrets[item["name"]] = self.key.get()
            self._test_worker(item)

    def _test_worker(self, item):
        def work():
            try:
                status, payload = self._request_api(item)
                result = f"HTTP {status}\n\n{payload[:1200]}"
                self.win.after(0, lambda: messagebox.showinfo("API connection test", result, parent=self.win))
            except urllib.error.HTTPError as exc:
                code = exc.code
                detail = exc.read(1000).decode("utf-8", errors="replace")
                self.win.after(0, lambda c=code, d=detail: messagebox.showerror("API test failed", f"HTTP {c}\n{d}", parent=self.win))
            except Exception as exc:
                error_text = str(exc)
                self.win.after(0, lambda e=error_text: messagebox.showerror("API test failed", e, parent=self.win))
        threading.Thread(target=work, daemon=True).start()

    def remove(self):
        idx = self.selected()
        if idx is None:
            return
        item = self.items[idx]
        if not messagebox.askyesno("Remove connection", f"کیا {item.get('name')} کو فہرست سے ہٹانا ہے؟", parent=self.win):
            return
        self.api_secrets.pop(item.get("name", ""), None)
        self.items.pop(idx)
        self._save()
        self.refresh()
