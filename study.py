"""Observer-operated timer for a future human study. Never invent missing data."""
import csv
import statistics
from pathlib import Path
from time import perf_counter
from cases import CASES

FILE=Path(__file__).parent/"study-v11.csv"
FIELDS=["pair","scenario","mode","total_s","missed","correct","report_s","diagnostic_s","complete","escalation"]


def collect():
    print("Observer only. Enter anonymous trial numbers. Do not enter names.")
    trial=int(input("Trial number (1 or greater): "))
    scene=int(input("Case number (1-15): "))
    mode=input("Mode (manual/assisted): ").strip()
    if mode not in ("manual","assisted") or trial<1 or not 1<=scene<=len(CASES):
        raise ValueError("Check trial, case and mode.")
    print(CASES[scene-1].title)
    if FILE.exists():
        with FILE.open(encoding="utf-8",newline="") as f:
            for row in csv.DictReader(f):
                if int(row["pair"])==trial and int(row["scenario"])==scene and row["mode"]==mode:
                    raise ValueError("Duplicate trial.")
    input("Press Enter when showing the case. ")
    start=perf_counter()
    input("Press Enter when report writing starts. ")
    reporting=perf_counter()
    input("Press Enter after the report is saved. ")
    end=perf_counter()
    missed=int(input("Required checks omitted before handoff (0-4): "))
    correct=int(input("Matches the independent answer key? (1=yes, 0=no): "))
    complete=int(input("Documented items matching rubric (0-4): "))
    escalation=int(input("Escalation matches key? (1=yes, 0=no): "))
    if complete not in range(5) or escalation not in (0,1):
        raise ValueError("Invalid rubric score.")
    if missed not in range(5) or correct not in (0,1):
        raise ValueError("Invalid score. No row saved.")
    new=not FILE.exists()
    with FILE.open("a",encoding="utf-8",newline="") as f:
        out=csv.writer(f)
        if new:
            out.writerow(FIELDS)
        out.writerow([trial,scene,mode,round(end-start,3),missed,correct,round(end-reporting,3),round(reporting-start,3),complete,escalation])


def summary():
    if not FILE.exists():
        return "No human trials recorded."
    with FILE.open(encoding="utf-8",newline="") as f:
        records=list(csv.DictReader(f))
    pairs={}
    for row in records:
        pairs.setdefault((row["pair"],row["scenario"]),{})[row["mode"]]=row
    matched=[x for x in pairs.values() if {"manual","assisted"}<=x.keys()]
    if not matched:
        return "No complete pairs."
    lines=[f"{len(matched)} matched pairs. Unmatched pairs excluded: {len(pairs)-len(matched)}."]
    for mode in ("manual","assisted"):
        rows=[x[mode] for x in matched]
        def mean(k):
            return statistics.mean(float(r[k]) for r in rows)
        lines.append(f"{mode}: mean {mean('total_s'):.1f}s total, {mean('missed'):.2f} missed, "
                     f"{mean('correct')*100:.1f}% accuracy, {mean('report_s'):.1f}s reporting, "
                     f"{mean('diagnostic_s'):.1f}s diagnosis, {mean('complete')/4:.0%} documentation, "
                     f"{mean('escalation'):.0%} correct escalation.")
    return "\n".join(lines)


if __name__=="__main__":
    import sys
    if "--record" in sys.argv:
        try:
            collect()
        except ValueError as e:
            raise SystemExit(str(e))
    print(summary())
