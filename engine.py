"""Local triage logic. No credentials, target fields, remote probes or shell."""
from dataclasses import dataclass, field
from pathlib import Path
from time import monotonic
from tickets import now, ticket, render
from guides import GUIDES
import os
import shutil
import socket
import subprocess
from uuid import uuid4

from cases import Scenario


@dataclass
class Session:
    case: Scenario
    results: list[str] = field(default_factory=lambda: ["Pending"] * 4)
    notes: str = ""
    outcome: str = field(default="Open", init=False)
    cause: str = ""
    resolution: str = ""
    retest: str = ""
    incident: str = field(default_factory=lambda: "INC-" + uuid4().hex[:12].upper())
    actions: list[bool] = field(default_factory=lambda: [False]*4)
    failed: set = field(default_factory=set)
    started: object = None
    elapsed: float = 0
    since: float | None = None
    confirmed_state: tuple | None = None

    @property
    def running(self):
        return self.since is not None

    def start(self):
        if self.started is None:
            self.started = now()
        if not self.running and self.done < 4 and self.outcome=="Open":
            self.since = monotonic()

    def duration(self):
        return self.elapsed + (monotonic()-self.since if self.running else 0)

    def pause(self):
        self.elapsed = self.duration()
        self.since = None

    def completeness(self):
        return sum(bool(v.strip()) for v in (self.notes,self.cause,self.resolution,self.retest))

    def reopen(self):
        self.confirmed_state = None
        self.outcome = "Open"
        self.start()

    def snapshot(self):
        return (tuple(self.results),tuple(self.actions),self.cause,self.notes,self.resolution,self.retest)

    def validate(self):
        if self.outcome=="Resolved" and (self.confirmed_state is None or self.confirmed_state!=self.snapshot()):
            raise ValueError("Evidence changed. Repeat and confirm the retest.")

    def action(self,index,done):
        self.actions[index] = bool(done)
        self.reopen()

    def record(self, index, value):
        if value not in ("Pass", "Fail", "Pending") or index not in range(4):
            raise ValueError("Invalid observation")
        self.reopen()
        self.results[index] = value
        if value == "Fail":
            self.failed.add(index)
            self.actions[index] = False
        if self.done == 4:
            self.pause()
        else:
            self.start()

    @property
    def done(self):
        return 4 - self.results.count("Pending")

    def triage(self):
        if self.outcome == "Resolved":
            return "Resolved", "Technician confirmed resolution after a successful retest."
        if self.outcome == "Escalated":
            return "Escalated", f"Hand off the report to {self.case.owner}."
        if "Fail" in self.results:
            i = self.results.index("Fail")
            return f"Review check {i+1}", self.case.checks[i][1]
        if self.done == 4:
            return "Retest", GUIDES[self.case.title].verify
        return "Checking", "Verify each statement. Leave unknown checks pending."

    def finish(self, outcome, *, confirmed=False):
        if outcome not in ("Resolved","Escalated") or not self.notes.strip():
            raise ValueError("Document your findings before completing the incident.")
        if outcome == "Resolved":
            if self.results != ["Pass"]*4:
                raise ValueError("Retest each check. All four must pass.")
            if not (confirmed and self.retest.strip() and self.resolution.strip()):
                raise ValueError("Document the fix and retest result, then confirm a successful retest.")
            self.confirmed_state = self.snapshot()
        self.pause()
        self.outcome = outcome

    def report(self):
        return render(ticket(self))[0]


def export(session, folder):
    text, html = render(ticket(session))
    folder = Path(folder)
    folder.mkdir(exist_ok=True)
    target = folder / f"{session.incident}-{uuid4().hex[:8]}.txt"
    with target.open("x", encoding="utf-8") as stream:
        stream.write(text)
    try:
        with target.with_suffix(".html").open("x",encoding="utf-8") as stream:
            stream.write(html)
    except OSError:
        target.unlink(missing_ok=True)
        raise
    return target


def probe(name):
    if name == "Drive space":
        drive = Path.home().anchor if os.name == "nt" else "/"
        return f"{shutil.disk_usage(drive).free / 2**30:.1f} GiB free on home volume."
    if name == "IPv4 loopback":
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.bind(("127.0.0.1", 0))
            return "Local bind passed. LAN and internet access remain untested."
    if name == "Print spooler":
        if os.name != "nt":
            return "Available on Windows only."
        import ctypes
        path = ctypes.create_unicode_buffer(32768)
        if not ctypes.windll.kernel32.GetSystemDirectoryW(path, len(path)):
            return "System path unavailable."
        result = subprocess.run([str(Path(path.value) / "sc.exe"), "query", "Spooler"],
                                capture_output=True, timeout=3, creationflags=subprocess.CREATE_NO_WINDOW)
        if result.returncode == 0:
            for state in ("RUNNING", "STOPPED", "PAUSED"):
                if state.encode() in result.stdout:
                    return "Spooler: " + state.lower() + "."
        return "State unavailable. Review Services locally."
    raise ValueError("Unknown tool")
