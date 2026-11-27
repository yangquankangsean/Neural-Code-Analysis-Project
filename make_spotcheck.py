"""
Make a spot-check sheet: 50 samples for two team members to check by hand, so the report
can say how often the automatic labels are right.

Which samples (fixed random pick, the same every time):
    20 "passes the tests but differs from the reference"  (all DeepSeek ones first: the
       strongest model being outvoted is the case most likely to be a wrong label)
    15 "fails the official tests"
    15 "correct"

Usage:   python make_spotcheck.py
Output:  outputs/spotcheck.html       open it in a browser: one card per sample
         outputs/spotcheck_sheet.csv  open in Excel / Google Sheets and fill in the verdicts

How to check (each checker on their own, without talking to each other first):
    1. Read the task description and the candidate solution (and the reference if useful;
       you may also run the code).
    2. Write CORRECT or INCORRECT in your column of the CSV BEFORE opening "Show label".
    3. Then open "Show label". If you disagree with it, say why in the notes.
Free: no API calls.
"""
import csv
import html
import json
import os
import random

from select_samples import strip_comments_and_docstrings

N = {"passes_tests_but_differs": 20, "fails_tests": 15, "correct": 15}
SEED = 7
OUT = "outputs"


def read(name):
    with open(os.path.join(OUT, name), encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def main():
    import pandas as pd
    prompts = {int(r.task_id): r.prompt.strip() for r in pd.read_parquet("data/mceval_hard_python.parquet").itertuples()}
    samples = read("samples.jsonl")
    refs = {r["task_id"]: r for r in read("references.jsonl") if r["has_reference"]}
    info = {r["candidate_id"]: r for r in read("candidates_labelled.jsonl")}

    rng = random.Random(SEED)
    groups = {"passes_tests_but_differs": [], "fails_tests": [], "correct": []}
    for s in samples:
        if s["label"] == "correct":
            groups["correct"].append(s)
        elif s["label_reason"] == "passes_tests_but_differs":
            groups["passes_tests_but_differs"].append(s)
        else:
            groups["fails_tests"].append(s)
    picked = []
    for g, items in groups.items():
        items = items[:]
        rng.shuffle(items)
        if g == "passes_tests_but_differs":
            items.sort(key=lambda s: s["model"] != "deepseek/deepseek-v3.2")   # DeepSeek first
        picked += items[:N[g]]
    rng.shuffle(picked)                       # mix the groups so the order gives nothing away

    cards = []
    for k, s in enumerate(picked, 1):
        i = info.get(s["sample_id"], {})
        try:
            ref_code = strip_comments_and_docstrings(refs[s["task_id"]]["reference_code"])
        except Exception:
            ref_code = refs[s["task_id"]]["reference_code"]
        diffs = "".join(
            f"<tr><td><code>{html.escape(d['input'])}</code></td><td><code>{html.escape(d['reference'])}</code></td>"
            f"<td><code>{html.escape(d['candidate'])}</code></td></tr>" for d in i.get("differences", []))
        diff_table = (f"<table><tr><th>Input</th><th>Reference returns</th><th>Candidate returns</th></tr>{diffs}</table>"
                      if diffs else "")
        test_err = html.escape(i.get("test_error", "") or "")
        cards.append(f"""
<section>
  <h2>#{k} &nbsp;<small>sample {html.escape(s['sample_id'])} · task {s['task_id']}</small></h2>
  <h3>Task description</h3><pre>{html.escape(prompts[s['task_id']])}</pre>
  <h3>Candidate solution</h3><pre>{html.escape(s['code'])}</pre>
  <details><summary>Reference solution (verified)</summary><pre>{html.escape(ref_code)}</pre></details>
  <details class="label"><summary>Show label (only after writing your verdict)</summary>
    <p><b>Automatic label: {s['label'].upper()}</b> — {html.escape(s['label_reason'])}
       · tests: {html.escape(s['test_status'])}{(' · ' + test_err) if test_err else ''}</p>
    {diff_table}
  </details>
</section>""")

    page = f"""<!doctype html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Label spot-check</title>
<style>
:root {{ --bg:#fafaf8; --fg:#1d1d1b; --card:#fff; --line:#ddd; --code:#f3f3f0; --accent:#8a4b00; }}
@media (prefers-color-scheme: dark) {{ :root {{ --bg:#171716; --fg:#e8e8e3; --card:#21211f; --line:#3a3a37; --code:#2a2a27; --accent:#f0b060; }} }}
body {{ background:var(--bg); color:var(--fg); font:15px/1.5 system-ui, sans-serif; max-width:900px; margin:0 auto; padding:16px; }}
section {{ background:var(--card); border:1px solid var(--line); border-radius:8px; padding:12px 16px; margin:16px 0; }}
h2 small {{ font-weight:normal; opacity:.7; font-size:.7em; }}
h3 {{ margin:.8em 0 .3em; font-size:1em; }}
pre {{ background:var(--code); padding:10px; border-radius:6px; overflow-x:auto; font-size:13px; }}
details {{ margin:.6em 0; }} summary {{ cursor:pointer; color:var(--accent); }}
table {{ border-collapse:collapse; font-size:13px; }} td, th {{ border:1px solid var(--line); padding:4px 8px; text-align:left; vertical-align:top; }}
</style></head><body>
<h1>Label spot-check ({len(picked)} samples)</h1>
<p>Each checker works alone. For every sample: read the description and the candidate (look at the reference or run the code if useful),
write <b>CORRECT</b> or <b>INCORRECT</b> in your column of <code>spotcheck_sheet.csv</code>, and only then open "Show label".
If you disagree with the automatic label, explain why in the notes.</p>
{''.join(cards)}
</body></html>"""
    with open(os.path.join(OUT, "spotcheck.html"), "w", encoding="utf-8") as f:
        f.write(page)
    with open(os.path.join(OUT, "spotcheck_sheet.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["number", "sample_id", "task_id", "checker_A_verdict", "checker_B_verdict", "notes"])
        for k, s in enumerate(picked, 1):
            w.writerow([k, s["sample_id"], s["task_id"], "", "", ""])
    print(f"Picked {len(picked)} samples: " + ", ".join(
        f"{g} {min(N[g], len(groups[g]))}" for g in N) +
        f" (DeepSeek among 'passes tests but differs': {sum(1 for s in picked if s['model'] == 'deepseek/deepseek-v3.2' and s['label_reason'] == 'passes_tests_but_differs')})")
    print(f"wrote {OUT}/spotcheck.html and {OUT}/spotcheck_sheet.csv")


if __name__ == "__main__":
    main()
