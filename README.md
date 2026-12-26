# IT Support Assistant · v1.1

A local Python desktop checklist for technicians who need to separate observations from suspected causes and hand over a useful ticket. The operator chooses every action. No accounts, cloud service, model calls or database.

![Synthetic camera case with one failed and one pending check](camera.png)

## Run on Windows

Use Python 3.10+ with Tcl/Tk 8.6. Extract the project to a writable folder. Run these commands in that folder.

```powershell
python -m tkinter
python app.py --demo
```

Close the Tk test window before starting the demo. Run `python app.py` for a blank workspace. No pip installation is required. Only optional screenshot capture uses Pillow. Windows is the tested platform.

## Operating guide

1. Choose one of five sections and a scenario. Each has four expected observations. Read **Resolution steps** for possible causes, permissions, instructions, actions, verification and escalation criteria.
2. Mark **Pass** only for observed expected behavior. Mark **Fail** for a mismatch. Click the same result to clear it to Pending. The first failure drives the next step. Record other evidence separately. Check an action box only when that action was performed.
3. Under **Commands & tools**, review the shell and interpretation before copying a command. Copy never executes it. Commands are fixed local queries. Permissions, Windows modules and device visibility vary. Do not elevate without approval. No device credentials are requested.
4. Describe findings, a tentative cause if known, work performed and the observed retest. Unknown observations remain pending. **Flag escalation** records a local handoff with findings, without sending it. Do not wait for all checks if an urgent escalation criterion is met.
5. Recheck failed items after an authorized correction. **Confirm successful retest** requires four passes, findings, resolution notes and an observed successful retest result. The technician attests to success. Editing evidence reopens the case.
6. **Export TXT + HTML** saves a versioned pair under `reports/`. **Open Report** opens the latest text export on Windows. **Open Reports Folder** locates its offline HTML companion for preview or Ctrl+P. Export again after edits. The incident ID persists until reset. Export before closing.

[Arabic walkthrough](GUIDE-AR.md) · [Escalation TXT](demo-report.txt) · [Escalation HTML](demo-report.html) · [Resolved TXT](sample-resolved.txt) · [Resolved HTML](sample-resolved.html)

Samples are scripted. Short generated durations do not represent human performance.

## Coverage
| Section | Cases | Built-in check |
|---|---|---|
| Network | Wired outage, DNS lookup, unstable Wi-Fi | Local IPv4 socket bind |
| Windows | App launch, slow PC, blank display | Free space on home volume |
| Printers | Stalled queue, offline printer, faded output | Read spooler state |
| IP cameras | Missing feed, suspected duplicate address, recording gap | Manual guide and commands only |
| Attendance | Missing events, offline terminal, recognition failure | Manual guide and commands only |

![Local command explanations](commands.png)
![Successful display retest](resolved.png)

## Architecture
- `cases.py` holds 15 decision cards and 60 expected observations with failure actions. `guides.py` provides corresponding investigation steps, role boundaries, verification, escalation and 15 command definitions.
- `app.py` and `panels.py` render Tk widgets. Each scenario owns an in-memory Session. `engine.py` enforces transitions, active time and allowlisted checks. The spooler query uses a fixed executable path and arguments.
- `tickets.py` generates both formats from one snapshot. Text is UTF-8. HTML escapes user input and requires no external assets. Timestamps use Riyadh UTC+03:00, independent of the Windows display zone.
- `study.py` is a separate observer tool. [Validation and trial cards](VALIDATION.md) · [Interview questions](INTERVIEW.md)

## Limits and privacy
This is a training and handover tool. No automatic remediation or root-cause confirmation. Built-in checks do not test the remote device. A successful bind does not prove network access. Command availability, localization and policy vary. Sessions do not survive exit. Reset discards the active scenario only. Free text is not automatically redacted or encrypted. Keep credentials, names, images, biometrics, device IDs and real addresses out of reports. Use an approved storage location and review both files before sharing. No ticketing system integration.

## Engineering evidence
112 automated tests passed on the development machine. Scripted Tk exercises covered all 15 scenarios. One participant completed a simulated comparison. [Unit results](tests.log) · [UI checks](ui-tests.log).

AI-assisted development was used for implementation, test design and documentation. The project owner manually exercised the original v1.0 interface and TXT workflow. The v1.1 results above describe automated checks.

## Single-user evaluation

In a **simulation with one participant**, 15 matched pairs covered the five support categories. Each pair used two distinct cases, one manual and one assisted. These are descriptive results from 30 written exercises, not workplace outcomes.

| Measure | Manual | Assisted | Relative reduction |
|---|---:|---:|---:|
| Incorrect or incomplete solutions | 10/15 | 8/15 | 20% |
| Mean ticket-writing time | 87.15 s | 71.95 s | 17.4% |
| Mean total time | 281.53 s | 253.26 s | 10.0% |

The number of checks without written evidence remained 31/60 in both modes. The median diagnosis was 1.57 seconds slower with the assistant. Ticket writing was slower in eight pairs despite a lower average. Results may reflect practice and order effects. One reviewer scored the answers. No causal or workforce productivity claim is warranted.

[Evaluation method and limitations](PERFORMANCE-RESULTS.md)
