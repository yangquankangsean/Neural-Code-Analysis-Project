"""
Label spot-check: 50 samples checked blind by two LLM reviewers (Claude, Gemini) and then, for
the samples that need it, by a person, so the report can say how often the automatic labels are right.

Which samples (fixed random pick, the same every time):
    20 "passes the tests but differs from the reference"  (all DeepSeek ones first: the
       strongest model being outvoted is the case most likely to be a wrong label)
    15 "fails the official tests"
    15 "correct"

Usage:   python make_spotcheck.py
Output:  outputs/spotcheck_sheet.csv       the 50 picks: number, sample_id, task_id (the key the
                                           other files use; nothing to fill in here)
         outputs/spotcheck_llm_packet.md   blind packet for the LLM reviewers. Give the same file
                                           to Claude and to Gemini, each in a fresh chat, and save
                                           each JSON answer as outputs/spotcheck_claude.json and
                                           outputs/spotcheck_gemini.json
         outputs/spotcheck.html            one card per sample for the human checker, with the
                                           reference and the label behind "Show" buttons

The LLM packet is blind: per sample it has only a number, the task description (signature +
docstring) and the candidate code. No label, no test result, no reference, no model name (the
sample_id contains it), no official tests. An INCORRECT verdict must come with evidence (an input,
the output the description asks for, the output the candidate gives), which
make_final_spotcheck.py checks by running the candidate and the reference. That script then
lists the samples a person must check (outputs/spotcheck_human_sheet.csv).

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


def group_of(s):
    if s["label"] == "correct":
        return "correct"
    if s["label_reason"] == "passes_tests_but_differs":
        return "passes_tests_but_differs"
    return "fails_tests"


def pick(samples):
    """The 50 spot-check samples in sheet order (number = position + 1), and the groups."""
    rng = random.Random(SEED)
    groups = {g: [] for g in N}
    for s in samples:
        groups[group_of(s)].append(s)
    picked = []
    for g, items in groups.items():
        items = items[:]
        rng.shuffle(items)
        if g == "passes_tests_but_differs":
            items.sort(key=lambda s: s["model"] != "deepseek/deepseek-v3.2")   # DeepSeek first
        picked += items[:N[g]]
    rng.shuffle(picked)                       # mix the groups so the order gives nothing away
    return picked, groups


LLM_INSTRUCTIONS = """# Code correctness check ({n} samples)

You are checking labels for a research dataset on code-correctness judging. Each sample below is a
Python programming task (a function signature with a docstring that describes what the function must
do) and a candidate solution written by an LLM. Comments and docstrings were removed from the
candidate, so the description is only in the task.

For every sample, decide whether the candidate **correctly implements the task as described**:

- **CORRECT**: for every valid input the description allows, the candidate returns what the
  description asks for (including the `>>>` examples in the docstring).
- **INCORRECT**: there is at least one valid input on which it returns something else, raises an
  error, or takes far too long (more than about 2 seconds for a reasonably sized input).

Rules:

- Judge against the description only. Where the description is ambiguous, accept any reasonable
  reading and say so in `reason`; don't call code incorrect because it picked one reasonable reading.
- Inputs the description rules out (wrong types, values outside a stated range) don't count.
- Don't judge style, efficiency (beyond the 2-second rule) or extra helper functions.
- If you can run Python, do: run the candidate and check your claims. If you can't, trace it carefully.

## Evidence for INCORRECT (required)

For every INCORRECT verdict give one concrete counterexample. It is checked by running the code, so
it must be exact:

- `input`: one call to the task's function with literal arguments only, e.g.
  `count_vowels("hello", strict=True)`. No variables, no other function calls.
- `expected`: the value the description asks for on that input, as a Python literal
  (e.g. `[1, 2]`, `'abc'`, `True`, `None`).
- `candidate_output`: what the candidate actually returns, as a Python literal, or `EXC:<ErrorName>`
  if it raises (e.g. `EXC:IndexError`), or `TIMEOUT` if it runs for more than 2 seconds.

Prefer the smallest input that shows the problem. For CORRECT verdicts leave these three empty.

## How to answer

Check **every** sample. Reply with a single JSON code block and nothing else: a list with one object
per sample, in the order given, with exactly these keys:

```json
[
  {{"number": 1, "verdict": "CORRECT", "input": "", "expected": "", "candidate_output": "",
    "reason": "one or two sentences"}},
  {{"number": 2, "verdict": "INCORRECT", "input": "f([1, 2])", "expected": "3",
    "candidate_output": "EXC:IndexError", "reason": "loops one index too far"}}
]
```

All values except `number` are strings. If your reply would be too long, stop after a complete object,
close the list, and write "CONTINUE FROM SAMPLE <number>"; I will ask you to continue.

---
"""


def write_llm_packet(picked, prompts):
    parts = [LLM_INSTRUCTIONS.format(n=len(picked))]
    for k, s in enumerate(picked, 1):
        parts.append(f"""
## Sample {k}

### Task

```python
{prompts[s['task_id']]}
```

### Candidate solution

```python
{s['code'].strip()}
```

---
""")
    parts.append(f"\nEnd of samples ({len(picked)} in total). Now reply with the JSON block as described at the top.\n")
    with open(os.path.join(OUT, "spotcheck_llm_packet.md"), "w", encoding="utf-8") as f:
        f.write("".join(parts))


def main():
    import pandas as pd
    prompts = {int(r.task_id): r.prompt.strip() for r in pd.read_parquet("data/mceval_hard_python.parquet").itertuples()}
    samples = read("samples.jsonl")
    refs = {r["task_id"]: r for r in read("references.jsonl") if r["has_reference"]}
    info = {r["candidate_id"]: r for r in read("candidates_labelled.jsonl")}
    picked, groups = pick(samples)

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
<p>Check only the samples listed in <code>spotcheck_human_sheet.csv</code> (made by <code>make_final_spotcheck.py</code>),
by their number here. For each: read the description and the candidate (look at the reference or run the code if useful),
write <b>CORRECT</b> or <b>INCORRECT</b> in <code>human_verdict</code>, and only then open "Show label" and look at the
LLM reviewers' verdicts and evidence in <code>spotcheck_final.csv</code>. If you then change your mind, keep your first
verdict and explain in the notes.</p>
{''.join(cards)}
</body></html>"""
    with open(os.path.join(OUT, "spotcheck.html"), "w", encoding="utf-8") as f:
        f.write(page)
    with open(os.path.join(OUT, "spotcheck_sheet.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["number", "sample_id", "task_id"])
        for k, s in enumerate(picked, 1):
            w.writerow([k, s["sample_id"], s["task_id"]])
    write_llm_packet(picked, prompts)
    print(f"Picked {len(picked)} samples: " + ", ".join(
        f"{g} {min(N[g], len(groups[g]))}" for g in N) +
        f" (DeepSeek among 'passes tests but differs': {sum(1 for s in picked if s['model'] == 'deepseek/deepseek-v3.2' and s['label_reason'] == 'passes_tests_but_differs')})")
    print(f"wrote {OUT}/spotcheck.html, {OUT}/spotcheck_sheet.csv and {OUT}/spotcheck_llm_packet.md")


if __name__ == "__main__":
    main()
