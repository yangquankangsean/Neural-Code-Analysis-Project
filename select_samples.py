"""
Dataset step 4: pick the final samples to be judged and write outputs/samples.jsonl.

Input:  outputs/candidates_labelled.jsonl and outputs/references.jsonl (from build_references.py)
Output: outputs/samples.jsonl, one line per sample:
    sample_id, task_id, model, code, original_code, label, label_reason, test_status

What it does:
  1. Leaves out candidates that can't be judged fairly:
       - tasks without a reference, the reference itself and exact copies of it
       - answers with no code, or code that doesn't even parse (trivially wrong)
       - duplicates: two candidates of the same task with the same code (after step 2)
  2. Strips comments and docstrings, so the task description only ever appears in the
     prompt given to the judge, never inside the code. Every stripped version is re-run
     (tests + extra inputs) to confirm it behaves exactly like the original.
  3. Uses only tasks with at least 1 correct AND 1 incorrect candidate (a paired design).
     Round 1: 1 correct + 1 incorrect per task.
     Round 2: a second correct / incorrect for randomly chosen tasks until TARGET of each.
     Within a task, different models are preferred; for incorrect samples, those that pass
     the tests but are wrong come first (they are the hardest for a judge).

Stability: "random" here never means one shared random sequence. Every candidate and every
task gets its own fixed pseudo-random rank, a hash of (SEED, its id), so a label change in
one task can only change the picks of that task (plus, at most, which task is the last one
to get a second sample in round 2). The rest of the 600 samples stay the same.

Usage:  python select_samples.py
Needs:  pip install pandas pyarrow   (no API calls, costs nothing)
"""
import argparse
import ast
import hashlib
import io
import json
import re
import tokenize
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor

from run_tests import run_tests
from build_references import run_on_inputs, literal_calls, entry_point

TARGET = 300            # correct samples wanted, and the same number of incorrect ones
MAX_PER_TASK = 2        # per label
SEED = 42               # fixed, so the selection is reproducible
WORKERS = 8

# order of preference for incorrect samples (lower = picked first)
INCORRECT_PRIORITY = {"passes_tests_but_differs": 0, "fails_tests (fail)": 1,
                      "fails_tests (error)": 2, "crashes_on_extra_inputs": 2,
                      "fails_tests (timeout)": 3}


# ---------- stripping comments and docstrings --------------------------------------
def strip_comments_and_docstrings(code):
    """Return the code without comments and docstrings (raises SyntaxError if it doesn't parse)."""
    tree = ast.parse(code)
    lines = code.splitlines()
    as_bytes = [l.encode("utf-8") for l in lines]   # ast column offsets are in bytes
    remove, make_pass = set(), {}
    for node in ast.walk(tree):
        if not isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        body = node.body
        if not (body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant)
                and isinstance(body[0].value.value, str)):
            continue
        d = body[0]
        before = as_bytes[d.lineno - 1][:d.col_offset].decode("utf-8", "ignore")
        after = as_bytes[d.end_lineno - 1][d.end_col_offset:].decode("utf-8", "ignore")
        if before.strip() or after.strip():
            continue                                   # docstring shares a line with code: leave it
        if len(body) == 1 and not isinstance(node, ast.Module):
            make_pass[d.lineno - 1] = before + "pass"  # body would become empty
            remove.update(range(d.lineno, d.end_lineno))
        else:
            remove.update(range(d.lineno - 1, d.end_lineno))
    comment_at = {}
    for tok in tokenize.generate_tokens(io.StringIO(code).readline):
        if tok.type == tokenize.COMMENT:
            comment_at[tok.start[0] - 1] = tok.start[1]
    out = []
    for i, line in enumerate(lines):
        if i in remove:
            continue
        if i in make_pass:
            out.append(make_pass[i])
            continue
        if i in comment_at:
            line = line[:comment_at[i]].rstrip()
            if not line.strip():
                continue                               # the line was only a comment
        out.append(line.rstrip())
    text = re.sub(r"\n\s*\n(\s*\n)+", "\n\n", "\n".join(out)).strip()
    ast.parse(text)                                    # must still be valid Python
    return text


def stable_rank(*parts):
    """A fixed pseudo-random sort key for one item, independent of every other item."""
    return hashlib.sha256(":".join(map(str, (SEED,) + parts)).encode("utf-8")).hexdigest()


def normalise(code):
    return re.sub(r"\s+", " ", code).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/mceval_hard_python.parquet")
    ap.add_argument("--labelled", default="outputs/candidates_labelled.jsonl")
    ap.add_argument("--references", default="outputs/references.jsonl")
    ap.add_argument("--out", default="outputs/samples.jsonl")
    args = ap.parse_args()

    import pandas as pd
    df = pd.read_parquet(args.data)
    tasks = {int(r.task_id): {"prompt": r.prompt, "tests": r.tests, "name": entry_point(r.prompt)}
             for r in df.itertuples()}
    with open(args.references, encoding="utf-8") as f:
        refs = {r["task_id"]: r for r in map(json.loads, f) if r["has_reference"]}
    with open(args.labelled, encoding="utf-8") as f:
        cands = [json.loads(l) for l in f if l.strip()]

    # ---- 1. leave out what can't be judged fairly ----
    dropped = Counter()
    eligible = []
    for c in cands:
        if c["label"] == "unknown" or c["task_id"] not in refs:
            dropped["task has no reference"] += 1
        elif c["label"] not in ("correct", "incorrect"):
            dropped["label unclear (only slower or stricter than the reference)"] += 1
        elif c["is_reference"] or c["same_code_as_reference"]:
            dropped["is the reference (or a copy of it)"] += 1
        elif not (c.get("code") or "").strip():
            dropped["no code in the answer"] += 1
        elif re.match(r"(SyntaxError|IndentationError|TabError)", c.get("test_error", "")):
            dropped["code doesn't parse"] += 1
        else:
            eligible.append(c)

    # ---- 2. strip comments + docstrings and check behaviour is unchanged ----
    def check(c):
        t = tasks[c["task_id"]]
        try:
            stripped = strip_comments_and_docstrings(c["code"])
        except (SyntaxError, tokenize.TokenError, IndentationError):
            return c, None, "could not strip comments"
        if stripped == c["code"].strip():
            return c, stripped, None
        if run_tests(t["prompt"], stripped, t["tests"])["status"] != c["test_status"]:
            return c, None, "stripping changed the test result"
        inputs = []
        for line in refs[c["task_id"]]["compared_inputs"]:
            inputs += literal_calls(line, {t["name"]})
        if inputs and (run_on_inputs(t["prompt"], stripped, t["name"], inputs) !=
                       run_on_inputs(t["prompt"], c["code"], t["name"], inputs)):
            return c, None, "stripping changed the outputs"
        return c, stripped, None

    print(f"Stripping comments/docstrings from {len(eligible)} candidates and re-checking behaviour ...")
    with ThreadPoolExecutor(WORKERS) as pool:
        results = list(pool.map(check, eligible))

    pool_by_task = defaultdict(lambda: {"correct": [], "incorrect": []})
    seen_code = set()
    for c, stripped, problem in results:
        if problem:
            dropped[problem] += 1
            continue
        key = (c["task_id"], normalise(stripped))
        if key in seen_code:
            dropped["duplicate code within the task"] += 1
            continue
        seen_code.add(key)
        c = dict(c, stripped_code=stripped)
        pool_by_task[c["task_id"]][c["label"]].append(c)

    # ---- 3. select ----
    paired = sorted(t for t, p in pool_by_task.items() if p["correct"] and p["incorrect"])

    def ordered(cs, label):
        """Order candidates of one task so that the first picks come from different models."""
        cs = sorted(cs, key=lambda c: (INCORRECT_PRIORITY.get(c["label_reason"], 9) if label == "incorrect" else 0,
                                       stable_rank("candidate", c["candidate_id"])))
        out, used = [], set()
        for c in cs:                                   # first one per model ...
            if c["model"] not in used:
                out.append(c)
                used.add(c["model"])
        out += [c for c in cs if c not in out]         # ... then the rest
        return out

    queues = {(t, lab): ordered(pool_by_task[t][lab], lab) for t in paired for lab in ("correct", "incorrect")}
    chosen = {"correct": [], "incorrect": []}
    for lab in ("correct", "incorrect"):
        for t in paired:                               # round 1: one per task
            chosen[lab].append(queues[(t, lab)].pop(0))
        extra_tasks = sorted((t for t in paired if queues[(t, lab)]), key=lambda t: stable_rank("extra", lab, t))
        for t in extra_tasks:                          # round 2: a second one, until TARGET
            if len(chosen[lab]) >= TARGET or MAX_PER_TASK < 2:
                break
            chosen[lab].append(queues[(t, lab)].pop(0))

    samples = sorted(chosen["correct"] + chosen["incorrect"], key=lambda c: (c["task_id"], c["candidate_id"]))
    with open(args.out, "w", encoding="utf-8") as f:
        for c in samples:
            f.write(json.dumps({
                "sample_id": c["candidate_id"], "task_id": c["task_id"], "model": c["model"],
                "code": c["stripped_code"], "original_code": c["code"],
                "label": c["label"], "label_reason": c["label_reason"], "test_status": c["test_status"],
            }) + "\n")

    # ---- summary ----
    print("\nLeft out:")
    for why, n in dropped.most_common():
        print(f"   {why}: {n}")
    print(f"\nTasks with a reference: {len(refs)}  |  with at least 1 correct AND 1 incorrect: {len(paired)}")
    print(f"Selected: {len(chosen['correct'])} correct + {len(chosen['incorrect'])} incorrect = {len(samples)} samples"
          f"  (target {TARGET} + {TARGET})")
    print("\nIncorrect samples by reason:")
    for why, n in Counter(c["label_reason"] for c in chosen["incorrect"]).most_common():
        print(f"   {why}: {n}")
    print(f"\n{'model':45s} {'correct':>8s} {'incorrect':>10s}")
    by_model = defaultdict(Counter)
    for c in samples:
        by_model[c["model"]][c["label"]] += 1
    for m, cnt in sorted(by_model.items()):
        print(f"{m:45s} {cnt['correct']:8d} {cnt['incorrect']:10d}")
    print("\nwrote", args.out)


if __name__ == "__main__":
    main()
