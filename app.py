"""Standard-library desktop interface."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import tkinter as tk
from tkinter import messagebox, ttk

from cases import CASES
from panels import build
from engine import Session, export, probe

ROOT = Path(__file__).resolve().parent
NAV, DARK, TEAL, SEA = "#102541", "#132b45", "#08776d", "#86e3d2"
GRAY, BG, PALE = "#51677f", "#f1f5fa", "#dbf5ee"
TOOLS = ("IPv4 loopback", "Drive space", "Print spooler")
AREAS = tuple(dict.fromkeys(c.area for c in CASES))


def window():
    try:
        w = tk.Tk()
    except tk.TclError:
        # Some embedded Windows distributions cannot resolve packaged Tcl paths.
        src = Path(sys.base_prefix) / "tcl"
        if os.name != "nt" or not (src / "tk8.6").is_dir():
            raise
        temp = tempfile.TemporaryDirectory(dir=ROOT)
        for key, lib in (("TCL_LIBRARY", "tcl8.6"), ("TK_LIBRARY", "tk8.6")):
            os.environ[key] = shutil.copytree(src / lib, Path(temp.name) / lib).as_posix()
        w = tk.Tk()
        w.tk_libs = temp
    w.tk.call("tk", "scaling", 1.33)
    return w


def label(p, text, size=11, color=DARK, bold=False, **opts):
    return tk.Label(p, text=text, font=("Segoe UI", size, "bold" if bold else "normal"),
                    fg=color, bg=p["bg"], anchor="w", justify="left", **opts)


def btn(p, text, action, bg=BG, fg=DARK, **opts):
    return tk.Button(p, text=text, command=action, relief="flat", bd=0, bg=bg, fg=fg,
                     cursor="hand2", font=("Segoe UI", 10, "bold"), activebackground=PALE,
                     activeforeground=DARK, pady=8, **opts)


def block(p, color="white", **opts):
    return tk.Frame(p, bg=color, **opts)


class Assistant:
    def __init__(self, root):
        self.root = root
        root.title("IT Support Assistant  •  v1.1")
        root.geometry("1220x780")
        root.minsize(1100, 700)
        root.configure(bg=BG)
        root.protocol("WM_DELETE_WINDOW", self.close)
        self.sessions = [Session(c) for c in CASES]
        self.index = 0
        ttk.Style(root).configure("TNotebook.Tab",font=("Segoe UI",10,"bold"),padding=(6,5))
        self.nav = []
        side = block(root, NAV, width=190)
        side.pack(side="left", fill="y")
        side.pack_propagate(False)
        label(side, " +  IT Support", 16, "white", True).pack(anchor="w", padx=13, pady=(30, 0))
        label(side, "A S S I S T A N T", 9, SEA, True).pack(anchor="w", padx=34, pady=(2, 50))
        label(side, "WORKSPACE", 9, "#9ab8d5", True).pack(anchor="w", padx=26, pady=10)
        for n, area in enumerate(AREAS):
            b = btn(side, f"  0{n+1}     {area}", lambda i=n: self.select(i*3),
                    NAV, "white", anchor="w", padx=9)
            b.pack(fill="x", padx=14, pady=4)
            self.nav.append(b)
        label(side, "LOCAL SESSION   /   v1.1", 9, SEA, True).pack(side="bottom", padx=18, pady=23)
        label(side, "No cloud storage.\nExport before closing.\nKeep names, credentials\nand biometrics out.", 10,
              "#b8cfe4").pack(side="bottom", anchor="w", padx=26)
        self.page = block(root, BG)
        self.page.pack(fill="both", expand=True, padx=16, pady=12)
        self.paths = {}
        self.folder=ROOT/"reports"
        self.select(0)

    def save_notes(self):
        if hasattr(self, "notes"):
            s = self.sessions[self.index]
            for name,widget in self.fields.items():
                value=widget.get("1.0","end-1c")
                if getattr(s,name)!=value:
                    setattr(s,name,value)
                    s.reopen()

    def select(self, index):
        self.save_notes()
        self.sessions[self.index].pause()
        for item in self.page.winfo_children():
            item.destroy()
        self.index = index
        s = self.sessions[index]
        s.start()
        for n, b in enumerate(self.nav):
            b.config(bg=TEAL if n == index//3 else NAV)
        bar = block(self.page, BG)
        bar.pack(fill="x", pady=(0, 10))
        label(bar, "Guided troubleshooting", 18, DARK, True).pack(side="left")
        btn(bar,  " Export TXT + HTML ", self.write, TEAL, "white").pack(side="right")
        btn(bar, "  Reset  ", self.reset, "white").pack(side="right", padx=10)
        self.open_buttons=[]
        for caption,folder in ((" Open Reports Folder ",True),(" Open Report ",False)):
            button=btn(bar,caption,lambda f=folder:self.open_saved(f),"white",TEAL)
            button.pack(side="right",padx=3)
            button.config(state="normal" if index in self.paths else "disabled")
            self.open_buttons.append(button)
        body = block(self.page, BG)
        body.pack(fill="both", expand=True)
        right = block(body, BG, width=350)
        right.pack(side="right", fill="y", padx=(12, 0))
        right.pack_propagate(False)
        body.bind("<Configure>",lambda e:right.configure(width=max(340,int(e.width*.39))))
        left = block(body, "white", padx=15, pady=10)
        left.pack(side="left", fill="both", expand=True)
        label(left, s.case.area.upper()+"   /   SCENARIO", 9, TEAL, True).pack(fill="x")
        choices = ttk.Combobox(left, state="readonly", font=("Segoe UI", 13),
                               values=[c.title for c in CASES if c.area == s.case.area])
        choices.current(index % 3)
        choices.bind("<<ComboboxSelected>>", lambda e: self.select(3*(index//3) + choices.current()))
        choices.pack(fill="x", pady=(4, 8), ipady=4)
        self.count = label(left, "", 12, DARK, True)
        self.count.pack(fill="x")
        self.meter = tk.Canvas(left, height=5, bg=BG, highlightthickness=0)
        self.meter.pack(fill="x", pady=(5, 5))
        self.meter.bind("<Configure>", lambda e: self.progress())
        self.buttons = []
        for i, (step, _) in enumerate(s.case.checks):
            row = block(left)
            row.pack(fill="x", pady=2)
            pair = []
            for text in ("Fail", "Pass"):
                b = btn(row, text, lambda v=text, j=i: self.mark(j, v), width=7)
                b.pack(side="right", padx=(7, 0))
                pair.append(b)
            self.buttons.append(pair)
            label(row, f"{i+1:02}", 10, TEAL, True).pack(side="left", padx=(0, 10))
            label(row, step, 11, wraplength=320, height=2).pack(side="left",fill="x",expand=True)
            row.winfo_children()[-1].bind("<Configure>",lambda e:e.widget.config(wraplength=max(180,e.width-4)))
        label(left,"Click a selected result to clear it. Record only non-sensitive observations.",9,GRAY).pack(fill="x",pady=4)
        bar2=block(left)
        bar2.pack(side="bottom",fill="x",pady=(6,0))
        for result, caption in [("Escalated","Flag escalation"),("Resolved","Confirm successful retest")]:
            btn(bar2,caption,lambda v=result:self.finish(v),PALE if result=="Resolved" else BG,TEAL).pack(
                side="left",expand=True,fill="x",padx=2)
        self.fields={}
        for name,caption in (("notes","Technician findings"),("cause","Suspected cause  /  optional"),
                             ("resolution","Resolution notes"),("retest","Retest result  /  what did you verify?")):
            label(left,caption,10,DARK,True).pack(fill="x",pady=(3,1))
            field=tk.Text(left,font=("Segoe UI",11),height=1,width=24,bg=BG,fg=DARK,
                          relief="flat",wrap="word",padx=7,pady=4,undo=True)
            field.insert("1.0",getattr(s,name))
            field.pack(fill="both",expand=True)
            field.bind("<KeyRelease>",self.note_edit)
            self.fields[name]=field
        self.notes=self.fields["notes"]
        card=block(right,PALE,padx=14,pady=10)
        card.pack(fill="x")
        label(card,"NEXT STEP   /   "+s.case.owner,10,TEAL,True).pack(fill="x")
        self.step=label(card,"",14,DARK,True)
        self.step.pack(fill="x")
        self.advice=label(card,"",wraplength=300)
        self.advice.pack(fill="x")
        self.advice.bind("<Configure>",lambda e:self.advice.config(wraplength=max(200,e.width-5)))
        build(self,right,s,label,btn,TEAL,GRAY)
        self.refresh()

    def progress(self):
        self.meter.delete("all")
        self.meter.create_rectangle(0,0,self.meter.winfo_width()*self.sessions[self.index].done/4,6,fill=TEAL,width=0)

    def refresh(self):
        s = self.sessions[self.index]
        self.count.config(text=f"Diagnostic checks     {s.done} / 4")
        self.progress()
        for (_,v),value in zip(self.action_buttons,s.actions):
            v.set(value)
        for pair, result in zip(self.buttons,s.results):
            for b in pair:
                bg = TEAL if result == "Pass" else "#ad3929"
                b.config(bg=bg if result==b["text"] else BG, fg="white" if result==b["text"] else GRAY)
        title, action = s.triage()
        self.step.config(text=title)
        self.advice.config(text=action)

    def note_edit(self,event=None):
        self.save_notes()
        self.refresh()

    def mark(self, i, value):
        self.save_notes()
        s = self.sessions[self.index]
        s.record(i, "Pending" if s.results[i] == value else value)
        self.refresh()

    def finish(self, value):
        self.save_notes()
        try:
            self.sessions[self.index].finish(value,confirmed=value=="Resolved")
        except ValueError as e:
            messagebox.showinfo("Check the case", str(e))
        self.refresh()

    def check(self, name):
        if name not in self.allowed:
            raise ValueError("Tool outside this section")
        try:
            self.output.config(text=probe(name))
        except (OSError, subprocess.SubprocessError):
            self.output.config(text="Check unavailable. Use an approved manual check.")

    def write(self):
        self.note_edit()
        try:
            path = export(self.sessions[self.index], self.folder)
            self.paths[self.index]=path
            for b in self.open_buttons:
                b.config(state="normal")
            self.step.config(text="TXT + HTML saved")
        except OSError:
            messagebox.showerror("Export failed", "Check write access to the reports folder.")

    def open_saved(self,folder):
        path=self.paths[self.index]
        try:
            if os.name!="nt":
                raise OSError
            os.startfile(path.parent if folder else path)
        except OSError:
            messagebox.showinfo("Saved reports","Open the reports folder next to app.py.")

    def reset(self):
        if messagebox.askyesno("Reset", "Discard this scenario's observations?"):
            for widget in self.fields.values():
                widget.delete("1.0","end")
            self.paths.pop(self.index,None)
            self.sessions[self.index] = Session(CASES[self.index])
            self.select(self.index)

    def close(self):
        self.save_notes()
        if any(s.completeness() or s.done or any(s.actions) for s in self.sessions) and not messagebox.askyesno(
                "Exit", "Close all scenarios? Unsaved observations will be lost."):
            return
        self.root.destroy()


def demo(app):
    app.select(10)
    for i, choice in enumerate(["Pass","Fail","Pass"]):
        app.mark(i,choice)
    app.notes.insert("1.0","Training case. Two entries share one address in the mock inventory. No device settings changed.")


if __name__ == "__main__":
    root = window()
    ui = Assistant(root)
    if "--demo" in sys.argv:
        demo(ui)
    root.mainloop()

