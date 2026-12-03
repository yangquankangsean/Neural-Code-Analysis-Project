"""
Combine the 3 layers of the canonical review into one final verdict per disputed input.

The 61 inputs where the canonical solution and our reference disagree (make_canonical_review.py)
were reviewed 3 times:
  layer 1  Claude          outputs/canonical_review_verdicts.csv
  layer 2  Gemini          outputs/gemini_vs_claude_verdict_review.md (a report, not a CSV: it lists
                           only the rows where Gemini differs from Claude; on all other rows Gemini
                           gave Claude's verdict. Those differences are copied into GEMINI_DIFFERS.)
  layer 3  manual (Mabel)  outputs/manual_canonical_review.csv

Rule (to keep false negatives down, i.e. correct code labelled incorrect because of a bad input):
  - if ANY layer says invalid_input or ambiguous, the input is dropped. The final verdict is
    invalid_input if any layer said so, otherwise ambiguous (both mean "drop" downstream).
  - otherwise all three keep the input: canonical_right / reference_right if all three agree,
    and ambiguous (drop) if they disagree on which output is right.

Usage:   python make_final_review.py
Output:  outputs/canonical_review_final.csv   (build_references.py applies this file by default)
Free: no API calls.
"""
import csv
from collections import Counter

LAYER1 = "outputs/canonical_review_verdicts.csv"
LAYER3 = "outputs/manual_canonical_review.csv"
OUT = "outputs/canonical_review_final.csv"
DROP = {"invalid_input", "ambiguous"}
KEEP = {"canonical_right", "reference_right"}

# Layer 2: rows where Gemini's verdict differs from Claude's (report sections 2 and 3).
GEMINI_DIFFERS = {
    **{r: "reference_right" for r in (43, 47)},                                     # section 2
    **{r: "ambiguous" for r in (28, 29, 30, 36, 37, 38, 39, 49, 50, 51, 52, 53,     # section 3
                                54, 55, 56, 57, 58, 59, 60, 61)},
}


def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def final_verdict(votes):
    """votes: {layer name: verdict} -> (final verdict, layers that drop the input)."""
    droppers = [k for k, v in votes.items() if v in DROP]
    if droppers:
        return ("invalid_input" if "invalid_input" in votes.values() else "ambiguous"), droppers
    kept = set(votes.values())
    return (kept.pop() if len(kept) == 1 else "ambiguous"), droppers


def main():
    l1, l3 = read(LAYER1), {r["row"]: r for r in read(LAYER3)}
    assert set(l3) == {r["row"] for r in l1}, "layer 1 and layer 3 cover different rows"
    rows = []
    for r in l1:
        m = l3[r["row"]]
        assert (m["task_id"], m["input"]) == (r["task_id"], r["input"]), f"row {r['row']} differs between layers"
        votes = {"claude": r["verdict"], "gemini": GEMINI_DIFFERS.get(int(r["row"]), r["verdict"]),
                 "manual": m["verdict"]}
        for v in votes.values():
            assert v in DROP | KEEP, f"row {r['row']}: unknown verdict {v!r}"
        verdict, droppers = final_verdict(votes)
        rows.append({k: r[k] for k in ("row", "task_id", "mceval_id", "input", "input_source",
                                       "reference_output", "canonical_output", "labels_affected_in_task")}
                    | {"claude_verdict": votes["claude"], "gemini_verdict": votes["gemini"],
                       "manual_verdict": votes["manual"], "verdict": verdict,
                       "dropped_by": "+".join(droppers), "unanimous": "yes" if len(set(
                           "drop" if v in DROP else v for v in votes.values())) == 1 else "no"})
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} inputs; final verdicts: {dict(Counter(r['verdict'] for r in rows))}")
    print(f"same outcome in all 3 layers: {sum(r['unanimous'] == 'yes' for r in rows)}/{len(rows)}")
    for r in rows:
        if r["unanimous"] == "no":
            print(f"  row {r['row']:>2} task {r['task_id']:>3}: claude {r['claude_verdict']}, gemini "
                  f"{r['gemini_verdict']}, manual {r['manual_verdict']} -> {r['verdict']}")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
