"""
Variants step 2: reword each task description (RQ2), then make a sheet for two people to check them.

An LLM that is not a judge (Mistral Small 3.2) rewrites the docstring of each task that appears in
outputs/samples.jsonl: different words and sentences, same meaning. Only the new docstring is taken
from its answer; the imports and signature always stay exactly the original ones.

Automatic checks (a rewrite that fails one is retried once, then marked failed_checks):
    examples   the doctest examples (>>> lines and expected outputs) are unchanged
    numbers    the same numbers appear (constraints such as 0 <= n <= 1000 can't silently change)
    names      every parameter name the original mentions is still mentioned
    reworded   the text really changed (similarity to the original below MAX_SIMILARITY)
Then the meaning is reviewed in two more layers: Gemini, blind (make_rewording_packet.py ->
outputs/rewording_review_gemini.md, answer saved as outputs/rewording_review_gemini_code.txt), and two
team members (outputs/rewording_review.html / _sheet.csv). make_final_rewording_review.py combines the
layers into outputs/rewording_review_final.csv (drop a task if any reviewer says changed_meaning).
Re-running this script rewrites the review sheet: back up filled-in reviewer columns first.

Usage (from the project folder, venv active):
    python make_rewordings.py --dry-run      # no API calls: shows one prompt and the estimated cost
    export OPENROUTER_API_KEY="..."
    python make_rewordings.py --limit 3      # pilot: 3 tasks
    python make_rewordings.py                # every task in samples.jsonl (about 160 calls, ~$0.02)
Re-running is safe: answers are saved in outputs/rewordings_raw.jsonl and never paid for twice.

Outputs:
    outputs/rewordings_raw.jsonl        every API answer (task_id, attempt, reply, cost_usd, ...)
    outputs/rewordings.jsonl            one line per task: original_prompt, reworded_prompt, status, failed
    outputs/rewording_review.html       original and rewrite side by side, changed words highlighted
    outputs/rewording_review_sheet.csv  reviewer_1 / reviewer_2: same_meaning or changed_meaning (+ notes)
"""
import argparse
import ast
import csv
import difflib
import doctest
import html
import json
import os
import re
import sys
import threading
from concurrent.futures import ThreadPoolExecutor

MODEL = "mistralai/mistral-small-3.2-24b-instruct"
PRICE = (0.10, 0.30)          # fallback estimate only, USD per 1M tokens (in, out)
TEMPERATURES = [0.3, 0.7]     # attempt 1, and the retry if the automatic checks fail
MAX_TOKENS = 2000
MAX_SIMILARITY = 0.85         # difflib ratio of the docstrings; above this it is barely reworded
STOP_AT_USD = 0.25
WORKERS = 8
OUT = "outputs"

PROMPT = """Below is a Python function signature with a docstring that describes a programming task.

```python
{prompt}
```

Rewrite ONLY the docstring's description in different words and with different sentence structure, \
keeping exactly the same meaning:
- Keep every requirement, rule, constraint, number, edge case and parameter name. Do not add, remove, \
clarify or correct any information, even if the original seems unclear or wrong.
- Keep every example exactly as it is: lines starting with >>> (or ...) and the expected output lines \
under them must be copied character for character.
- Keep the same overall layout (e.g. Args/Returns/Example sections) and the language (English).

Reply with the complete function (signature and new docstring, no body) in a single ```python code block."""

FENCE = re.compile(r"```[ \t]*(?:python3?|py)?[ \t]*\n(.*?)(?:```|\Z)", re.S)
_lock = threading.Lock()


# ---------- docstrings -------------------------------------------------------------------
def docstring_node(code):
    """The string-literal node of the (only) function's docstring, or None."""
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return None
    fns = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    if not fns:
        return None
    body = fns[-1].body
    if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) \
            and isinstance(body[0].value.value, str):
        return body[0].value
    return None


def replace_docstring(original, reply_code):
    """The original prompt with its docstring literal replaced by the one in reply_code."""
    old, new = docstring_node(original), docstring_node(reply_code)
    if old is None or new is None:
        return None
    new_src = ast.get_source_segment(reply_code, new)
    lines = original.splitlines(keepends=True)
    # ast column offsets are in UTF-8 bytes; convert them for lines with non-ASCII text
    start = sum(len(l) for l in lines[:old.lineno - 1]) + len(lines[old.lineno - 1].encode()[:old.col_offset].decode())
    end = sum(len(l) for l in lines[:old.end_lineno - 1]) + len(lines[old.end_lineno - 1].encode()[:old.end_col_offset].decode())
    return original[:start] + new_src + original[end:]


def doc(code):
    node = docstring_node(code)
    return node.value if node is not None else ""


def examples(d):
    try:
        return [(e.source.strip(), e.want.strip()) for e in doctest.DocTestParser().get_examples(d)]
    except ValueError:
        return None


def prose(d):
    """The docstring without its doctest examples (what is actually reworded)."""
    return "\n".join(l for l in d.splitlines() if not l.strip().startswith((">>>", "...")))


def numbers(d):
    return sorted(re.findall(r"(?<![\w.])-?\d+(?:\.\d+)?", d))


def param_names(code):
    fn = [n for n in ast.parse(code).body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))][-1]
    a = fn.args
    return [p.arg for p in a.posonlyargs + a.args + a.kwonlyargs + [x for x in (a.vararg, a.kwarg) if x]]


def check(original, reworded):
    """List of failed automatic checks (empty = passed)."""
    if reworded is None:
        return ["no_docstring_in_reply"]
    try:
        ast.parse(reworded)
    except SyntaxError:
        return ["does_not_parse"]
    d0, d1 = doc(original), doc(reworded)
    failed = []
    if examples(d0) != examples(d1):
        failed.append("examples")
    if numbers(d0) != numbers(d1):
        failed.append("numbers")
    if any(re.search(rf"\b{re.escape(p)}\b", d0) and not re.search(rf"\b{re.escape(p)}\b", d1)
           for p in param_names(original)):
        failed.append("names")
    if difflib.SequenceMatcher(None, prose(d0), prose(d1)).ratio() > MAX_SIMILARITY:
        failed.append("reworded")
    return failed


# ---------- API ----------------------------------------------------------------------------
def make_client():
    from openai import OpenAI
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        sys.exit('Set your key first:  export OPENROUTER_API_KEY="..."')
    return OpenAI(base_url="https://openrouter.ai/api/v1", api_key=key, max_retries=3, timeout=120)


def ask(client, prompt, temperature):
    r = client.chat.completions.create(
        model=MODEL, messages=[{"role": "user", "content": PROMPT.format(prompt=prompt.strip())}],
        temperature=temperature, max_tokens=MAX_TOKENS,
        extra_body={"provider": {"sort": "price"}, "usage": {"include": True}})
    u = r.usage
    tin, tout = (u.prompt_tokens, u.completion_tokens) if u else (0, 0)
    cost = (u.model_extra or {}).get("cost") if u is not None else None
    if cost is None:
        cost = tin * PRICE[0] / 1e6 + tout * PRICE[1] / 1e6
    return {"reply": r.choices[0].message.content or "", "finish_reason": r.choices[0].finish_reason,
            "input_tokens": tin, "output_tokens": tout, "cost_usd": float(cost)}


def reply_code(reply):
    blocks = FENCE.findall(reply or "")
    return next((b for b in blocks if "def " in b), blocks[0] if blocks else reply or "")


# ---------- review sheet -------------------------------------------------------------------
def word_diff(a, b):
    """HTML of b with words that are not in a highlighted."""
    sa, sb = re.split(r"(\s+)", a), re.split(r"(\s+)", b)
    out = []
    for op, _, _, j1, j2 in difflib.SequenceMatcher(None, sa, sb).get_opcodes():
        chunk = html.escape("".join(sb[j1:j2]))
        out.append(chunk if op == "equal" else f"<mark>{chunk}</mark>")
    return "".join(out)


def write_review(rows):
    cards = []
    for r in rows:
        d0, d1 = doc(r["original_prompt"]), doc(r["reworded_prompt"] or "")
        status = r["status"] + (f" ({', '.join(r['failed'])})" if r["failed"] else "")
        cards.append(f"""
<section id="task-{r['task_id']}">
  <h2>Task {r['task_id']} <small>{html.escape(status)}</small></h2>
  <div class="cols"><div><h3>Original</h3><pre>{html.escape(d0)}</pre></div>
  <div><h3>Reworded (new words highlighted)</h3><pre>{word_diff(d0, d1) if d1 else '(none)'}</pre></div></div>
</section>""")
    page = f"""<!doctype html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Rewording review</title>
<style>
:root {{ --bg:#fafaf8; --fg:#1d1d1b; --card:#fff; --line:#ddd; --code:#f3f3f0; --mark:#ffe3a3; }}
@media (prefers-color-scheme: dark) {{ :root {{ --bg:#171716; --fg:#e8e8e3; --card:#21211f; --line:#3a3a37; --code:#2a2a27; --mark:#6b4f12; }} }}
body {{ background:var(--bg); color:var(--fg); font:15px/1.5 system-ui, sans-serif; max-width:1200px; margin:0 auto; padding:16px; }}
section {{ background:var(--card); border:1px solid var(--line); border-radius:8px; padding:12px 16px; margin:16px 0; }}
h2 small {{ font-weight:normal; opacity:.7; font-size:.7em; }} h3 {{ margin:.4em 0; font-size:1em; }}
.cols {{ display:grid; grid-template-columns:1fr 1fr; gap:12px; }} @media (max-width:800px) {{ .cols {{ grid-template-columns:1fr; }} }}
pre {{ background:var(--code); padding:10px; border-radius:6px; white-space:pre-wrap; font-size:13px; margin:0; }}
mark {{ background:var(--mark); color:inherit; }}
</style></head><body>
<h1>Rewording review ({len(rows)} tasks)</h1>
<p>Two people check every task, each on their own. In <code>rewording_review_sheet.csv</code> write
<b>same_meaning</b> or <b>changed_meaning</b> in your column. Changed meaning = any requirement, constraint, edge case
or example added, dropped, weakened or made more specific. Explain changed_meaning in the notes.</p>
{''.join(cards)}
</body></html>"""
    with open(os.path.join(OUT, "rewording_review.html"), "w", encoding="utf-8") as f:
        f.write(page)
    with open(os.path.join(OUT, "rewording_review_sheet.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["task_id", "status", "reviewer_1", "reviewer_2", "notes"])
        for r in rows:
            w.writerow([r["task_id"], r["status"], "", "", ""])


# ---------- main ---------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=None, help="only the first N tasks (pilot)")
    ap.add_argument("--all", action="store_true", help="all 227 tasks, not only those in samples.jsonl")
    ap.add_argument("--dry-run", action="store_true", help="no API calls: show one prompt and the cost estimate")
    ap.add_argument("--data", default="data/mceval_hard_python.parquet")
    args = ap.parse_args()

    import pandas as pd
    prompts = {int(r.task_id): r.prompt for r in pd.read_parquet(args.data).itertuples()}
    if args.all:
        task_ids = sorted(prompts)
    else:
        with open(os.path.join(OUT, "samples.jsonl"), encoding="utf-8") as f:
            task_ids = sorted({json.loads(l)["task_id"] for l in f if l.strip()})
    task_ids = task_ids[:args.limit]

    raw_path = os.path.join(OUT, "rewordings_raw.jsonl")
    raw = {}
    if os.path.exists(raw_path):
        with open(raw_path, encoding="utf-8") as f:
            for r in map(json.loads, f):
                raw[(r["task_id"], r["attempt"])] = r
    spent = sum(r["cost_usd"] for r in raw.values())

    if args.dry_run:
        chars = sum(len(PROMPT.format(prompt=prompts[t].strip())) for t in task_ids)
        est = chars / 4 * PRICE[0] / 1e6 + len(task_ids) * 400 * PRICE[1] / 1e6
        print(PROMPT.format(prompt=prompts[task_ids[0]].strip()))
        print(f"\n{len(task_ids)} tasks, {sum((t, 1) not in raw for t in task_ids)} not cached; "
              f"estimated cost ~${est:.3f} (+ retries), ${spent:.4f} spent so far")
        return

    client = None
    state = {"spent": spent}
    out = open(raw_path, "a", encoding="utf-8")

    def attempt(t, k):
        nonlocal client
        if (t, k) not in raw:
            if state["spent"] >= STOP_AT_USD:
                return None
            with _lock:
                if client is None:
                    client = make_client()
            try:
                r = ask(client, prompts[t], TEMPERATURES[k - 1])
            except Exception as e:
                print(f"  task {t}: {type(e).__name__}: {str(e)[:200]} (retried next run)")
                return None
            r.update(task_id=t, attempt=k, model=MODEL, temperature=TEMPERATURES[k - 1])
            with _lock:
                out.write(json.dumps(r) + "\n")
                out.flush()
                raw[(t, k)] = r
                state["spent"] += r["cost_usd"]
        return raw[(t, k)]

    def work(t):
        row = {"task_id": t, "original_prompt": prompts[t], "reworded_prompt": None,
               "status": "not_done", "failed": [], "attempts": 0}
        for k in range(1, len(TEMPERATURES) + 1):
            r = attempt(t, k)
            if r is None:
                return row
            reworded = replace_docstring(prompts[t], reply_code(r["reply"]))
            failed = check(prompts[t], reworded)
            row.update(reworded_prompt=reworded, failed=failed, attempts=k,
                       status="ok" if not failed else "failed_checks")
            if not failed:
                break
        return row

    try:
        with ThreadPoolExecutor(WORKERS) as pool:
            rows = list(pool.map(work, task_ids))
    finally:
        out.close()

    with open(os.path.join(OUT, "rewordings.jsonl"), "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    write_review([r for r in rows if r["reworded_prompt"]])
    from collections import Counter
    print(f"tasks: {len(rows)}  " + "  ".join(f"{k}: {v}" for k, v in Counter(r["status"] for r in rows).items()))
    for r in rows:
        if r["status"] == "failed_checks":
            print(f"   task {r['task_id']}: failed {', '.join(r['failed'])}")
    print(f"spent so far: ${state['spent']:.4f}" + (f"  (STOPPED at the ${STOP_AT_USD} limit)"
                                                    if state["spent"] >= STOP_AT_USD else ""))
    print(f"wrote {OUT}/rewordings.jsonl, {OUT}/rewording_review.html, {OUT}/rewording_review_sheet.csv")


if __name__ == "__main__":
    main()
