# Adds each task's reference solution (comments/docstrings removed) to samples.jsonl -> outputs/labelled.jsonl
import json
from select_samples import strip_comments_and_docstrings
refs = {}
for l in open("outputs/references.jsonl"):
    r = json.loads(l)
    if r["has_reference"]:
        refs[r["task_id"]] = strip_comments_and_docstrings(r["reference_code"])
n = 0
with open("outputs/labelled.jsonl", "w") as out:
    for l in open("outputs/samples.jsonl"):
        s = json.loads(l)
        s["reference_code"] = refs[s["task_id"]]
        out.write(json.dumps(s) + "\n"); n += 1
print(f"wrote outputs/labelled.jsonl: {n} samples, all with a reference")
