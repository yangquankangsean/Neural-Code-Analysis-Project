"""
Combine the review layers of the task rewordings (RQ2) into one final decision per task.

Each rewording (outputs/rewordings.jsonl, from make_rewordings.py) is checked in layers:
  layer 1  automatic checks  status / failed in outputs/rewordings.jsonl (examples, numbers, names, reworded)
  layer 2  Gemini            outputs/rewording_review_gemini_code.txt (CSV: task_id, verdict, notes),
                             answered blind from outputs/rewording_review_gemini.md
                             (make_rewording_packet.py): no check status, no other verdicts
  layer 3  two people        reviewer_1 / reviewer_2 in outputs/rewording_review_sheet.csv,
                             from outputs/rewording_review.html (they don't see Gemini's verdicts)

Rule (a reworded prompt must not change the task, or RQ2 measures the change, not the wording):
  - drop if ANY reviewer (Gemini, reviewer_1, reviewer_2) says changed_meaning;
  - drop if the examples check failed (the examples must be identical; this is objective);
  - otherwise use. The numbers / names / reworded checks alone never drop a task: they are
    rough text tests with many false alarms ("3" vs "three"), so a reviewer decides those.
Blank reviewer columns are allowed (not reviewed yet); the summary says how many are missing.
Re-run this script whenever a layer changes; it rewrites the output from scratch.

Usage:   python make_final_rewording_review.py
Output:  outputs/rewording_review_final.csv
         task_id, auto_status, auto_failed, gemini, gemini_notes, reviewer_1, reviewer_2, notes, final, reason
Free: no API calls.
"""
import csv
import json
from collections import Counter

REWORDINGS = "outputs/rewordings.jsonl"
LAYER2 = "outputs/rewording_review_gemini_code.txt"
LAYER3 = "outputs/rewording_review_sheet.csv"
OUT = "outputs/rewording_review_final.csv"
VERDICTS = {"same_meaning", "changed_meaning"}


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return {int(r["task_id"]): r for r in csv.DictReader(f)}


def verdict(value, where):
    v = (value or "").strip()
    if v and v not in VERDICTS:
        raise SystemExit(f"{where}: verdict {v!r} is not one of {sorted(VERDICTS)}")
    return v


def main():
    rows = [json.loads(l) for l in open(REWORDINGS, encoding="utf-8")]
    gemini, sheet = read_csv(LAYER2), read_csv(LAYER3)
    ids = [r["task_id"] for r in rows]
    for name, layer in (("Gemini", gemini), ("review sheet", sheet)):
        missing, extra = set(ids) - set(layer), set(layer) - set(ids)
        if missing or extra:
            raise SystemExit(f"{name}: task ids don't match rewordings.jsonl "
                             f"(missing {sorted(missing)}, extra {sorted(extra)})")

    out = []
    for r in rows:
        t = r["task_id"]
        g = verdict(gemini[t]["verdict"], f"Gemini task {t}")
        h1 = verdict(sheet[t]["reviewer_1"], f"reviewer_1 task {t}")
        h2 = verdict(sheet[t]["reviewer_2"], f"reviewer_2 task {t}")
        reasons = []
        if not r["reworded_prompt"]:
            reasons.append("no rewording")
        if "examples" in r["failed"]:
            reasons.append("examples changed")
        reasons += [f"{who} says changed_meaning" for who, v in
                    (("Gemini", g), ("reviewer_1", h1), ("reviewer_2", h2)) if v == "changed_meaning"]
        out.append({"task_id": t, "auto_status": r["status"], "auto_failed": " ".join(r["failed"]),
                    "gemini": g, "gemini_notes": gemini[t].get("notes", ""),
                    "reviewer_1": h1, "reviewer_2": h2, "notes": sheet[t].get("notes", ""),
                    "final": "drop" if reasons else "use", "reason": "; ".join(reasons)})

    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)

    final = Counter(o["final"] for o in out)
    print(f"tasks: {len(out)}  use: {final['use']}  drop: {final['drop']}")
    for o in out:
        if o["final"] == "drop":
            print(f"   task {o['task_id']}: {o['reason']}")
    for who in ("gemini", "reviewer_1", "reviewer_2"):
        n = sum(1 for o in out if not o[who])
        if n:
            print(f"   {who}: {n} of {len(out)} tasks not reviewed yet")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
