"""Compare Mabel's and Darren's blind verdicts on the 61 disagreements.

  python compare_reviews.py review_mabel.csv review_darren.csv canonical_review_verdicts.csv

Prints agreement between you two (count and Cohen's kappa), lists the rows you must discuss,
and how often your agreed verdict matches Claude's draft. Writes canonical_review_verdicts_reviewed.csv:
a copy of Sean's file with `second_check` = your agreed verdict, or DISCUSS where you differ.
After discussing, replace each DISCUSS by hand (if you can't agree, write ambiguous)."""
import csv, sys, collections
VALID = {"invalid_input", "ambiguous", "canonical_right", "reference_right"}
fa, fb, fc = sys.argv[1:4]
def load(f):
    out = {}
    for r in csv.DictReader(open(f)):
        v = r["my_verdict"].strip().lower()
        if v not in VALID:
            sys.exit(f"{f} row {r['row']}: verdict '{v}' is empty or not one of {sorted(VALID)}")
        out[r["row"]] = v
    return out
a, b = load(fa), load(fb)
claude = list(csv.DictReader(open(fc)))
assert set(a) == set(b) == {r["row"] for r in claude}, "row sets differ"
n = len(a); agree = [k for k in a if a[k] == b[k]]
po = len(agree) / n
ca, cb = collections.Counter(a.values()), collections.Counter(b.values())
pe = sum(ca[v] * cb[v] for v in VALID) / n / n
kappa = (po - pe) / (1 - pe) if pe < 1 else 1.0
print(f"Reviewers agree on {len(agree)}/{n} rows ({po:.0%}); Cohen's kappa = {kappa:.2f}")
print(f"By task: agree on all rows in {sum(all(a[r['row']]==b[r['row']] for r in claude if r['task_id']==t) for t in {r['task_id'] for r in claude})} of {len({r['task_id'] for r in claude})} tasks")
dv = {r["row"]: r["verdict"] for r in claude}
print(f"Your agreed verdicts that match Claude's draft: {sum(a[k]==dv[k] for k in agree)}/{len(agree)}")
print("Rows to discuss:", sorted((k for k in a if a[k] != b[k]), key=int) or "none")
for r in claude:
    r["second_check"] = a[r["row"]] if a[r["row"]] == b[r["row"]] else "DISCUSS"
    r["reviewed_by"] = "Mabel + Darren (blind, independent)"
with open(fc.replace(".csv", "_reviewed.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, list(claude[0])); w.writeheader(); w.writerows(claude)
print("Final counts so far:", dict(collections.Counter(r["second_check"] for r in claude)))
