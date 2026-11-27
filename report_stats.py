"""
Collect every dataset number for the report into one file, and check that the final
dataset is what it claims to be.

Usage:   python report_stats.py
Output:  outputs/report_stats.md   (Markdown tables you can paste into the report)
         and the same text printed on screen.
Free: no API calls.
"""
import ast
import io
import json
import os
import re
import statistics
import tokenize
from collections import Counter, defaultdict

OUT = "outputs"
MODELS = ["deepseek/deepseek-v3.2", "google/gemma-3-27b-it",
          "mistralai/mistral-small-3.2-24b-instruct", "meta-llama/llama-3.1-8b-instruct"]
SHORT = {"deepseek/deepseek-v3.2": "DeepSeek V3.2", "google/gemma-3-27b-it": "Gemma 3 27B",
         "mistralai/mistral-small-3.2-24b-instruct": "Mistral Small 3.2",
         "meta-llama/llama-3.1-8b-instruct": "Llama 3.1 8B"}


def read(name):
    path = os.path.join(OUT, name)
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def table(headers, rows):
    lines = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    lines += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(lines)


def pct(a, b):
    return f"{a / b:.0%}" if b else "-"


def has_comment_or_docstring(code):
    try:
        if any(t.type == tokenize.COMMENT for t in tokenize.generate_tokens(io.StringIO(code).readline)):
            return True
        tree = ast.parse(code)
    except (SyntaxError, tokenize.TokenError):
        return False
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Module)):
            b = node.body
            if b and isinstance(b[0], ast.Expr) and isinstance(b[0].value, ast.Constant) \
                    and isinstance(b[0].value.value, str):
                return True
    return False


def main():
    cands = read("candidates.jsonl")
    tested = read("candidates_tested.jsonl")
    labelled = read("candidates_labelled.jsonl")
    refs = read("references.jsonl")
    extra = read("extra_inputs.jsonl")
    samples = read("samples.jsonl")
    md = ["# Dataset statistics", ""]

    # ---- 1. generation ----
    md += ["## 1. Candidate generation", ""]
    rows = []
    by_model = defaultdict(list)
    for c in cands:
        by_model[c["model"]].append(c)
    status = defaultdict(Counter)
    for t in tested:
        status[t["model"]][t["test_status"]] += 1
    for m in MODELS:
        cs = by_model.get(m, [])
        if not cs:
            continue
        st = status[m]
        rows.append([SHORT[m], len(cs), sum(1 for c in cs if not c.get("code")),
                     round(statistics.mean(c.get("output_tokens", 0) for c in cs)),
                     f"${sum(c.get('cost_usd', 0) for c in cs):.3f}",
                     st["pass"], st["fail"], st["error"], st["timeout"], pct(st["pass"], len(cs))])
    rows.append(["**Total**", len(cands), sum(1 for c in cands if not c.get("code")), "",
                 f"${sum(c.get('cost_usd', 0) for c in cands):.3f}",
                 *(sum(status[m][k] for m in status) for k in ("pass", "fail", "error", "timeout")),
                 pct(sum(status[m]["pass"] for m in status), len(cands))])
    md += [table(["Model", "Solutions", "No usable code", "Avg output tokens", "Cost",
                  "Pass", "Fail", "Error", "Timeout", "Pass rate"], rows), ""]

    # ---- 2. costs ----
    gen_cost = sum(c.get("cost_usd", 0) for c in cands)
    inp_cost = sum(e.get("cost_usd", 0) for e in extra)
    md += ["## 2. Cost of building the dataset (OpenRouter)", "",
           table(["Step", "Cost"], [["Candidate generation", f"${gen_cost:.2f}"],
                                    ["Extra test inputs", f"${inp_cost:.2f}"],
                                    ["**Total**", f"${gen_cost + inp_cost:.2f}"]]), ""]

    # ---- 3. references ----
    with_ref = [r for r in refs if r["has_reference"]]
    md += ["## 3. Reference solutions", "",
           f"- Tasks: {len(refs)}; with a verified reference: **{len(with_ref)}**", ""]
    reasons = Counter(r["reason"] for r in refs if not r["has_reference"])
    md += [table(["Why a task has no reference", "Tasks"], [[k, v] for k, v in reasons.most_common()]), ""]
    if with_ref:
        n_cmp = [len(r["compared_inputs"]) for r in with_ref]
        n_test = [r["compared_input_sources"].count("tests") for r in with_ref]
        n_ext = [r["compared_input_sources"].count("extra") for r in with_ref]
        md += [f"- Inputs compared per task: mean {statistics.mean(n_cmp):.1f} "
               f"(from the tests {statistics.mean(n_test):.1f}, extra {statistics.mean(n_ext):.1f}), "
               f"min {min(n_cmp)}, max {max(n_cmp)}",
               f"- Reference written by: " + ", ".join(f"{SHORT.get(m, m)} {n}" for m, n in
                                                      Counter(r["reference_model"] for r in with_ref).most_common()), ""]

    # ---- 4. labels ----
    md += ["## 4. Labels (all candidates of tasks with a reference, references themselves excluded)", ""]
    lab = defaultdict(Counter)
    for r in labelled:
        if r["is_reference"] or r["label"] == "unknown":
            continue
        lab[r["model"]][r["label"]] += 1
        if r["label_reason"] == "passes_tests_but_differs":
            lab[r["model"]]["ptbd"] += 1
    rows = [[SHORT[m], lab[m]["correct"], lab[m]["incorrect"], lab[m]["ptbd"], lab[m]["unclear"]]
            for m in MODELS if m in lab]
    rows.append(["**Total**", *(sum(lab[m][k] for m in lab) for k in ("correct", "incorrect", "ptbd", "unclear"))])
    md += [table(["Model", "Correct", "Incorrect", "...of which pass the tests but are wrong", "Unclear (left out)"], rows), ""]
    weak = {r["task_id"] for r in labelled if r["label_reason"] == "passes_tests_but_differs"}
    md += [f"- Tasks where at least one solution passes the official tests but is wrong: **{len(weak)}** of {len(with_ref)}", ""]

    # ---- 5. final dataset ----
    md += ["## 5. Final dataset (samples.jsonl)", ""]
    if samples:
        per_task = defaultdict(Counter)
        for s in samples:
            per_task[s["task_id"]][s["label"]] += 1
        md += [f"- Samples: **{len(samples)}** "
               f"({sum(s['label'] == 'correct' for s in samples)} correct, "
               f"{sum(s['label'] == 'incorrect' for s in samples)} incorrect) from **{len(per_task)}** tasks", ""]
        mm = defaultdict(Counter)
        for s in samples:
            mm[s["model"]][s["label"]] += 1
        md += [table(["Model", "Correct", "Incorrect"],
                     [[SHORT[m], mm[m]["correct"], mm[m]["incorrect"]] for m in MODELS if m in mm]), ""]
        md += [table(["Why the incorrect samples are incorrect", "Samples"],
                     [[k, v] for k, v in Counter(s["label_reason"] for s in samples
                                                 if s["label"] == "incorrect").most_common()]), ""]
        shape = Counter(f"{c['correct']} correct + {c['incorrect']} incorrect" for c in per_task.values())
        md += [table(["Samples per task", "Tasks"], [[k, v] for k, v in sorted(shape.items())]), ""]
        lines = {lab_: [len(s["code"].splitlines()) for s in samples if s["label"] == lab_]
                 for lab_ in ("correct", "incorrect")}
        md += ["- Code length in lines (median): " +
               ", ".join(f"{k} {statistics.median(v):.0f}" for k, v in lines.items() if v), ""]

    # ---- 6. checks ----
    md += ["## 6. Sanity checks on samples.jsonl", ""]
    checks = []

    def check(name, ok, detail=""):
        checks.append(f"- {'PASS' if ok else 'FAIL'}: {name}" + (f" ({detail})" if detail else ""))

    ids = [s["sample_id"] for s in samples]
    check("600 samples", len(samples) == 600, f"{len(samples)} found")
    check("300 correct and 300 incorrect",
          Counter(s["label"] for s in samples) == Counter({"correct": 300, "incorrect": 300}),
          str(dict(Counter(s["label"] for s in samples))))
    check("every sample_id is unique", len(ids) == len(set(ids)))
    task_labels = defaultdict(Counter)
    for s in samples:
        task_labels[s["task_id"]][s["label"]] += 1
    over = [t for t, c in task_labels.items() if max(c.values()) > 2]
    check("at most 2 correct and 2 incorrect per task", not over, f"tasks over the limit: {over[:5]}" if over else "")
    ref_ids = {r["reference_id"] for r in with_ref}
    ref_tasks = {r["task_id"] for r in with_ref}
    check("every sample's task has a reference", all(s["task_id"] in ref_tasks for s in samples))
    check("no sample is its task's reference", not any(s["sample_id"] in ref_ids for s in samples))
    by_id = {r["candidate_id"]: r for r in labelled}
    check("labels match candidates_labelled.jsonl",
          all(by_id.get(s["sample_id"], {}).get("label") == s["label"] for s in samples))
    bad_parse = []
    for s in samples:
        try:
            ast.parse(s["code"])
        except SyntaxError:
            bad_parse.append(s["sample_id"])
    check("all code parses", not bad_parse, str(bad_parse[:5]) if bad_parse else "")
    leftover = [s["sample_id"] for s in samples if has_comment_or_docstring(s["code"])]
    check("no code still contains a docstring or comment", not leftover, str(leftover[:5]) if leftover else "")
    norm = Counter((s["task_id"], re.sub(r"\s+", " ", s["code"]).strip()) for s in samples)
    check("no duplicate code within a task", max(norm.values(), default=1) == 1)
    check("no incorrect sample passes the tests AND matches the reference",
          not any(s["label"] == "incorrect" and by_id.get(s["sample_id"], {}).get("label_reason") ==
                  "passes_tests_and_matches_reference" for s in samples))
    md += checks + [""]

    text = "\n".join(md)
    with open(os.path.join(OUT, "report_stats.md"), "w", encoding="utf-8") as f:
        f.write(text)
    print(text)
    print(f"\nwrote {OUT}/report_stats.md")


if __name__ == "__main__":
    main()
