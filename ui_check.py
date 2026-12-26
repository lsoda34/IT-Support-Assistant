"""Exercise real widgets. Optional Windows captures require Pillow >= 11.2.1."""
import sys
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch
from guides import PROBES,COMMANDS,GUIDES
import time
from app import Assistant, window, demo, ROOT, TOOLS
from cases import CASES

def shot(name):
    w.update()
    if "--capture" not in sys.argv:
        return
    from PIL import ImageGrab
    time.sleep(.3)
    w.update()
    image = ImageGrab.grab(window=int(w.wm_frame(),0))
    assert image.width >= 1000 and image.height >= 700
    assert len(image.getcolors(1000000)) > 100, "Blank capture"
    
    image.save(ROOT/(name+".png"))

w = window()
try:
    a = Assistant(w)
    w.update()
    for i in range(len(CASES)):
        a.select(i)
        w.update()
        assert a.allowed==PROBES[CASES[i].area]
        assert len(a.action_buttons)==4
        a.action_buttons[0][0].invoke()
        assert a.sessions[i].actions[0]
        a.action_buttons[0][0].invoke()
        a.buttons[0][1].invoke()
        assert a.sessions[i].done == 1
        a.buttons[0][1].invoke()
        assert a.sessions[i].done == 0
        a.buttons[1][0].invoke()
        assert a.step["text"] == "Review check 2"
        a.buttons[1][0].invoke()
    print("PASS 15 GUI scenarios (mark, clear, failure guidance)")
    for i,tool in enumerate(TOOLS):
        a.nav[i].invoke()
        a.tabs.select(1)
        w.update()
        a.check(tool)
        print(tool, "returned UI text" if a.output["text"] else "empty")
    a.nav[0].invoke()
    a.check(TOOLS[0])
    shot("network")
    demo(a)
    shot("camera")
    a.tabs.select(1)
    w.update()
    shot("commands")
    with patch.object(w,"clipboard_clear"),patch.object(w,"clipboard_append") as copied:
        a.commands[0].invoke()
        copied.assert_called_once_with(COMMANDS[GUIDES[CASES[10].title].commands[0]][1])
    a.finish("Escalated")
    assert a.step["text"] == "Escalated"
    a.nav[1].invoke()
    a.select(10)
    assert a.notes.get("1.0","end-1c").startswith("Training")
    assert a.step["text"] == "Escalated"
    print("PASS demo, escalation and scenario retention")
    with TemporaryDirectory(dir=ROOT) as folder:
        a.folder=Path(folder)
        a.write()
        assert a.paths[10].with_suffix(".html").is_file()
        with patch("os.startfile",create=True) as launch:
            for b in a.open_buttons:
                b.invoke()
            assert launch.call_count==2
        a.select(5)
        for i in range(4):
            a.mark(i,"Pass")
        a.notes.insert("1.0","Synthetic display test. Incorrect input selected.")
        with patch("app.messagebox.showinfo") as warning:
            a.finish("Resolved")
            assert warning.called and a.sessions[5].outcome=="Open"
        a.fields["cause"].insert("1.0","Input selection mismatch")
        a.fields["resolution"].insert("1.0","User selected the attached input.")
        a.fields["retest"].insert("1.0","Test window visible on second display twice.")
        a.finish("Resolved")
        assert a.sessions[5].outcome=="Resolved"
        a.write()
        a.refresh()
        w.update()
        shot("resolved")
        a.mark(2,"Fail")
        assert a.sessions[5].outcome=="Open"
    print("PASS action toggles, contextual probes, command copy and open targets (mocked OS), export, closure guard, reopen")
finally:
    w.destroy()
