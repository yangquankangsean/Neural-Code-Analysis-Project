"""
Use the professor's tests (mceval_hard_w_canonical_.jsonl) where they differ from ours.

The only difference is task 133 (PHP/39, generate_number_expressions): our copy expects "7=1+5",
which doesn't add up to 7; the professor's file has the correct "7=1+1+5" (as in the docstring).
With the wrong test no candidate could pass, so the task had no reference.

Usage:  python fix_dataset.py     (then re-run run_tests.py and build_references.py)
Changes data/mceval_hard_python.parquet in place; running it again changes nothing.
"""
import json

import pandas as pd

DATA = "data/mceval_hard_python.parquet"
CANONICAL = "mceval_hard_w_canonical_.jsonl"

df = pd.read_parquet(DATA)
with open(CANONICAL, encoding="utf-8") as f:
    canon = {r["id"]: r for r in map(json.loads, f)}
changed = []
for i, r in df.iterrows():
    c = canon[int(r.task_id)]
    assert c["task_id"] == r.original_mceval_id and c["prompt"].strip() == r.prompt.strip(), r.task_id
    if c["tests"].strip() != r.tests.strip():
        df.at[i, "tests"] = c["tests"]
        changed.append(f"{r.task_id} ({r.original_mceval_id})")
if changed:
    df.to_parquet(DATA, index=False)
print(f"tests replaced for {len(changed)} task(s): {', '.join(changed) or 'none'}")
