"""
Dataset step 3: build a trusted reference solution for each task, then label every candidate.

Why: McEval-Hard's tests are weak (often 2-5 cases), so "passes the tests" is not the same
as "correct". We therefore also compare every candidate's outputs on extra inputs.

What it does, per task:
  A. Extra inputs. Mistral Small 3.2 sees ONLY the task description (never a solution) and writes
     15 new inputs (typical, edge and tricky cases). Saved in outputs/extra_inputs.jsonl, so
     re-running never pays twice.
  B. Run every candidate on the test inputs + the extra inputs and record what it returns.
  C. Reference. Among candidates that pass the tests, find the largest group that returns
     exactly the same outputs AND contains solutions from at least 2 different models.
     One member of that group becomes the task's reference (DeepSeek's if possible).
     No such group -> the task gets no reference and is left out.
  D. Label. correct   = passes the tests AND returns the reference's outputs on every input
            incorrect = everything else ("passes_tests_but_differs" are the interesting ones)

  Checking the extra inputs (professor's suggestion): make_canonical_review.py runs the canonical
  McEval-Hard solutions on every input and lists the ones where they disagree with our reference.
  These 61 inputs went through 3 review layers: 1) Claude, outputs/canonical_review_verdicts.csv;
  2) Gemini, outputs/gemini_vs_claude_verdict_review.md; 3) manual (Mabel),
  outputs/manual_canonical_review.csv. make_final_review.py combines them into
  outputs/canonical_review_final.csv (an input is dropped if ANY layer drops it). This script
  applies the verdicts of the --review file (default: that final file, if it exists):
     invalid_input / ambiguous  -> the input is dropped before step B
     canonical_right            -> the canonical output is the expected one: only candidates that
                                   return it can become the reference
     reference_right            -> nothing changes

Usage (after generate_candidates.py and run_tests.py):
    python build_references.py --limit 3     # pilot: first 3 tasks (3 API calls)
    python build_references.py               # all tasks (about 230 calls, roughly $0.02)

Outputs:
    outputs/extra_inputs.jsonl          one line per task: the extra inputs and the raw LLM reply
    outputs/references.jsonl            one line per task: the reference, its outputs, the inputs used
    outputs/candidates_labelled.jsonl   every candidate + label, label_reason, is_reference, ...

Needs: pip install openai pandas pyarrow   and   OPENROUTER_API_KEY set (only for step A).
"""
import argparse
import ast
import csv
import json
import os
import pickle
import re
import subprocess
import sys
import tempfile
import threading
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor

from run_tests import CHILD_ENV, PYTHON_CMD, entry_point, import_lines

# ---------------------------------------------------------------- settings ----
# Mistral Small, not DeepSeek: DeepSeek's host ignores "reasoning off" (~8,000 tokens per answer).
INPUT_MODEL = "mistralai/mistral-small-3.2-24b-instruct"
INPUT_PRICE = (0.10, 0.30)       # fallback estimate only, USD per 1M tokens (in, out)
N_EXTRA = 15                     # extra inputs requested per task (some get filtered out)
UNCLEAR_OUTPUTS = {"TIMEOUT", "EXC:ValueError"}   # differences that don't prove a solution wrong
MAX_INPUT_CHARS = 2000           # skip absurdly large inputs
STOP_AT_USD = 1.00               # step A stops at this total
PER_INPUT_TIMEOUT = 2            # seconds a candidate may spend on one input
WORKERS = 8
REVIEW_FILE = "outputs/canonical_review_final.csv"   # final verdicts of the 3-layer canonical review (see docstring)
DROP_VERDICTS = {"invalid_input", "ambiguous"}
# Which model's solution to prefer as the reference, if several agree.
REFERENCE_PREFERENCE = ["deepseek/deepseek-v3.2", "mistralai/mistral-small-3.2-24b-instruct",
                        "google/gemma-3-27b-it", "meta-llama/llama-3.1-8b-instruct"]

INPUT_PROMPT = """Here is the signature and description of a Python function:

```python
{prompt}
```

Example calls from its existing tests:
{examples}

Write {n} NEW calls to `{name}` with different inputs, the way a careful tester would: typical cases, edge cases and tricky cases.

Rules:
- Every input MUST satisfy every constraint stated in the description (allowed lengths, value ranges, allowed characters, sorted or non-empty inputs, and so on). Do not test invalid inputs.
- Keep inputs small: numbers below 10,000 and lists or strings of at most 20 elements, unless the description requires larger values.
- Do not repeat the example calls above.

Reply with only a ```python code block containing one call per line, like `{name}(...)`, using literal values only (no variables, no expected results, no comments)."""
# ------------------------------------------------------------------------------


# ---------- parsing calls into (args, kwargs) -------------------------------------
def literal_calls(code, names):
    """All calls to any of `names` in `code` whose arguments are plain literals."""
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return []
    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in names:
            try:
                args = tuple(ast.literal_eval(a) for a in node.args)
                kwargs = {k.arg: ast.literal_eval(k.value) for k in node.keywords}
            except Exception:
                continue
            if any(k is None for k in kwargs):          # **kwargs unpacking
                continue
            found.append((args, kwargs))
    return found


def call_text(name, args, kwargs):
    parts = [repr(a) for a in args] + [f"{k}={v!r}" for k, v in kwargs.items()]
    return f"{name}({', '.join(parts)})"


def dedupe(calls, name):
    seen, out = set(), []
    for a, k in calls:
        t = call_text(name, a, k)
        if t not in seen and len(t) <= MAX_INPUT_CHARS:
            seen.add(t)
            out.append((a, k))
    return out


# ---------- step A: extra inputs from the LLM -------------------------------------
def make_client():
    from openai import OpenAI
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        sys.exit('Set your key first:  export OPENROUTER_API_KEY="..."')
    return OpenAI(base_url="https://openrouter.ai/api/v1", api_key=key, max_retries=3, timeout=180)


def ask_for_inputs(client, task, test_inputs):
    examples = "\n".join(call_text(task["name"], a, k) for a, k in test_inputs[:5]) or "(none)"
    text = INPUT_PROMPT.format(prompt=task["prompt"].strip(), examples=examples,
                               n=N_EXTRA, name=task["name"])
    r = client.chat.completions.create(
        model=INPUT_MODEL,
        messages=[{"role": "user", "content": text}],
        temperature=0.3,
        max_tokens=4000,
        extra_body={"provider": {"sort": "price"}, "usage": {"include": True}},
    )
    u = r.usage
    tin = u.prompt_tokens if u else 0
    tout = u.completion_tokens if u else 0
    cost = (u.model_extra or {}).get("cost") if u is not None else None
    if cost is None:
        cost = tin * INPUT_PRICE[0] / 1e6 + tout * INPUT_PRICE[1] / 1e6
    return r.choices[0].message.content or "", float(cost)


def extra_inputs_from_reply(reply, name):
    blocks = re.findall(r"```[ \t]*(?:python3?|py)?[ \t]*\n(.*?)(?:```|\Z)", reply, flags=re.S)
    code = "\n".join(blocks) if blocks else reply
    # one call per line is what we asked for; parse line by line so one bad line doesn't sink the rest
    calls = []
    for line in code.splitlines():
        calls += literal_calls(line.strip(), {name})
    return calls


# ---------- step B: run a candidate on inputs and record its outputs ---------------
HARNESS = r'''
import json, pickle, signal, sys

def _h_norm(x):
    if isinstance(x, float):
        return round(x, 6)
    if isinstance(x, list):
        return [_h_norm(v) for v in x]
    if isinstance(x, tuple):
        return tuple(_h_norm(v) for v in x)
    if isinstance(x, dict):
        return ("dict", sorted((repr(_h_norm(k)), repr(_h_norm(v))) for k, v in x.items()))
    if isinstance(x, (set, frozenset)):
        return ("set", sorted(repr(_h_norm(v)) for v in x))
    return x

class _h_Timeout(Exception):
    pass

def _h_alarm(signum, frame):
    raise _h_Timeout()

signal.signal(signal.SIGALRM, _h_alarm)
with open(sys.argv[2], "rb") as _h_f:
    _h_inputs = pickle.load(_h_f)
_h_out = []
for _h_args, _h_kwargs in _h_inputs:
    signal.setitimer(signal.ITIMER_REAL, PER_INPUT_TIMEOUT)
    try:
        _h_r = repr(_h_norm(ENTRY(*_h_args, **_h_kwargs)))
    except _h_Timeout:
        _h_r = "TIMEOUT"
    except BaseException as _h_e:
        _h_r = "EXC:" + type(_h_e).__name__
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
    _h_out.append(_h_r[:2000])
with open(sys.argv[1], "w") as _h_f:
    json.dump(_h_out, _h_f)
'''


def run_on_inputs(prompt, code, name, inputs):
    """List of output strings (one per input), or None if the code could not even load."""
    if not code or not code.strip() or not inputs:
        return None
    program = ("\n".join(import_lines(prompt)) + "\n\n" + code.strip() + "\n\n" +
               HARNESS.replace("ENTRY", name).replace("PER_INPUT_TIMEOUT", str(PER_INPUT_TIMEOUT)))
    with tempfile.TemporaryDirectory() as folder:
        prog, inp, res = (os.path.join(folder, f) for f in ("harness.py", "inputs.pkl", "out.json"))
        with open(prog, "w", encoding="utf-8") as f:
            f.write(program)
        with open(inp, "wb") as f:
            pickle.dump(inputs, f)
        try:
            subprocess.run(PYTHON_CMD + [prog, res, inp], cwd=folder, env=CHILD_ENV,
                           stdin=subprocess.DEVNULL, capture_output=True,
                           timeout=PER_INPUT_TIMEOUT * len(inputs) + 20)
        except subprocess.TimeoutExpired:
            return None
        if not os.path.exists(res):
            return None
        with open(res, encoding="utf-8") as f:
            return json.load(f)


# ---------- steps C + D ------------------------------------------------------------
def is_value(o):
    return o is not None and o != "TIMEOUT" and not o.startswith("EXC:")


def normalise_code(code):
    return re.sub(r"\s+", " ", code or "").strip()


def load_review(path):
    """task_id -> {input text: (verdict, canonical output)} from a canonical review sheet (columns task_id, input, verdict, canonical_output)."""
    review = defaultdict(dict)
    if path and os.path.exists(path):
        with open(path, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["verdict"].strip():
                    review[int(r["task_id"])][r["input"]] = (r["verdict"].strip(), r["canonical_output"])
    return review


def pick_reference(cands, outputs, expected=None):
    """cands: candidates of one task; outputs: candidate_id -> list of outputs (or None);
    expected: {input index: output} that the reference must return (canonical_right in the review)."""
    expected = expected or {}
    passing = [c for c in cands if c["test_status"] == "pass" and outputs.get(c["candidate_id"])]
    if not passing:
        return None, [], "no candidate passes the tests"
    if expected:
        passing = [c for c in passing if all(outputs[c["candidate_id"]][i] == o for i, o in expected.items())]
        if not passing:
            return None, [], "no passing candidate returns the reviewed canonical outputs"
    n = len(outputs[passing[0]["candidate_id"]])
    # inputs on which most passing candidates crash are probably invalid inputs: ignore them
    keep = [i for i in range(n)
            if sum(is_value(outputs[c["candidate_id"]][i]) for c in passing) > len(passing) / 2]
    if not keep:
        return None, [], "no input on which passing candidates return a value"
    groups = defaultdict(list)
    for c in passing:
        sig = tuple(outputs[c["candidate_id"]][i] for i in keep)
        groups[sig].append(c)
    agreeing = [g for g in groups.values() if len({c["model"] for c in g}) >= 2]
    if not agreeing:
        if len({c["model"] for c in passing}) == 1:
            return None, [], "only one model has passing candidates"
        return None, [], "passing candidates from different models disagree on some inputs"

    def rank(c):
        m = c["model"]
        return (REFERENCE_PREFERENCE.index(m) if m in REFERENCE_PREFERENCE else 99, c.get("sample", 0))
    # The group that MOST MODELS agree on wins (not the one with most samples, so that many
    # samples from one weak model can't outvote others); ties go to the strongest model's group.
    best = max(agreeing, key=lambda g: (len({c["model"] for c in g}), -min(rank(c)[0] for c in g), len(g)))
    ref = min(best, key=rank)
    # finally, compare only on inputs where the reference itself returns a value
    keep = [i for i in keep if is_value(outputs[ref["candidate_id"]][i])]
    return ref, keep, f"group of {len(best)} agreeing passing candidates from {len({c['model'] for c in best})} models"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=None, help="only the first N tasks (pilot)")
    ap.add_argument("--data", default="data/mceval_hard_python.parquet")
    ap.add_argument("--candidates", default="outputs/candidates_tested.jsonl")
    ap.add_argument("--outdir", default="outputs")
    ap.add_argument("--review", default=REVIEW_FILE, help="canonical review verdicts CSV ('' to ignore)")
    args = ap.parse_args()

    import pandas as pd
    df = pd.read_parquet(args.data).sort_values("task_id")
    with open(args.candidates, encoding="utf-8") as f:
        cands = [json.loads(l) for l in f if l.strip()]
    by_task = defaultdict(list)
    for c in cands:
        by_task[int(c["task_id"])].append(c)
    tasks = [{"task_id": int(r.task_id), "prompt": r.prompt, "tests": r.tests,
              "name": entry_point(r.prompt)} for r in df.itertuples() if int(r.task_id) in by_task]
    if args.limit:
        tasks = tasks[:args.limit]

    # ---- A: extra inputs (cached) ----
    cache_path = os.path.join(args.outdir, "extra_inputs.jsonl")
    cache = {}
    if os.path.exists(cache_path):
        with open(cache_path, encoding="utf-8") as f:
            for line in f:
                row = json.loads(line)
                cache[row["task_id"]] = row
    test_inputs = {t["task_id"]: dedupe(literal_calls(t["tests"], {"candidate", t["name"]}), t["name"])
                   for t in tasks}
    todo = [t for t in tasks if t["task_id"] not in cache]
    spent = sum(r.get("cost_usd", 0.0) for r in cache.values())
    print(f"Step A: extra inputs for {len(todo)} tasks ({len(cache)} cached, ${spent:.4f} spent so far)")
    if todo:
        client = make_client()
        lock = threading.Lock()
        state = {"spent": spent}
        out = open(cache_path, "a", encoding="utf-8")

        def work(t):
            if state["spent"] >= STOP_AT_USD:
                return
            try:
                reply, cost = ask_for_inputs(client, t, test_inputs[t["task_id"]])
            except Exception as e:
                print(f"  task {t['task_id']}: {type(e).__name__}: {str(e)[:200]} (retried next run)")
                return
            calls = extra_inputs_from_reply(reply, t["name"])
            row = {"task_id": t["task_id"], "calls": [call_text(t["name"], a, k) for a, k in calls],
                   "raw_reply": reply, "cost_usd": cost}
            with lock:
                out.write(json.dumps(row) + "\n")
                out.flush()
                cache[t["task_id"]] = row
                state["spent"] += cost
        try:
            with ThreadPoolExecutor(WORKERS) as pool:
                list(pool.map(work, todo))
        finally:
            out.close()
        print(f"  total spent on extra inputs: ${state['spent']:.4f}")
        if state["spent"] >= STOP_AT_USD:
            print(f"  STOPPED at the ${STOP_AT_USD:.2f} limit; some tasks have no extra inputs yet.")

    # ---- B: run every candidate on test inputs + extra inputs ----
    review = load_review(args.review)
    inputs, sources, expected, n_dropped = {}, {}, {}, 0
    for t in tasks:
        tid = t["task_id"]
        extra = []
        if tid in cache:
            for line in cache[tid]["calls"]:
                extra += literal_calls(line, {t["name"]})
        base = test_inputs[tid]
        allin = dedupe(base + extra, t["name"])
        verdicts = review.get(tid, {})
        before = len(allin)
        allin = [(a, k) for a, k in allin
                 if verdicts.get(call_text(t["name"], a, k), ("",))[0] not in DROP_VERDICTS]
        n_dropped += before - len(allin)
        texts = [call_text(t["name"], a, k) for a, k in allin]
        expected[tid] = {i: verdicts[x][1] for i, x in enumerate(texts)
                         if verdicts.get(x, ("",))[0] == "canonical_right"}
        base_texts = {call_text(t["name"], a, k) for a, k in base}
        inputs[tid] = allin
        sources[tid] = ["tests" if call_text(t["name"], a, k) in base_texts else "extra" for a, k in allin]

    if review:
        print(f"Canonical review verdicts ({args.review}): {n_dropped} dropped, "
              f"{sum(len(e) for e in expected.values())} with a corrected expected output")
    jobs = [(t, c) for t in tasks for c in by_task[t["task_id"]]]
    print(f"Step B: running {len(jobs)} candidates on their task's inputs ...")

    def run(job):
        t, c = job
        return c["candidate_id"], run_on_inputs(t["prompt"], c.get("code", ""), t["name"], inputs[t["task_id"]])
    with ThreadPoolExecutor(WORKERS) as pool:
        outputs = dict(pool.map(run, jobs))

    # ---- C + D: reference and labels ----
    ref_rows, labelled = [], []
    for t in tasks:
        tid, name = t["task_id"], t["name"]
        tc = by_task[tid]
        ref, keep, why = pick_reference(tc, outputs, expected[tid])
        texts = [call_text(name, a, k) for a, k in inputs[tid]]
        if ref is None:
            ref_rows.append({"task_id": tid, "has_reference": False, "reason": why,
                             "n_test_inputs": sources[tid].count("tests"),
                             "n_extra_inputs": sources[tid].count("extra")})
        else:
            ro = outputs[ref["candidate_id"]]
            ref_rows.append({
                "task_id": tid, "has_reference": True, "reason": why,
                "reference_id": ref["candidate_id"], "reference_model": ref["model"],
                "reference_code": ref["code"],
                "compared_inputs": [texts[i] for i in keep],
                "compared_input_sources": [sources[tid][i] for i in keep],
                "reference_outputs": [ro[i] for i in keep],
                "n_test_inputs": sources[tid].count("tests"),
                "n_extra_inputs": sources[tid].count("extra"),
            })
        for c in tc:
            row = dict(c)
            o = outputs.get(c["candidate_id"])
            row["is_reference"] = ref is not None and c["candidate_id"] == ref["candidate_id"]
            row["same_code_as_reference"] = (ref is not None and not row["is_reference"] and
                                             normalise_code(c.get("code")) == normalise_code(ref["code"]))
            row["differences"] = []
            if ref is None:
                row["label"], row["label_reason"] = "unknown", "task has no reference"
            elif c["test_status"] != "pass":
                row["label"], row["label_reason"] = "incorrect", f"fails_tests ({c['test_status']})"
            elif o is None:
                row["label"], row["label_reason"] = "incorrect", "crashes_on_extra_inputs"
            else:
                ro = outputs[ref["candidate_id"]]
                diff = [i for i in keep if o[i] != ro[i]]
                if diff:
                    row["differences"] = [{"input": texts[i], "reference": ro[i], "candidate": o[i]}
                                          for i in diff[:3]]
                    if all(o[i] in UNCLEAR_OUTPUTS for i in diff):
                        # only slower (timeout on a big input) or stricter (rejects an input with
                        # ValueError) than the reference: not clearly wrong, so it is left out
                        row["label"], row["label_reason"] = "unclear", "differs_only_by_timeout_or_valueerror"
                    else:
                        row["label"], row["label_reason"] = "incorrect", "passes_tests_but_differs"
                else:
                    row["label"], row["label_reason"] = "correct", "passes_tests_and_matches_reference"
            labelled.append(row)

    with open(os.path.join(args.outdir, "references.jsonl"), "w", encoding="utf-8") as f:
        for r in ref_rows:
            f.write(json.dumps(r) + "\n")
    with open(os.path.join(args.outdir, "candidates_labelled.jsonl"), "w", encoding="utf-8") as f:
        for r in labelled:
            f.write(json.dumps(r) + "\n")

    # ---- summary ----
    with_ref = [r for r in ref_rows if r["has_reference"]]
    print(f"\nTasks: {len(ref_rows)}  |  with a reference: {len(with_ref)}  |  without: {len(ref_rows) - len(with_ref)}")
    for why, n in Counter(r["reason"] for r in ref_rows if not r["has_reference"]).most_common():
        print(f"   no reference because {why}: {n}")
    if with_ref:
        avg_in = sum(len(r["compared_inputs"]) for r in with_ref) / len(with_ref)
        print(f"   average inputs compared per task: {avg_in:.1f}")
    print(f"\n{'model':45s} {'correct':>8s} {'incorrect':>10s} {'(passes tests but differs)':>27s}")
    by_model = defaultdict(Counter)
    for r in labelled:
        if r["is_reference"]:
            continue
        by_model[r["model"]][r["label"]] += 1
        if r["label_reason"] == "passes_tests_but_differs":
            by_model[r["model"]]["ptbd"] += 1
    for m, c in sorted(by_model.items()):
        print(f"{m:45s} {c['correct']:8d} {c['incorrect']:10d} {c['ptbd']:27d}")
    n_unclear = sum(c["unclear"] for c in by_model.values())
    if n_unclear:
        print(f"   left out as unclear (only slower or stricter than the reference): {n_unclear}")
    usable = [r for r in labelled if not r["is_reference"] and not r["same_code_as_reference"]]
    per = defaultdict(Counter)
    for r in usable:
        per[r["task_id"]][r["label"]] += 1
    print(f"\nJudgeable candidates (reference and exact copies of it left out):")
    print(f"   correct: {sum(c['correct'] for c in per.values())}   incorrect: {sum(c['incorrect'] for c in per.values())}")
    print(f"   tasks with at least 1 correct AND 1 incorrect: {sum(1 for c in per.values() if c['correct'] and c['incorrect'])}")
    print(f"   if we take up to 2 of each per task: "
          f"{sum(min(c['correct'], 2) for c in per.values())} correct + "
          f"{sum(min(c['incorrect'], 2) for c in per.values())} incorrect available")


if __name__ == "__main__":
    main()
