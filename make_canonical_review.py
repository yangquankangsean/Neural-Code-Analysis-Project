"""
Check the LLM-generated extra inputs against the professor's canonical solutions, and make a
review sheet for the inputs where the canonical solution and our reference disagree.

Why: LLMs are poor test generators, so the extra inputs (outputs/extra_inputs.jsonl) need checking.
Following the professor's suggestion, the canonical McEval-Hard solutions
(mceval_hard_w_canonical_.jsonl) are run on every input our labels are based on. Where the
canonical solution returns the same as our reference, the input is accepted. Where they differ,
a person decides why, using this sheet.

Usage:   python make_canonical_review.py
Output:  outputs/canonical_review.html        open in a browser: one card per task, grouped by reviewer
         outputs/canonical_review_sheet.csv   fill in the verdict (and notes) for each row
Free: no API calls (runs code locally, like run_tests.py).

Verdicts (one per CSV row):
    invalid_input    the input breaks the task's description (e.g. a list the task says is never empty,
                     dates in the wrong order): the input should be dropped
    reference_right  the input is valid and our reference's output is the right one
    canonical_right  the input is valid and the canonical output is the right one (our label is wrong)
    both_wrong       the input is valid but neither output is right
    ambiguous        the description doesn't say what should happen: treat it like invalid_input
"""
import csv
import html
import json
import os
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor

from build_references import UNCLEAR_OUTPUTS, entry_point, literal_calls, run_on_inputs
from select_samples import strip_comments_and_docstrings

CANONICAL = "mceval_hard_w_canonical_.jsonl"
OUT = "outputs"
REVIEWERS = ["A", "B", "C"]
WORKERS = 8


def read(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def main():
    canon = {r["id"]: r for r in read(CANONICAL)}
    refs = [r for r in read(os.path.join(OUT, "references.jsonl")) if r["has_reference"]]
    by_task = {r["task_id"]: r for r in refs}
    samples = read(os.path.join(OUT, "samples.jsonl"))

    def inputs_of(tid):
        name = entry_point(canon[tid]["prompt"])
        return name, [literal_calls(t, {name})[0] for t in by_task[tid]["compared_inputs"]]

    def run_canonical(tid):
        c = canon[tid]
        name, inputs = inputs_of(tid)
        return tid, run_on_inputs(c["prompt"], c["prompt"] + c["canonical_solution"], name, inputs)

    def run_sample(s):
        name, inputs = inputs_of(s["task_id"])
        return s["sample_id"], run_on_inputs(canon[s["task_id"]]["prompt"], s["code"], name, inputs)

    print(f"Running canonical solutions on the inputs of {len(refs)} tasks ...")
    with ThreadPoolExecutor(WORKERS) as pool:
        canon_out = dict(pool.map(run_canonical, by_task))

    # ---- input-level agreement ----
    rows, agree = [], Counter()
    for r in refs:
        co = canon_out[r["task_id"]]
        for i, (inp, src, ro) in enumerate(zip(r["compared_inputs"], r["compared_input_sources"],
                                               r["reference_outputs"])):
            c = "CANONICAL DID NOT RUN" if co is None else co[i]
            agree[(src, c == ro)] += 1
            if c != ro:
                rows.append({"task_id": r["task_id"], "input": inp, "source": src, "reference": ro, "canonical": c})

    # ---- which sample labels would change if the canonical solution were always right ----
    print(f"Running the {len(samples)} samples on the same inputs ...")
    with ThreadPoolExecutor(WORKERS) as pool:
        sample_out = dict(pool.map(run_sample, samples))
    flips = defaultdict(list)
    for s in samples:
        o, co = sample_out[s["sample_id"]], canon_out[s["task_id"]]
        if s["test_status"] != "pass" or o is None or co is None:
            new = "incorrect" if co is not None else s["label"]
        else:
            new = "incorrect" if any(co[i] not in UNCLEAR_OUTPUTS and o[i] != co[i] for i in range(len(co))) \
                else "correct"
        if new != s["label"]:
            flips[s["task_id"]].append((s, new))

    # ---- assign tasks to reviewers: biggest tasks first, each to whoever has the fewest rows ----
    per_task = defaultdict(list)
    for x in rows:
        per_task[x["task_id"]].append(x)
    load, owner = Counter({r: 0 for r in REVIEWERS}), {}
    for tid in sorted(per_task, key=lambda t: (-len(per_task[t]), t)):
        who = min(REVIEWERS, key=lambda r: (load[r], REVIEWERS.index(r)))
        owner[tid] = who
        load[who] += len(per_task[tid])
    order = sorted(per_task, key=lambda t: (REVIEWERS.index(owner[t]), t))
    n = 0
    for tid in order:
        for x in per_task[tid]:
            n += 1
            x["row"] = n

    # ---- CSV ----
    csv_path = os.path.join(OUT, "canonical_review_sheet.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["row", "reviewer", "task_id", "mceval_id", "input", "input_source", "reference_output",
                    "canonical_output", "labels_affected_in_task", "verdict", "notes"])
        for tid in order:
            for x in per_task[tid]:
                w.writerow([x["row"], owner[tid], tid, canon[tid]["task_id"], x["input"], x["source"],
                            x["reference"], x["canonical"], len(flips[tid]), "", ""])

    # ---- HTML ----
    def code(s):
        return f"<pre>{html.escape(s)}</pre>"

    cards = []
    for tid in order:
        r, c = by_task[tid], canon[tid]
        try:
            ref_code = strip_comments_and_docstrings(r["reference_code"])
        except SyntaxError:
            ref_code = r["reference_code"]
        table = "".join(
            f"<tr><td>{x['row']}</td><td><code>{html.escape(x['input'])}</code></td>"
            f"<td><code>{html.escape(str(x['reference']))}</code></td>"
            f"<td><code>{html.escape(str(x['canonical']))}</code></td></tr>" for x in per_task[tid])
        fl = "".join(f"<li><code>{html.escape(s['sample_id'])}</code>: now <b>{s['label']}</b>"
                     f" ({html.escape(s['label_reason'])}), would be <b>{new}</b></li>" for s, new in flips[tid])
        cards.append(f"""
<section id="task-{tid}">
  <h2>Task {tid} <small>{html.escape(c['task_id'])} · reviewer {owner[tid]} · rows {per_task[tid][0]['row']}–{per_task[tid][-1]['row']}</small></h2>
  <h3>Task description</h3>{code(c['prompt'].strip())}
  <h3>Inputs where they disagree</h3>
  <table><tr><th>Row</th><th>Input</th><th>Our reference returns</th><th>Canonical returns</th></tr>{table}</table>
  <details><summary>Canonical solution (professor)</summary>{code((c['prompt'] + c['canonical_solution']).strip())}</details>
  <details><summary>Our reference ({html.escape(r['reference_model'])}; {html.escape(r['reason'])})</summary>{code(ref_code)}</details>
  <details><summary>Sample labels that change if the canonical output is right ({len(flips[tid])})</summary><ul>{fl or '<li>none</li>'}</ul></details>
</section>""")

    gen = sum(v for (src, _), v in agree.items() if src == "extra")
    gen_ok = agree[("extra", True)]
    test = sum(v for (src, _), v in agree.items() if src == "tests")
    summary = (f"Canonical solutions agree with our references on {agree[('tests', True)]}/{test} original test inputs "
               f"and {gen_ok}/{gen} generated inputs ({gen_ok / gen:.1%}). "
               f"{len(rows)} disagreeing inputs in {len(per_task)} tasks; "
               f"{sum(len(v) for v in flips.values())} of {len(samples)} sample labels would change if the canonical "
               f"output were always right.")
    toc = " · ".join(f"<b>{who}</b>: " + ", ".join(f'<a href="#task-{t}">{t}</a>' for t in order if owner[t] == who)
                     + f" ({load[who]} rows)" for who in REVIEWERS)
    page = f"""<!doctype html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Generated-input review</title>
<style>
:root {{ --bg:#fafaf8; --fg:#1d1d1b; --card:#fff; --line:#ddd; --code:#f3f3f0; --accent:#8a4b00; }}
@media (prefers-color-scheme: dark) {{ :root {{ --bg:#171716; --fg:#e8e8e3; --card:#21211f; --line:#3a3a37; --code:#2a2a27; --accent:#f0b060; }} }}
body {{ background:var(--bg); color:var(--fg); font:15px/1.5 system-ui, sans-serif; max-width:980px; margin:0 auto; padding:16px; }}
section {{ background:var(--card); border:1px solid var(--line); border-radius:8px; padding:12px 16px; margin:16px 0; }}
h2 small {{ font-weight:normal; opacity:.7; font-size:.7em; }}
h3 {{ margin:.8em 0 .3em; font-size:1em; }}
pre {{ background:var(--code); padding:10px; border-radius:6px; overflow-x:auto; font-size:13px; }}
details {{ margin:.6em 0; }} summary {{ cursor:pointer; color:var(--accent); }} a {{ color:var(--accent); }}
table {{ border-collapse:collapse; font-size:13px; width:100%; }} td, th {{ border:1px solid var(--line); padding:4px 8px; text-align:left; vertical-align:top; }}
td code {{ white-space:pre-wrap; word-break:break-word; }}
</style></head><body>
<h1>Generated-input review</h1>
<p>{summary}</p>
<p>For each row, decide from the <b>task description</b> (run the code if useful) and write one verdict in
<code>canonical_review_sheet.csv</code>: <b>invalid_input</b> (the input breaks the description: drop it),
<b>reference_right</b>, <b>canonical_right</b>, <b>both_wrong</b>, or <b>ambiguous</b> (the description doesn't say).
Add a short reason in the notes, especially for canonical_right and both_wrong. The canonical solutions are not always right either.</p>
<p>{toc}</p>
{''.join(cards)}
</body></html>"""
    html_path = os.path.join(OUT, "canonical_review.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(page)
    print(summary)
    print("rows per reviewer: " + ", ".join(f"{r} {load[r]}" for r in REVIEWERS))
    print(f"wrote {html_path} and {csv_path}")


if __name__ == "__main__":
    main()
