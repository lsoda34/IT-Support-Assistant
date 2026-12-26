"""Local ticket rendering. No raw HTML supplied by the operator."""
from datetime import datetime, timedelta, timezone
from html import escape
from guides import GUIDES

RIYADH = timezone(timedelta(hours=3), "Asia/Riyadh")


def now():
    return datetime.now(RIYADH)


def ticket(s):
    s.validate()
    guide = GUIDES[s.case.title]
    checks = [f"[{r}] {c[0]}" for r,c in zip(s.results,s.case.checks)]
    actions = []
    for i, (_,action) in enumerate(s.case.checks):
        if s.results[i] == "Fail" or s.actions[i] or i in s.failed:
            actions.append(("[Done] " if s.actions[i] else "[Review] ") + action)
    previous = ", ".join(str(i+1) for i in sorted(s.failed))
    fields = [
        ("Incident ID",s.incident),
        ("Exported · Asia/Riyadh",now().isoformat(timespec="seconds")),
        ("Started · Asia/Riyadh",s.started.isoformat(timespec="seconds") if s.started else "Not started"),
        ("Category",s.case.area),("Scenario",s.case.title),("Status",s.outcome),
        ("Diagnostic duration",f"{s.duration():.1f} s" + (" (in progress)" if s.running else "")),
        ("Checks recorded",f"{s.done}/4"),
        ("Unrecorded checks",str(4-s.done)),
        ("Diagnostic results","\n".join(checks)),
        ("Checks ever marked Fail",previous or "None recorded"),
        ("Suspected root cause",s.cause.strip() or "Undetermined"),
        ("Possible causes · unconfirmed",guide.causes),
        ("Recommended actions","\n".join(actions) or s.triage()[1]),
        ("Technician findings",s.notes.strip()),
        ("Resolution notes",s.resolution.strip()),
        ("Verification procedure",guide.verify),
        ("Retest results",s.retest.strip()),
        ("Successful retest confirmed","Yes" if s.outcome=="Resolved" else "No"),
        ("Escalation criteria",guide.escalate),
        ("Escalation contact",s.case.owner),
        ("Documentation completeness",f"{s.completeness()}/4 narrative fields filled")
    ]
    return [(k,v or "Not recorded") for k,v in fields]


def render(fields):
    text = "IT SUPPORT  /  CASE REPORT   v1.1\n\n" + "".join(f"{k}: {v}\n" for k,v in fields)
    body = "".join(f'<div><dt>{escape(k)}</dt><dd dir="auto">{escape(v)}</dd></div>' for k,v in fields)
    html = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>Incident report</title><style>
body{font:15px/1.45 'Segoe UI',sans-serif;color:#132b45;background:#f1f5fa;margin:0}
main{max-width:850px;margin:2em auto;background:white;padding:2em}
header{border-bottom:4px solid #08776d}h1{margin:0 0 .4em}
small,dt{color:#08776d;font-weight:bold}div{display:grid;grid-template-columns:32% 1fr;
break-inside:avoid;border-bottom:1px solid #d9e4ec;padding:.55em 0}
dd{white-space:pre-wrap;margin:0;overflow-wrap:anywhere;unicode-bidi:plaintext}
@media(max-width:560px){div{display:block}main{margin:0;padding:1em}}
@media print{body{background:white;font-size:10pt}main{margin:0;padding:0}div{padding:.25em 0}}
</style><main><header><small>IT SUPPORT ASSISTANT &nbsp; / &nbsp; 1.1</small>
<h1>Incident report</h1></header><dl>""" + body + "</dl><small>Local handover · Review before attaching</small></main></html>"
    return text,html
