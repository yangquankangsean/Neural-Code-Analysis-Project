"""
Run candidate solutions against McEval-Hard's tests and record pass / fail.

How it works: for each candidate, write one Python file containing
    the task's import lines  +  the candidate's code  +  the task's test code
then run that file in a separate Python process with a time limit.
The test code ends by calling its own test function, so:
    exit code 0                      -> "pass"
    AssertionError                   -> "fail"     (wrong answer)
    any other exception              -> "error"    (crash, syntax error, ...)
    still running after TIMEOUT sec  -> "timeout"  (infinite loop, waiting for input, ...)

Usage (from the project folder):
    python run_tests.py outputs/candidates.jsonl
        -> writes outputs/candidates_tested.jsonl (same rows + test_status, test_error)
           and prints a summary per model.

Needs:  pip install pandas pyarrow
The dataset file must be at data/mceval_hard_python.parquet (or pass --data PATH).

Note: this runs code written by LLMs. It is almost always harmless, but it is still
code you have not read. Each run happens in an empty temporary folder with no input.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor

TIMEOUT = 10  # seconds per candidate

# How candidate code is started. Python randomises string hashing in every new process, so code
# that returns e.g. list(some_set) could pass on one run and fail on the next. A fixed
# PYTHONHASHSEED makes every run give the same result. (-I would ignore that variable, so the same
# isolation is done by hand: -s = no user site-packages, -P = script folder not on sys.path,
# and an environment holding nothing but the seed.)
PYTHON_CMD = [sys.executable, "-s", "-P"]
CHILD_ENV = {"PYTHONHASHSEED": "0"}


def entry_point(prompt):
    """Name of the function the task asks for (each prompt defines exactly one)."""
    return re.search(r"^def\s+(\w+)", prompt, flags=re.M).group(1)


def import_lines(prompt):
    """The `import ...` / `from ... import ...` lines at the top of the task prompt."""
    return [l for l in prompt.splitlines() if re.match(r"^(import|from)\s", l)]


def build_program(prompt, code, tests):
    # Candidates sometimes forget imports the prompt already had (e.g. `List`),
    # so we always put the prompt's imports first.
    return "\n".join(import_lines(prompt)) + "\n\n" + code.strip() + "\n\n\n" + tests.strip() + "\n"


def run_tests(prompt, code, tests, timeout=TIMEOUT):
    """Return {"status": pass|fail|error|timeout, "error": short message}."""
    if not code or not code.strip():
        return {"status": "error", "error": "no code"}
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "candidate_test.py")
        with open(path, "w", encoding="utf-8") as f:
            f.write(build_program(prompt, code, tests))
        try:
            p = subprocess.run(
                PYTHON_CMD + [path],
                cwd=folder,
                env=CHILD_ENV,
                stdin=subprocess.DEVNULL,   # input() fails immediately instead of waiting
                capture_output=True,
                text=True,
                timeout=timeout,
            )
        except subprocess.TimeoutExpired:
            return {"status": "timeout", "error": f"still running after {timeout}s"}
    if p.returncode == 0:
        return {"status": "pass", "error": ""}
    lines = [l for l in p.stderr.strip().splitlines() if l.strip()]
    last = lines[-1].strip() if lines else f"exit code {p.returncode}"
    status = "fail" if last.startswith("AssertionError") else "error"
    return {"status": status, "error": last[:300]}


def load_tasks(path):
    import pandas as pd
    df = pd.read_parquet(path)
    return {int(r.task_id): {"prompt": r.prompt, "tests": r.tests} for r in df.itertuples()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("candidates", help="JSONL file with one candidate per line (needs task_id and code)")
    ap.add_argument("--data", default="data/mceval_hard_python.parquet")
    ap.add_argument("--out", default=None, help="default: <candidates>_tested.jsonl")
    ap.add_argument("--workers", type=int, default=os.cpu_count() or 4)
    args = ap.parse_args()

    tasks = load_tasks(args.data)
    with open(args.candidates, encoding="utf-8") as f:
        rows = [json.loads(l) for l in f if l.strip()]
    out = args.out or re.sub(r"\.jsonl$", "", args.candidates) + "_tested.jsonl"

    def work(row):
        t = tasks[int(row["task_id"])]
        return run_tests(t["prompt"], row.get("code", ""), t["tests"])

    print(f"Testing {len(rows)} candidates with {args.workers} workers ...")
    with ThreadPoolExecutor(args.workers) as pool:
        results = list(pool.map(work, rows))

    with open(out, "w", encoding="utf-8") as f:
        for row, res in zip(rows, results):
            row["test_status"], row["test_error"] = res["status"], res["error"]
            f.write(json.dumps(row) + "\n")
    print("wrote", out)

    # ---- summary ----------------------------------------------------------
    by_model = defaultdict(Counter)
    for row in rows:
        by_model[row.get("model", "?")][row["test_status"]] += 1
    print(f"\n{'model':45s} {'pass':>5s} {'fail':>5s} {'error':>6s} {'timeout':>8s}")
    for m, c in sorted(by_model.items()):
        print(f"{m:45s} {c['pass']:5d} {c['fail']:5d} {c['error']:6d} {c['timeout']:8d}")

    per_task = defaultdict(set)
    for row in rows:
        per_task[int(row["task_id"])].add("pass" if row["test_status"] == "pass" else "not")
    n = len(per_task)
    print(f"\ntasks tried: {n}")
    print(f"  with at least one passing candidate:     {sum('pass' in s for s in per_task.values())}")
    print(f"  with at least one non-passing candidate: {sum('not' in s for s in per_task.values())}")
    print(f"  with both:                               {sum(len(s) == 2 for s in per_task.values())}")


if __name__ == "__main__":
    main()
