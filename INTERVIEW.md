# Demonstration and interview notes

**60-second demonstration.** Open `python app.py --demo`. Point out the difference between a failed check and an unknown one. Show the escalation owner for conflicting address records, flag the case, export the report and explain why it contains one pending check. Open a different category and return to the original case. Do not display real device details.

**What problem does this address?** A handoff can lose the distinction between a negative test and a test nobody ran. The report records Pass, Fail or Pending explicitly.

**Why Python and Tk?** The app needs an easy-to-run desktop checklist on a local computer. Keeping the decision logic independent of the UI also makes automated tests possible without displaying a window.

**Does a passing loopback test prove internet connectivity?** No. It checks only that a local UDP socket can bind. A technician still needs to investigate the adapter, gateway and service path.

**What if several checks fail?** The UI presents the first failure in catalog order. The report includes guidance for every failed observation. A technician decides which finding is causal.

**How was it tested?** The 87 engine tests included each single failure and each all-pass path. Widget checks covered all 15 scenarios. The first run exposed a filename collision that was fixed. A single-user simulation is summarized in README.md.

**Where did AI help?** AI assisted with implementation, test creation and documentation. Before an interview, run the demo, inspect how a case progresses and describe only what you personally understand and verified.

## Suggested CV lines

Use under personal projects after reviewing the code and running the demo. Select one line matching the role.

- IT Support Assistant — AI-assisted Python/Tkinter prototype with 15 troubleshooting scenarios across five support areas, interactive checks and local escalation reports.
- The project includes 112 passing automated tests covering triage paths, validation and report export, plus desktop checks across 15 scenarios.

Do not claim solo development, measured time savings, a live enterprise rollout or proven human diagnostic accuracy.


**Why require another confirmation after four passes?** Checklist results are point observations. The original workflow can still fail. The operator documents the action and observed retest, then explicitly confirms recovery.

**What does the timer measure?** Time active in this scenario until all checks are recorded or it is escalated. Switching away pauses it. It cannot distinguish idle time in an open scenario. The paired experiment uses a separate observer clock.

**What changed in 1.1?** 25 additional tests exercise report pairs, timing, action state, the study rubric and closure safeguards. No human speed, accuracy or productivity claim follows from 112 passing software tests.
