"""
Combine the review layers of the task rewordings (RQ2) into one final decision per task.

Each rewording (outputs/rewordings.jsonl, from make_rewordings.py) is checked in three layers:
  layer 1  automatic checks  status / failed in outputs/rewordings.jsonl (examples, numbers, names, reworded)
  layer 2  Claude Opus 5.5   outputs/rewording_review_claude.csv (CSV: task_id, verdict, notes),
                             from the same original/reworded pairs as the Gemini packet
  layer 3  Gemini            outputs/rewording_review_gemini_code.txt (CSV: task_id, verdict, notes),
                             answered blind from outputs/rewording_review_gemini.md
                             (make_rewording_packet.py): no check status, no other verdicts
There is no human layer (outputs/rewording_review_sheet.csv / .html are no longer used).

Rule (a reworded prompt must not change the task, or RQ2 measures the change, not the wording):
  - drop if EITHER LLM reviewer (Claude, Gemini) says changed_meaning, even if the other disagrees;
  - drop if the examples check failed (the examples must be identical; this is objective);
  - otherwise use. The numbers / names / reworded checks alone never drop a task: they are
    rough text tests with many false alarms ("3" vs "three"), so the reviewers decide those.
Re-run this script whenever a layer changes; it rewrites the output from scratch.

Usage:   python make_final_rewording_review.py
Output:  outputs/rewording_review_final.csv
         task_id, auto_status, auto_failed, claude, claude_notes, gemini, gemini_notes, final, reason
Free: no API calls.
"""
import csv
import json
from collections import Counter

REWORDINGS = "outputs/rewordings.jsonl"
LAYER2 = "outputs/rewording_review_claude.csv"
LAYER3 = "outputs/rewording_review_gemini_code.txt"
OUT = "outputs/rewording_review_final.csv"
VERDICTS = {"same_meaning", "changed_meaning"}


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return {int(r["task_id"]): r for r in csv.DictReader(f)}


def verdict(value, where):
    v = (value or "").strip()
    if v not in VERDICTS:
        raise SystemExit(f"{where}: verdict {v!r} is not one of {sorted(VERDICTS)}")
    return v


def main():
    rows = [json.loads(l) for l in open(REWORDINGS, encoding="utf-8")]
    claude, gemini = read_csv(LAYER2), read_csv(LAYER3)
    ids = [r["task_id"] for r in rows]
    for name, layer in (("Claude", claude), ("Gemini", gemini)):
        missing, extra = set(ids) - set(layer), set(layer) - set(ids)
        if missing or extra:
            raise SystemExit(f"{name}: task ids don't match rewordings.jsonl "
                             f"(missing {sorted(missing)}, extra {sorted(extra)})")

    out = []
    for r in rows:
        t = r["task_id"]
        c = verdict(claude[t]["verdict"], f"Claude task {t}")
        g = verdict(gemini[t]["verdict"], f"Gemini task {t}")
        reasons = []
        if not r["reworded_prompt"]:
            reasons.append("no rewording")
        if "examples" in r["failed"]:
            reasons.append("examples changed")
        reasons += [f"{who} says changed_meaning" for who, v in
                    (("Claude", c), ("Gemini", g)) if v == "changed_meaning"]
        out.append({"task_id": t, "auto_status": r["status"], "auto_failed": " ".join(r["failed"]),
                    "claude": c, "claude_notes": claude[t].get("notes", ""),
                    "gemini": g, "gemini_notes": gemini[t].get("notes", ""),
                    "final": "drop" if reasons else "use", "reason": "; ".join(reasons)})

    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)

    final = Counter(o["final"] for o in out)
    agree = Counter((o["claude"], o["gemini"]) for o in out)
    print(f"tasks: {len(out)}  use: {final['use']}  drop: {final['drop']}")
    print(f"Claude vs Gemini: both same {agree[('same_meaning', 'same_meaning')]}, "
          f"both changed {agree[('changed_meaning', 'changed_meaning')]}, "
          f"only Claude changed {agree[('changed_meaning', 'same_meaning')]}, "
          f"only Gemini changed {agree[('same_meaning', 'changed_meaning')]}")
    for o in out:
        if o["final"] == "drop":
            print(f"   task {o['task_id']}: {o['reason']}")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
