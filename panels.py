"""Scrollable playbook and section-specific tools for the existing Tk window."""
import tkinter as tk
from tkinter import ttk
from guides import GUIDES, COMMANDS, ACCESS, PROBES


def scroll(parent):
    canvas=tk.Canvas(parent,bg="white",highlightthickness=0,width=240,height=150)
    bar=ttk.Scrollbar(parent,command=canvas.yview)
    bar.pack(side="right",fill="y")
    canvas.configure(yscrollcommand=bar.set)
    canvas.pack(fill="both",expand=True)
    frame=tk.Frame(canvas,bg="white",padx=12,pady=10)
    handle=canvas.create_window(0,0,window=frame,anchor="nw")
    frame.bind("<Configure>",lambda e:canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.bind("<Configure>",lambda e:canvas.itemconfigure(handle,width=e.width))
    return frame,canvas


def build(app,right,session,label,btn,teal,gray):
    guide=GUIDES[session.case.title]
    tabs=app.tabs=ttk.Notebook(right)
    tabs.pack(fill="both",expand=True,pady=(10,0))
    pages=[]
    for name in ("Resolution steps","Commands & tools"):
        page=tk.Frame(tabs,bg="white")
        tabs.add(page,text=name)
        pages.append(scroll(page))

    def text(parent,value,heading=False):
        item=label(parent,value,10 if heading else 11,teal if heading else "#132b45",heading,wraplength=265)
        item.pack(fill="x",pady=(7,2) if heading else (1,4))
        item.bind("<Configure>",lambda e:item.configure(wraplength=max(120,e.width-6)))
        return item

    app.action_buttons=[]
    steps=pages[0][0]
    text(steps,"POSSIBLE CAUSES",True)
    text(steps,guide.causes)
    text(steps,"PERMISSIONS",True)
    text(steps,ACCESS[session.case.area])
    text(steps,"CHECK • THEN TICK ACTIONS PERFORMED",True)
    def action(i,variable):
        session.action(i,variable.get())
        app.refresh()
    for i,instruction in enumerate(guide.steps):
        text(steps,f"{i+1:02}   {instruction}")
        flag=tk.BooleanVar(value=session.actions[i])
        box=tk.Checkbutton(steps,text=session.case.checks[i][1],anchor="w",justify="left",
                           font=("Segoe UI",10),fg=teal,bg="#edf8f6",activebackground="#dbf5ee",
                           wraplength=220,variable=flag,command=lambda j=i,v=flag:action(j,v))
        box.pack(fill="x",pady=(1,8),ipady=4)
        box.bind("<Configure>",lambda e,b=box:b.configure(wraplength=max(120,e.width-36)))
        app.action_buttons.append((box,flag))
    text(steps,"VERIFY RECOVERY",True)
    text(steps,guide.verify)
    text(steps,"ESCALATE TO "+session.case.owner.upper(),True)
    text(steps,guide.escalate)

    tools=pages[1][0]
    app.allowed=PROBES[session.case.area]
    text(tools,"READ ONLY  /  LOCAL WORKSTATION",True)
    for name in app.allowed:
        btn(tools,name,lambda n=name:app.check(n)).pack(fill="x")
    app.output=text(tools,"Manual commands only for this section." if not app.allowed else
                    "Local results are not automatically attached.")
    text(tools,"Copy only. Use an authorized console. If access is denied, contact the administrator. Keep identifiers out of notes.")
    def copy(value,b):
        app.root.clipboard_clear()
        app.root.clipboard_append(value)
        b.config(text="Copied")
        b.after(1500,lambda:b.config(text="Copy command"))
    app.commands=[]
    for key in guide.commands:
        shell,code,meaning=COMMANDS[key]
        text(tools,shell,True)
        text(tools,code).config(font=("Consolas",11))
        b=btn(tools,"Copy command",None)
        b.config(command=lambda v=code,button=b:copy(v,button))
        b.pack(fill="x")
        app.commands.append(b)
        text(tools,meaning)
    def wheel(event):
        frame,canvas=pages[tabs.index("current")]
        if str(event.widget).startswith(str(canvas)) and frame.winfo_height()>canvas.winfo_height():
            canvas.yview_scroll(-1 if event.delta>0 else 1,"units")
    app.root.bind("<MouseWheel>",wheel)
