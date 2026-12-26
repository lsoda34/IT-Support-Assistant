# Validation · 26 December 2026

Run from the extracted directory in a writable location.

```powershell
python -B -m unittest discover -v
python -B ui_check.py
python -B study.py
```

The optional Windows command `python -B ui_check.py --capture` captures only the Tk application window using Pillow 11.2.1+ and replaces the demonstration screenshots. Use a test desktop.

## Results
- [112 tests passed](tests.log). 87 existing tests retained, including 60 single-failure paths and 15 recovery paths. Successful closure fixtures now include explicit resolution and retest evidence. 25 new tests include one per case across three statuses (45 paired exports in temporary folders) and 10 cross-cutting checks covering confirmation, modified records, midnight offset, timer pause, escaping, tools, actions, documentation and the study scorer.
- [Tk exercise](ui-tests.log) ran all cases with real controls, pending transitions, case switching, checkable actions, blocked and accepted closure, reopening and local export. Command clipboard and file launch targets were mocked to preserve the user's clipboard and desktop. The three local probes returned UI text. The 15 command names were found on this Windows installation. No fleet or live remote-device testing. Physical printing was not tested.
- The app records active diagnostic seconds from scenario selection until four observations or escalation. Switching away pauses it. Idle foreground time counts. Unrecorded checks are not proof of omissions. The four-field indicator measures presence only.

## Paired trial protocol
Use a separate observer and fictional data. Give both modes the same access, initial symptom and four required checks. Reveal individual facts only when requested. For manual trials supply ordinary local tools, vendor guidance and a blank ticket. In assisted trials add the app. Use the same observer clock and completion criteria in both modes. Alternate manual-first and assisted-first, then reverse A/B assignment across participants. Randomize order within these constraints. Do not reveal the key to participants.

| Case number | Matched variants A / B | Evidence for observer | Expected disposition |
|---|---|---|---|
| 6 Second display | Training desk A / B, blank second screen | Panel menu works, source differs from connected input, dock seated, two displays detected. Owner selects correct input. Test window visible twice. | Input mismatch, resolve after retest |
| 11 Suspected IP conflict | Training channel A / B repeatedly drops | Only one channel affected, duplicate register entry, current identity unavailable, drops recur. | Possible conflict, leave identity pending, escalate to Network / CCTV |
| 13 Missing clock events | Test shift A / B absent | Normal device health and time, sync overdue by two cycles, correct shift filter. | Suspected import delay, escalate to Attendance support |

Run `python study.py --record` once per attempt. Use the same anonymous pair ID and scenario number for the two modes. Start at symptom reveal, mark the transition to documentation after the diagnostic decision, stop on first saved report. Do not count UI clicks as evidence of actual checks.

- Count missed procedures out of four. Asking for unavailable evidence and documenting the limitation counts as an attempted check.
- Score the diagnosis as 1 only when it matches the key and preserves uncertainty. Score escalation independently as 1 for the appropriate decision and destination, including appropriate non-escalation.
- Award one point each for useful findings, a justified hypothesis or explicit uncertainty, a resolution or handoff action, and retest evidence or a documented reason it is pending. Divide by four. Empty boilerplate gets no credit.
- `python study.py` reports paired means and excludes unmatched attempts. Keep interrupted trials separate. The local study-v11.csv is excluded from publication. The separate single-user evaluation is summarized in README.md. No workplace results.
