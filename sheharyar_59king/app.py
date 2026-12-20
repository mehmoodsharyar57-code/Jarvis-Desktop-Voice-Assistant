import json, os, threading, time, tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path
try:
    import psutil
except ImportError:
    psutil = None

ROOT = Path(__file__).resolve().parent
CONFIG = ROOT / "config.json"

DEFAULT = {"provider":"Ollama Offline","api_keys":{},"ollama_url":"http://localhost:11434","ollama_model":"llama3.2","theme":"red"}

def load_config():
    try: return {**DEFAULT, **json.loads(CONFIG.read_text(encoding="utf-8"))}
    except Exception: return DEFAULT.copy()

class JarvisApp:
    def __init__(self, root):
        self.root=root; self.cfg=load_config(); self.state="STANDBY"; self.phase=0
        root.title("SHEHARYAR JARVIS AI — 59 KING Edition")
        root.geometry("1180x720"); root.minsize(900,600); root.configure(bg="#08090d")
        self.build(); self.tick()
    def build(self):
        top=tk.Frame(self.root,bg="#16090c",height=54); top.pack(fill="x")
        tk.Label(top,text="♛  59 KING  |  JARVIS AI",fg="#ff4545",bg="#16090c",font=("Segoe UI",16,"bold")).pack(side="left",padx=18,pady=12)
        tk.Label(top,text="AI ENGINE",fg="#ff9b9b",bg="#16090c").pack(side="left",padx=(40,8))
        self.provider=ttk.Combobox(top,state="readonly",values=["Ollama Offline","ChatGPT / OpenAI","Google Gemini","Groq","Claude","Nova / Custom API"],width=22)
        self.provider.set(self.cfg.get("provider",DEFAULT["provider"])); self.provider.pack(side="left")
        ttk.Button(top,text="API / Provider Settings",command=self.provider_settings).pack(side="left",padx=10)
        body=tk.Frame(self.root,bg="#08090d"); body.pack(fill="both",expand=True,padx=14,pady=14)
        left=tk.Frame(body,bg="#101116",width=220); left.pack(side="left",fill="y",padx=(0,12))
        tk.Label(left,text="SYSTEM MONITOR",fg="#ff5757",bg="#101116",font=("Segoe UI",11,"bold")).pack(anchor="w",padx=14,pady=14)
        self.metrics={}
        for key in ("CPU","RAM","DISK","GPU / VRAM","NETWORK"):
            v=tk.Label(left,text=key+"  --",fg="#e8e8e8",bg="#101116",font=("Consolas",10)); v.pack(anchor="w",padx=14,pady=8); self.metrics[key]=v
        center=tk.Frame(body,bg="#09090d"); center.pack(side="left",fill="both",expand=True)
        tk.Label(center,text="59 KING REACTOR CORE",fg="#ff5b5b",bg="#09090d",font=("Segoe UI",12,"bold")).pack(pady=(4,0))
        self.canvas=tk.Canvas(center,bg="#09090d",highlightthickness=0,height=390); self.canvas.pack(fill="both",expand=True)
        self.status=tk.Label(center,text="STANDBY  •  JARVIS AI ASSISTANT",fg="#ff9b9b",bg="#09090d",font=("Consolas",11)); self.status.pack(pady=6)
        controls=tk.Frame(center,bg="#09090d"); controls.pack(pady=8)
        for label,state in (("LISTEN","LISTENING"),("THINK","THINKING"),("SPEAK","SPEAKING"),("STANDBY","STANDBY")):
            tk.Button(controls,text=label,bg="#351015",fg="white",activebackground="#8b1c27",relief="flat",padx=16,command=lambda s=state:self.set_state(s)).pack(side="left",padx=5)
        right=tk.Frame(body,bg="#101116",width=245); right.pack(side="right",fill="y",padx=(12,0))
        tk.Label(right,text="ACTIVITY LOG",fg="#ff5757",bg="#101116",font=("Segoe UI",11,"bold")).pack(anchor="w",padx=12,pady=12)
        self.log=tk.Text(right,width=29,height=26,bg="#08090d",fg="#d8d8d8",insertbackground="white",relief="flat",font=("Consolas",9)); self.log.pack(fill="both",expand=True,padx=10,pady=(0,10))
        self.write_log("New 59 KING build branch initialized.")
        bottom=tk.Frame(self.root,bg="#16090c"); bottom.pack(fill="x")
        self.prompt=tk.Entry(bottom,bg="#171920",fg="white",insertbackground="white",relief="flat",font=("Segoe UI",11))
        self.prompt.pack(side="left",fill="x",expand=True,padx=12,pady=12,ipady=8)
        tk.Button(bottom,text="SEND",bg="#9d202a",fg="white",relief="flat",command=self.send).pack(side="right",padx=12,pady=12,ipadx=18,ipady=5)
    def write_log(self,msg):
        self.log.insert("end",time.strftime("%H:%M:%S")+"  "+msg+"\n"); self.log.see("end")
    def set_state(self,s): self.state=s; self.status.config(text=s+"  •  JARVIS AI ASSISTANT"); self.write_log("State: "+s)
    def provider_settings(self):
        win=tk.Toplevel(self.root); win.title("AI Provider Settings"); win.configure(bg="#101116"); win.geometry("440x260")
        tk.Label(win,text="Provider settings / API key",fg="white",bg="#101116",font=("Segoe UI",13,"bold")).pack(pady=15)
        tk.Label(win,text="Selected provider: "+self.provider.get(),fg="#ffaaaa",bg="#101116").pack()
        tk.Label(win,text="API keys are stored locally in config.json. Keep this file private.",fg="white",bg="#101116",wraplength=390).pack(padx=18,pady=12)
        tk.Label(win,text="Ollama URL and model can be edited in config.json.",fg="#bbbbbb",bg="#101116").pack()
        ttk.Button(win,text="Close",command=win.destroy).pack(pady=18)
    def send(self):
        q=self.prompt.get().strip()
        if not q:return
        self.prompt.delete(0,"end"); self.write_log("Request queued: "+q[:100]); self.set_state("THINKING")
        self.write_log("AI provider adapter is being wired in this build stage.")
    def stats(self):
        if not psutil:return {"CPU":"N/A (install psutil)","RAM":"N/A","DISK":"N/A","GPU / VRAM":"Adapter pending","NETWORK":"Adapter pending"}
        vm=psutil.virtual_memory(); du=psutil.disk_usage(str(Path.home().anchor or "/"))
        return {"CPU":f"CPU  {psutil.cpu_percent()}%","RAM":f"RAM  {vm.percent}%","DISK":f"DISK  {du.percent}% used","GPU / VRAM":"GPU / VRAM  adapter pending","NETWORK":"NETWORK  monitor pending"}
    def tick(self):
        for k,v in self.stats().items(): self.metrics[k].config(text=v)
        self.draw_reactor(); self.root.after(120,self.tick)
    def draw_reactor(self):
        c=self.canvas; c.delete("all"); w=max(c.winfo_width(),500); h=max(c.winfo_height(),330); cx=w/2; cy=h/2; r=min(w,h)*.30
        c.create_oval(cx-r,cy-r,cx+r,cy+r,outline="#76232a",width=9)
        c.create_oval(cx-r*.78,cy-r*.78,cx+r*.78,cy+r*.78,outline="#e84a45",width=2)
        c.create_oval(cx-r*.43,cy-r*.43,cx+r*.43,cy+r*.43,outline="#ff8b55",width=12)
        c.create_oval(cx-r*.24,cy-r*.24,cx+r*.24,cy+r*.24,fill="#50131b",outline="#ffb28c",width=3)
        amp={"LISTENING":18,"THINKING":10,"SPEAKING":30,"STANDBY":4}.get(self.state,8)
        points=[]
        for x in range(int(cx-r*1.25),int(cx+r*1.25),3):
            y=cy+__import__("math").sin(x*.09+self.phase)*amp*(__import__("math").sin(x*.018+self.phase*.3)**2)
            points.extend((x,y))
        if len(points)>4:c.create_line(*points,fill="#ff70c7",width=3,smooth=True)
        self.phase+=.22
if __name__=="__main__":
    root=tk.Tk(); JarvisApp(root); root.mainloop()
