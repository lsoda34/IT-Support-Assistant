import socket
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from engine import Session, probe, export
from cases import CASES


class TestEngine(unittest.TestCase):
    def test_catalog(self):
        self.assertEqual(sorted(Counter(c.area for c in CASES).values()), [3]*5)
        self.assertEqual(len({c.title for c in CASES}), 15)
        for c in CASES:
            self.assertTrue(c.owner)
            self.assertEqual(len(c.checks), 4)
            self.assertTrue(all(a and b for a,b in c.checks))

    def test_pending_blocks_resolution(self):
        s=Session(CASES[0], notes="Untested")
        with self.assertRaises(ValueError):
            s.resolution="Training correction"
            s.retest="Original task succeeded twice"
            s.finish("Resolved", confirmed=True)

    def test_failed_blocks_resolution(self):
        s=Session(CASES[0], ["Pass"]*3+["Fail"], "Failed")
        with self.assertRaises(ValueError):
            s.resolution="Training correction"
            s.retest="Original task succeeded twice"
            s.finish("Resolved", confirmed=True)

    def test_missing_notes(self):
        for status in ["Resolved","Escalated"]:
            with self.assertRaises(ValueError):
                Session(CASES[0], ["Pass"]*4, "  ").finish(status)

    def test_invalid_mark(self):
        s=Session(CASES[0])
        for index, value in [(-1,"Fail"),(4,"Pass"),(0,"ok")]:
            with self.assertRaises(ValueError):
                s.record(index,value)

    def test_invalid_status(self):
        with self.assertRaises(ValueError):
            Session(CASES[0], notes="x").finish("Closed")

    def test_reopen(self):
        s=Session(CASES[0], ["Pass"]*4, "verified")
        s.resolution="Training correction"
        s.retest="Original task succeeded twice"
        s.finish("Resolved", confirmed=True)
        s.record(0,"Pending")
        self.assertEqual((s.done,s.outcome),(3,"Open"))

    def test_earliest_failure(self):
        s=Session(CASES[0], ["Pass","Fail","Pass","Fail"])
        self.assertEqual(s.triage()[0],"Review check 2")

    def test_independent_sessions(self):
        a,b=Session(CASES[0]),Session(CASES[0])
        a.record(2,"Pass")
        self.assertEqual(b.done,0)

    def test_unknown_tool(self):
        with self.assertRaises(ValueError):
            probe("external command")

    def test_loopback_only(self):
        with patch.object(socket, "socket") as sock:
            probe("IPv4 loopback")
            sock.return_value.__enter__.return_value.bind.assert_called_once_with(("127.0.0.1",0))

    def test_export(self):
        with TemporaryDirectory(dir=Path(__file__).parent) as folder:
            s=Session(CASES[3], notes="Résumé – ١")
            a=export(s,folder)
            s.notes="Updated"
            b=export(s,folder)
            self.assertNotEqual(a,b)
            self.assertIn("Résumé – ١",a.read_text(encoding="utf-8"))
            self.assertIn("Updated",b.read_text(encoding="utf-8"))


def build_failure_case(case,idx):
    def run(self):
        s=Session(case)
        s.record(idx,"Fail")
        self.assertEqual(s.triage(),(f"Review check {idx+1}",case.checks[idx][1]))
        s.notes="Escalation training"
        s.finish("Escalated")
        report=s.report()
        for item in [case.title,case.owner,"Status: Escalated","1/4",case.checks[idx][1]]:
            self.assertIn(item,report)
    return run


def build_resolution_case(case):
    def run(self):
        s=Session(case)
        for i in range(4):
            s.record(i,"Pass")
        self.assertEqual(s.triage()[0],"Retest")
        self.assertEqual(s.outcome,"Open")
        s.notes="Confirmed recovery"
        s.resolution="Training correction"
        s.retest="Original task succeeded twice"
        s.finish("Resolved", confirmed=True)
        self.assertIn("Status: Resolved", s.report())
    return run


for n,case in enumerate(CASES,1):
    for idx in range(4):
        setattr(TestEngine,f"test_scenario_{n:02}_fail_{idx+1}",build_failure_case(case,idx))
    setattr(TestEngine,f"test_scenario_{n:02}_resolve",build_resolution_case(case))

if __name__ == "__main__":
    unittest.main(verbosity=2)
