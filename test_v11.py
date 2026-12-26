"""Regression and v1.1 acceptance checks using synthetic data only."""
import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch
from datetime import datetime, timezone
from cases import CASES
from engine import Session, export
from guides import GUIDES, ACCESS, COMMANDS, PROBES
from tickets import RIYADH
import study


def ready():
    return Session(CASES[0],["Pass"]*4,"Training observation",
                   resolution="Owner corrected connection",retest="Service reachable twice")


def scenario_test(case):
    def test(self):
        guide=GUIDES[case.title]
        self.assertEqual(len(guide.steps),4)
        self.assertTrue(all(guide.steps))
        self.assertTrue(all((guide.causes,guide.verify,guide.escalate,ACCESS[case.area])))
        self.assertEqual({COMMANDS[key][0] for key in guide.commands},{"CMD","PowerShell"})
        s=Session(case)
        s.start()
        s.notes="Training only"
        s.record(2,"Fail")
        s.action(2,True)
        with TemporaryDirectory(dir=Path(__file__).parent) as folder:
            for status in ("Open","Escalated","Resolved"):
                if status=="Escalated":
                    s.finish(status)
                if status=="Resolved":
                    for i in range(4):
                        s.record(i,"Pass")
                    s.resolution="Owner correction recorded"
                    s.retest="Test workflow succeeded twice"
                    s.finish(status,confirmed=True)
                file=export(s,folder)
                for f in (file,file.with_suffix(".html")):
                    value=f.read_text(encoding="utf-8")
                    for item in (s.incident,status,case.title,"+03:00","[Done]", "Diagnostic duration"):
                        self.assertIn(item,value)
            self.assertEqual(len(list(Path(folder).iterdir())),6)
    return test


class V11(unittest.TestCase):
    def test_retest_required(self):
        for field in ("resolution","retest","notes"):
            s=ready()
            setattr(s,field,"   ")
            with self.assertRaises(ValueError):
                s.finish("Resolved",confirmed=True)

    def test_confirmation(self):
        with self.assertRaises(ValueError):
            ready().finish("Resolved")

    def test_changed_record(self):
        s=ready()
        s.finish("Resolved",confirmed=True)
        s.retest=""
        with self.assertRaises(ValueError):
            s.report()

    def test_offset(self):
        utc=datetime(2026,12,26,22,10,tzinfo=timezone.utc)
        self.assertEqual(utc.astimezone(RIYADH).isoformat(),"2026-12-27T01:10:00+03:00")

    def test_active_time(self):
        s=Session(CASES[0])
        with patch("engine.monotonic",side_effect=[2,5,20,24]):
            s.start()
            s.pause()
            s.start()
            for i in range(4):
                s.record(i,"Pass")
        self.assertEqual(s.duration(),7)
        self.assertFalse(s.running)

    def test_escape(self):
        s=Session(CASES[14],notes="<script>bad()</script> & نموذج")
        with TemporaryDirectory(dir=Path(__file__).parent) as folder:
            h=export(s,folder).with_suffix(".html").read_text(encoding="utf-8")
            self.assertNotIn("<script>",h)
            self.assertIn("&lt;script&gt;",h)
            self.assertIn("نموذج",h)

    def test_context(self):
        self.assertEqual(PROBES["Printers"],("Print spooler",))
        self.assertFalse(PROBES["IP cameras"] or PROBES["Attendance"])
        self.assertNotEqual(ready().incident,ready().incident)

    def test_actions(self):
        s=ready()
        s.finish("Resolved",confirmed=True)
        s.action(1,True)
        self.assertEqual(s.outcome,"Open")
        s.record(1,"Fail")
        self.assertFalse(s.actions[1])

    def test_documentation(self):
        s=ready()
        self.assertEqual(s.completeness(),3)
        s.cause="Possible cable fault"
        self.assertEqual(s.completeness(),4)

    def test_study(self):
        with TemporaryDirectory(dir=Path(__file__).parent) as folder, patch.object(study,"FILE",Path(folder)/"data.csv"):
            for mode in ("manual","assisted"):
                with patch("builtins.input",side_effect=[1,1,mode,"","","",1,1,3,1]), patch("study.perf_counter",side_effect=[1,5,7]):
                    study.collect()
                if mode=="manual":
                    self.assertEqual(study.summary(),"No complete pairs.")
            self.assertIn("75% documentation",study.summary())
            self.assertIn("4.0s diagnosis",study.summary())
            self.assertIn("100% correct escalation",study.summary())
            with patch("builtins.input",side_effect=[1,1,"manual"]), self.assertRaises(ValueError):
                study.collect()


for i,case in enumerate(CASES,1):
    setattr(V11,f"test_ticket_{i:02}",scenario_test(case))

if __name__=="__main__":
    unittest.main()
