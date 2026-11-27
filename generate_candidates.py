"""
Dataset step 1: ask several models that are NOT our judges to solve every McEval-Hard task.

Each model writes SAMPLES_PER_MODEL solutions per task. Weaker models (Llama 3.1 8B) give
us mostly wrong solutions, the stronger one (DeepSeek V3.2) mostly right ones, so we get
both kinds. Whether a solution is actually right is decided later by running the tests
(run_tests.py), not by trusting the model.

Usage (from the project folder, with the venv active):
    export OPENROUTER_API_KEY="..."            # never paste the key into this file
    python generate_candidates.py --limit 3    # pilot: first 3 tasks only (24 calls)
    python generate_candidates.py              # all 227 tasks (about 1,800 calls)

Re-running is safe: finished calls are skipped, so after a crash or Ctrl+C just run it again.
The script stops by itself once the total cost reaches STOP_AT_USD.

Output: outputs/candidates.jsonl, one solution per line:
    candidate_id, task_id, model, sample, code, raw_response, provider,
    input_tokens, output_tokens, cost_usd, finish_reason

Needs:  pip install openai pandas pyarrow
"""
import argparse
import ast
import json
import os
import re
import sys
import threading
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor

# ---------------------------------------------------------------- settings ----
# Four families, none of them Qwen or OpenAI (our judges' families), from weak to strong.
# "price" = (input, output) USD per 1M tokens, upper end of what OpenRouter listed on
# 18 Nov 2026. It is only used if OpenRouter does not report the exact cost of a call.
MODELS = {
    "meta-llama/llama-3.1-8b-instruct":         {"price": (0.05, 0.08), "extra": {}},
    "google/gemma-3-27b-it":                    {"price": (0.10, 0.45), "extra": {}},
    "mistralai/mistral-small-3.2-24b-instruct": {"price": (0.10, 0.30), "extra": {}},
    # DeepSeek's host ignores "reasoning off" and thinks for ~8,000 tokens per answer, so it
    # costs ~35x more per call than the others: we ask it for only 1 solution per task.
    "deepseek/deepseek-v3.2":                   {"price": (0.29, 0.43), "samples": 1,
                                                 "extra": {"reasoning": {"enabled": False}}},
}
SAMPLES_PER_MODEL = 2      # solutions per model per task (unless a model sets its own "samples")
TEMPERATURE = 0.8          # some randomness, so the two samples differ
MAX_TOKENS = 1500          # hard cap on each answer's length (and cost)
STOP_AT_USD = 2.00         # stop generating at this total; the judges need the rest of the $10
WORKERS = 8                # requests sent at the same time

PROMPT_TEMPLATE = """Complete the following Python function so that it does what its docstring describes.

```python
{prompt}
```

Reply with the complete function, including its signature and any imports it needs, in a single ```python code block. Use only the Python standard library. Do not include example usage, tests or explanations."""
# ------------------------------------------------------------------------------


def entry_point(prompt):
    return re.search(r"^def\s+(\w+)", prompt, flags=re.M).group(1)


FENCE = re.compile(r"```[ \t]*(?:python3?|py)?[ \t]*\n(.*?)(?:```|\Z)", re.S)


def extract_code(text, name):
    """Take the code block that defines the requested function."""
    blocks = FENCE.findall(text or "")
    if not blocks and "def " in (text or ""):
        blocks = [text]                       # model answered with bare code
    for b in blocks:
        if re.search(r"^\s*def\s+%s\s*\(" % re.escape(name), b, flags=re.M):
            return clean_code(b, name)
    return ""


def clean_code(code, name):
    """Remove top-level example usage (prints, `if __name__ == "__main__":` blocks,
    loops, input()), keeping imports, functions, classes and constants."""
    code = code.strip()
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return code                           # keep it; the tests will mark it "error"

    def harmless_assign(node):
        calls = {n.func.id for n in ast.walk(node)
                 if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
        return not calls & {"input", "print", "open", name}

    keep = [n for n in tree.body
            if isinstance(n, (ast.Import, ast.ImportFrom, ast.FunctionDef,
                              ast.AsyncFunctionDef, ast.ClassDef))
            or (isinstance(n, (ast.Assign, ast.AnnAssign)) and harmless_assign(n))]
    if len(keep) == len(tree.body):
        return code
    lines = code.splitlines()
    parts = []
    for n in keep:
        start = min([n.lineno] + [d.lineno for d in getattr(n, "decorator_list", [])]) - 1
        parts.append("\n".join(lines[start:n.end_lineno]))
    return "\n\n".join(parts)


def call_model(client, model, prompt_text):
    cfg = MODELS[model]
    r = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt_text}],
        temperature=TEMPERATURE,
        max_tokens=MAX_TOKENS,
        extra_body={
            "provider": {"sort": "price"},    # cheapest host; may fall back to another if it is down
            "usage": {"include": True},       # ask OpenRouter for the exact cost of the call
            **cfg["extra"],
        },
    )
    u = r.usage
    tin = u.prompt_tokens if u else 0
    tout = u.completion_tokens if u else 0
    cost = (u.model_extra or {}).get("cost") if u is not None else None
    if cost is None:
        pin, pout = cfg["price"]
        cost = tin * pin / 1e6 + tout * pout / 1e6
    return {
        "text": r.choices[0].message.content or "",
        "provider": (r.model_extra or {}).get("provider", ""),
        "input_tokens": tin,
        "output_tokens": tout,
        "cost_usd": float(cost),
        "finish_reason": r.choices[0].finish_reason,
    }


def make_client():
    from openai import OpenAI
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        sys.exit('Set your key first:  export OPENROUTER_API_KEY="..."')
    return OpenAI(base_url="https://openrouter.ai/api/v1", api_key=key, max_retries=3, timeout=120)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=None, help="only the first N tasks (for a pilot)")
    ap.add_argument("--models", nargs="*", default=None, help="only these model slugs")
    ap.add_argument("--samples", type=int, default=None,
                    help="solutions per task for the chosen models (e.g. 6 to top up from 2 to 6)")
    ap.add_argument("--workers", type=int, default=WORKERS, help="requests sent at the same time")
    ap.add_argument("--data", default="data/mceval_hard_python.parquet")
    ap.add_argument("--out", default="outputs/candidates.jsonl")
    args = ap.parse_args()

    import pandas as pd
    df = pd.read_parquet(args.data).sort_values("task_id")
    if args.limit:
        df = df.head(args.limit)
    tasks = [{"task_id": int(r.task_id), "prompt": r.prompt, "name": entry_point(r.prompt)}
             for r in df.itertuples()]
    models = args.models or list(MODELS)

    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    done, spent = set(), 0.0
    if os.path.exists(args.out):
        # An interrupted run can leave a half-written or duplicated line: drop those.
        good, bad = [], 0
        with open(args.out, encoding="utf-8") as f:
            raw = f.read()
        for line in raw.splitlines():
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                bad += 1
                continue
            if row["candidate_id"] in done:
                bad += 1
                continue
            done.add(row["candidate_id"])
            spent += row.get("cost_usd", 0.0)
            good.append(line)
        if bad or (raw and not raw.endswith("\n")):
            with open(args.out, "w", encoding="utf-8") as f:
                f.write("".join(l + "\n" for l in good))
            print(f"Cleaned {args.out}: removed {bad} broken or duplicate line(s).")

    def cid(t, m, k):
        return f"{t['task_id']}-{m.split('/')[-1]}-{k}"

    def n_samples(m):
        if args.samples:
            return args.samples
        return MODELS.get(m, {}).get("samples", SAMPLES_PER_MODEL)

    jobs = [(t, m, k) for t in tasks for m in models for k in range(n_samples(m))
            if cid(t, m, k) not in done]
    print(f"{len(done)} solutions already saved (${spent:.4f} spent). "
          f"{len(jobs)} calls to make. Will stop at ${STOP_AT_USD:.2f}.")
    if not jobs:
        return

    client = make_client()
    lock = threading.Lock()
    state = {"spent": spent, "new": 0, "new_cost": 0.0, "stopped": False}
    errors = defaultdict(list)

    out = open(args.out, "a", encoding="utf-8")

    def work(job):
        t, m, k = job
        if state.get("halt"):
            return
        if state["spent"] >= STOP_AT_USD:
            state["stopped"] = True
            return
        try:
            res = call_model(client, m, PROMPT_TEMPLATE.format(prompt=t["prompt"].strip()))
        except Exception as e:                # keep going; this call is retried on the next run
            with lock:
                errors[m].append(f"task {t['task_id']}: {type(e).__name__}: {e}")
            return
        row = {
            "candidate_id": cid(t, m, k), "task_id": t["task_id"], "model": m, "sample": k,
            "code": extract_code(res["text"], t["name"]), "raw_response": res["text"],
            "provider": res["provider"], "input_tokens": res["input_tokens"],
            "output_tokens": res["output_tokens"], "cost_usd": res["cost_usd"],
            "finish_reason": res["finish_reason"],
        }
        with lock:
            out.write(json.dumps(row) + "\n")
            out.flush()
            state["spent"] += res["cost_usd"]
            state["new"] += 1
            state["new_cost"] += res["cost_usd"]
            if state["new"] % 50 == 0:
                print(f"  {state['new']}/{len(jobs)} done, total spent ${state['spent']:.4f}")

    pool = ThreadPoolExecutor(args.workers)
    try:
        list(pool.map(work, jobs))
    except KeyboardInterrupt:
        state["halt"] = True                  # queued calls are skipped, running ones finish
        print("\nStopping (finishing the calls already sent) ... run the script again to continue.")
    finally:
        pool.shutdown(wait=True, cancel_futures=True)
        out.close()

    print(f"\nNew solutions saved: {state['new']}  |  cost of this run: ${state['new_cost']:.4f}"
          f"  |  total spent on generation: ${state['spent']:.4f}")
    if state["stopped"]:
        print(f"STOPPED: reached the ${STOP_AT_USD:.2f} limit. Raise STOP_AT_USD only if you mean to.")
    if state["new"]:
        per_call = state["new_cost"] / state["new"]
        full = 227 * sum(n_samples(m) for m in models)
        print(f"Average cost per call: ${per_call:.5f}  ->  a full run ({full} calls) would cost about ${per_call * full:.2f}")
    for m, errs in errors.items():
        print(f"\n{len(errs)} failed calls for {m} (they will be retried next run). First one:\n  {errs[0][:400]}")

    # quick look at what came back
    empty = Counter()
    with open(args.out, encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            if not row["code"]:
                empty[row["model"]] += 1
    if empty:
        print("\nAnswers with no usable code (check raw_response):", dict(empty))


if __name__ == "__main__":
    main()
