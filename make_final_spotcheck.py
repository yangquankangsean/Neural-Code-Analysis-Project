"""
Combine the label spot-check layers (see make_spotcheck.py) and list the samples a person must check.

Layers, all blind to the automatic label:
  layer 1  Claude   outputs/spotcheck_claude.json  } JSON answers to outputs/spotcheck_llm_packet.md
  layer 2  Gemini   outputs/spotcheck_gemini.json  } (a ```json block in the file is fine)
           Claude = two fresh Claude Opus 5.5 agents (samples 1-25 and 26-50) that saw only the packet
           and could run the candidate code; Gemini = Gemini Neon 4, one chat, could not be checked
           for code execution (its counterexamples are verified here anyway).
  layer 3  human    outputs/spotcheck_human_sheet.csv, made by this script for the samples below

Evidence check: for every INCORRECT verdict the reviewer gave an input, the output the description
asks for (`expected`) and the candidate's output. This script runs the candidate AND the reference on
that input (same harness and 2 s timeout as build_references.py) and records:
  confirmed            candidate output as claimed, reference returns `expected`, and they differ:
                       a real counterexample, unless the reviewer misread the description
  cand_not_reproduced  the candidate does not return what the reviewer said
  ref_disagrees        the reference does not return `expected` (reviewer or reference is wrong)
  no_difference        candidate and reference return the same thing on this input
  unclear              they differ, but one side is TIMEOUT or ValueError (build_references.py
                       doesn't count those as a disagreement either)
  bad_input            input is not one literal call to the entry function, or the code can't run

A sample needs a human if ANY of:
  - Claude or Gemini disagrees with the automatic label (or with each other);
  - an INCORRECT verdict's evidence is not `confirmed`;
  - it is a "passes tests but differs" sample (the riskiest labels: all 20 are checked);
  - it is one of N_AGREED_CONTROL random samples where everyone agrees (to show that agreement is
    not shared bias).

The human sheet is written only if it doesn't exist yet or is still blank, so re-running this script
never overwrites human verdicts. Once it is filled in, re-run to get the final table and agreement numbers.

Usage:   python make_final_spotcheck.py [--claude PATH] [--gemini PATH]
Output:  outputs/spotcheck_final.csv        one row per sample: label, LLM verdicts, evidence checks,
                                            needs_human + why, human verdict (when filled in)
         outputs/spotcheck_human_sheet.csv  number, sample_id, task_id, human_verdict, human_notes
Free: no API calls.
"""
import argparse
import ast
import csv
import json
import os
import random
import re

from build_references import literal_calls, run_on_inputs, UNCLEAR_OUTPUTS
from make_spotcheck import group_of
from run_tests import entry_point

OUT = "outputs"
SHEET = f"{OUT}/spotcheck_sheet.csv"
HUMAN = f"{OUT}/spotcheck_human_sheet.csv"
FINAL = f"{OUT}/spotcheck_final.csv"
N_AGREED_CONTROL = 5
SEED = 11
VERDICTS = {"CORRECT", "INCORRECT"}
REVIEWERS = ("claude", "gemini")


def read_jsonl(name):
    with open(os.path.join(OUT, name), encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def read_answers(path, who, numbers):
    """number -> answer dict from an LLM reply (raw JSON, or a reply containing a ```json block;
    several blocks, e.g. after "CONTINUE FROM SAMPLE ...", are joined)."""
    if not os.path.exists(path):
        raise SystemExit(f"{who}: {path} not found. Give outputs/spotcheck_llm_packet.md to {who} "
                         f"and save its JSON answer there.")
    text = open(path, encoding="utf-8").read()
    blocks = re.findall(r"```(?:json)?\s*(.*?)```", text, flags=re.S) or [text]
    answers = {}
    for b in blocks:
        for a in json.loads(b):
            n = int(a["number"])
            if n in answers:
                raise SystemExit(f"{who}: sample {n} answered twice")
            v = str(a.get("verdict", "")).strip().upper()
            if v not in VERDICTS:
                raise SystemExit(f"{who}: sample {n} verdict {a.get('verdict')!r} is not CORRECT/INCORRECT")
            answers[n] = {"verdict": v, **{k: str(a.get(k, "") or "").strip()
                                           for k in ("input", "expected", "candidate_output", "reason")}}
    missing, extra = set(numbers) - set(answers), set(answers) - set(numbers)
    if missing or extra:
        raise SystemExit(f"{who}: sample numbers don't match the sheet (missing {sorted(missing)}, extra {sorted(extra)})")
    return answers


def norm(x):
    """Same normalisation as the harness in build_references.py, so claimed and actual outputs compare."""
    if isinstance(x, float):
        return round(x, 6)
    if isinstance(x, list):
        return [norm(v) for v in x]
    if isinstance(x, tuple):
        return tuple(norm(v) for v in x)
    if isinstance(x, dict):
        return ("dict", sorted((repr(norm(k)), repr(norm(v))) for k, v in x.items()))
    if isinstance(x, (set, frozenset)):
        return ("set", sorted(repr(norm(v)) for v in x))
    return x


def claimed(text):
    """A claimed output as the harness would print it (or None if it isn't a literal)."""
    t = text.strip()
    if t == "TIMEOUT" or t.startswith("EXC:"):
        return t
    try:
        return repr(norm(ast.literal_eval(t)))
    except Exception:
        return None


def check_evidence(ans, prompt, code, ref_code):
    """(status, candidate actual, reference actual) for an INCORRECT verdict."""
    name = entry_point(prompt)
    calls = literal_calls(ans["input"], {name}) if ans["input"] else []
    if len(calls) != 1:
        return "bad_input", "", ""
    cand = run_on_inputs(prompt, code, name, calls)
    ref = run_on_inputs(prompt, ref_code, name, calls)
    if not cand or not ref:
        return "bad_input", "", ""
    c, r = cand[0], ref[0]
    if claimed(ans["candidate_output"]) != c:
        status = "cand_not_reproduced"
    elif claimed(ans["expected"]) != r:
        status = "ref_disagrees"
    elif c == r:
        status = "no_difference"
    elif c in UNCLEAR_OUTPUTS or r in UNCLEAR_OUTPUTS:
        status = "unclear"
    else:
        status = "confirmed"
    return status, c, r


def read_human():
    if not os.path.exists(HUMAN):
        return None
    with open(HUMAN, newline="", encoding="utf-8") as f:
        rows = {int(r["number"]): r for r in csv.DictReader(f)}
    if not any(r["human_verdict"].strip() for r in rows.values()):
        return None
    for n, r in rows.items():
        v = r["human_verdict"].strip().upper()
        if v and v not in VERDICTS:
            raise SystemExit(f"{HUMAN}: sample {n} verdict {r['human_verdict']!r} is not CORRECT/INCORRECT")
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--claude", default=f"{OUT}/spotcheck_claude.json")
    ap.add_argument("--gemini", default=f"{OUT}/spotcheck_gemini.json")
    args = ap.parse_args()

    import pandas as pd
    prompts = {int(r.task_id): r.prompt.strip() for r in pd.read_parquet("data/mceval_hard_python.parquet").itertuples()}
    samples = {s["sample_id"]: s for s in read_jsonl("samples.jsonl")}
    refs = {r["task_id"]: r for r in read_jsonl("references.jsonl") if r["has_reference"]}
    with open(SHEET, newline="", encoding="utf-8") as f:
        sheet = [(int(r["number"]), r["sample_id"], int(r["task_id"])) for r in csv.DictReader(f)]
    numbers = [n for n, _, _ in sheet]
    answers = {"claude": read_answers(args.claude, "Claude", numbers),
               "gemini": read_answers(args.gemini, "Gemini", numbers)}

    rows = []
    for n, sid, t in sheet:
        s = samples[sid]
        label = s["label"].upper()
        row = {"number": n, "sample_id": sid, "task_id": t, "group": group_of(s), "label": label}
        why = []
        for who in REVIEWERS:
            a = answers[who][n]
            row[who] = a["verdict"]
            status = cand_out = ref_out = ""
            if a["verdict"] == "INCORRECT":
                status, cand_out, ref_out = check_evidence(a, prompts[t], s["code"], refs[t]["reference_code"])
                if status != "confirmed":
                    why.append(f"{who} evidence {status}")
            if a["verdict"] != label:
                why.insert(0, f"{who} says {a['verdict']}")
            row.update({f"{who}_input": a["input"], f"{who}_expected": a["expected"],
                        f"{who}_claimed_output": a["candidate_output"], f"{who}_evidence": status,
                        f"{who}_candidate_actual": cand_out, f"{who}_reference_actual": ref_out,
                        f"{who}_reason": a["reason"]})
        if row["group"] == "passes_tests_but_differs":
            why.append("passes tests but differs")
        row["why"] = why
        rows.append(row)

    agreed = [r for r in rows if not r["why"]]
    for r in random.Random(SEED).sample(agreed, min(N_AGREED_CONTROL, len(agreed))):
        r["why"].append("control (all agree)")
    for r in rows:
        r["needs_human"] = "yes" if r["why"] else "no"
        r["why"] = "; ".join(r["why"])

    human = read_human()
    if human is None:
        with open(HUMAN, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["number", "sample_id", "task_id", "human_verdict", "human_notes"])
            for r in rows:
                if r["needs_human"] == "yes":
                    w.writerow([r["number"], r["sample_id"], r["task_id"], "", ""])
        print(f"wrote {HUMAN} ({sum(r['needs_human'] == 'yes' for r in rows)} samples to check by hand)")
    else:
        missing = [r["number"] for r in rows if r["needs_human"] == "yes" and r["number"] not in human]
        if missing:
            print(f"WARNING: {HUMAN} lacks samples {missing}, which now need a human (LLM answers changed?)")
    for r in rows:
        h = (human or {}).get(r["number"])
        r["human"] = h["human_verdict"].strip().upper() if h else ""
        r["human_notes"] = h["human_notes"].strip() if h else ""

    fields = (["number", "sample_id", "task_id", "group", "label", "claude", "gemini", "human",
               "needs_human", "why", "human_notes"] +
              [f"{who}_{k}" for who in REVIEWERS for k in ("input", "expected", "claimed_output", "evidence",
                                                         "candidate_actual", "reference_actual", "reason")])
    with open(FINAL, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

    def agree(a, b, subset=rows):
        pairs = [(r[a], r[b]) for r in subset if r[a] and r[b]]
        return f"{sum(x == y for x, y in pairs)}/{len(pairs)}" if pairs else "-"

    print(f"samples: {len(rows)}  need a human: {sum(r['needs_human'] == 'yes' for r in rows)}")
    print(f"agreement  label-Claude {agree('label', 'claude')}  label-Gemini {agree('label', 'gemini')}  "
          f"Claude-Gemini {agree('claude', 'gemini')}  label-human {agree('label', 'human')}  "
          f"Claude-human {agree('claude', 'human')}  Gemini-human {agree('gemini', 'human')}")
    for g in ("passes_tests_but_differs", "fails_tests", "correct"):
        sub = [r for r in rows if r["group"] == g]
        print(f"   {g:<25} label-Claude {agree('label', 'claude', sub)}  label-Gemini {agree('label', 'gemini', sub)}  "
              f"label-human {agree('label', 'human', sub)}")
    for r in rows:
        if r["needs_human"] == "yes":
            print(f"   #{r['number']:<3} {r['group']:<25} label {r['label']:<9} {r['why']}")
    print(f"wrote {FINAL}")


if __name__ == "__main__":
    main()
