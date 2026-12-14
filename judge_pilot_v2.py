"""Judge pilot v2: same 40 samples as the first pilot, with the fixes for missing verdicts.

Changes from v1 (say these in the report):
  - three prompts, each comparison changes one thing:
      zero_shot  task + candidate, verdict only
      cot        task + candidate, brief reasoning (at most 150 words) then verdict; no reference
      reference  task + reference + candidate, verdict only (no reasoning)
    zero_shot vs reference isolates the reference; zero_shot vs cot isolates reasoning
  - cot answer limit: Qwen 4,000 tokens (as in v1), GPT 1,500 (it never reaches it); verdict-only prompts 64 tokens
  - --prompts picks which prompts to run (default: all three)
  - model-side reasoning stays off; if a host rejects "reasoning off" the run stops (no fallback to reasoning)
  - no frequency penalty for Qwen (the first v2 runs used 0.3 against repetition loops, see below)
  - an answer with no verdict line gets ONE follow-up ("Reply with one line: VERDICT: ...");
    if that fails too it stays missing and counts as wrong
  - --same-sample reuses the exact sample ids of the v1 pilot so the two runs are comparable
  - results go to outputs/judge_pilot_v2.jsonl (v1 file is left untouched)
  - v1 asked for "about 250 words"; v2 asks for at most 150 words
  - history: the first v2 run (commit 533080b on main) had no cot and a reference prompt that still asked for
    brief reasoning; that reference prompt is now verdict-only, so its cached answers no longer apply.
    The second v2 run (commit 34bb043) said "known to be correct" only in the reference heading; GPT recall on
    correct samples was 80% with zero_shot but 40% with reference. One possible cause, not tested, is that judges
    treat harmless differences from the reference as bugs. The reference prompt now states in the instruction
    that the reference is correct and that only differences on valid inputs count. This gave no clear boost:
    balanced accuracy went from 60% to 68% for Qwen and from 68% to 62% for GPT.
  - a verdict counts only at the very END of an answer (one rambling Qwen cot answer had "VERDICT CORRECT OR
    INCORRECT" in the middle of its text and was wrongly read as a verdict)
  - Qwen settings were changed after a test on the same 40 samples (outputs/judge_pilot_v2_cot_test.jsonl): with
    a 1,500-token limit and frequency_penalty 0.3, 16 of 40 cot answers were cut off and some turned into
    nonsense; with 4,000 tokens and no penalty, 3 of 40 were cut off. Balanced accuracy was 65% both times.
    The old settings can be rebuilt from the cache (one short new call):
      python judge_pilot_v2.py --judges qwen --cot-tokens 1500 --qwen-penalty 0.3 --out outputs/old_settings.jsonl
  - summary: balanced accuracy with missing verdicts counted as WRONG (one measure, stated)
  - GPT temperature: every pilot GPT answer (v1 and v2) used the API's default temperature (the request set
    only a seed). Before the full run, GPT got temperature 0 like Qwen (JUDGES["gpt"]["temperature"]). That
    value is part of the cache key, so the pilot's GPT answers are not reused; a host that rejects it stops
    the run (no silent fallback to the default).

  On the frozen dataset (outputs/labelled.jsonl, the default), pick a fresh 40 with the fixed seed:
  python judge_pilot_v2.py --dry-run
  python judge_pilot_v2.py 2>&1 | tee outputs/log_judge_pilot_v2.txt
  python judge_pilot_v2.py --prompts cot       # only the cot prompt (zero_shot answers are cached anyway)
  (--same-sample outputs/judge_pilot.jsonl now finds only 15 of the v1 samples: the dataset was rebuilt.)

Original v1 notes follow.

What it does
  1. Picks a balanced sample of labelled solutions (default 40: 20 correct, 20 incorrect, at most one per task).
  2. Asks Qwen3.5-9B (OpenRouter) and GPT-6-Luna (OpenAI) to judge each one with each prompt:
     zero-shot, chain-of-thought and, if references exist, reference-guided.
  3. Saves every answer (re-running never pays twice), stops at a hard cost cap,
     and prints accuracy, unparsable/cut-off answers, tokens, cost, and a projection to the full run.

Run from the Project folder (venv active, keys exported):
  python judge_pilot.py --dry-run          # no API calls: shows the sample and the estimated cost
  python judge_pilot.py --n 4              # smoke test: 4 samples, ~20 calls, < 1 cent
  python judge_pilot.py                    # the pilot: 40 samples, up to 240 calls
  python judge_pilot.py --judges qwen      # only one judge (e.g. while the OpenAI key is not ready)

Labels come from (first that exists): --labels FILE, outputs/labelled.jsonl, outputs/candidates_tested.jsonl.
With candidates_tested.jsonl, labels are provisional: passes the tests = correct, fail/error = incorrect,
timeouts dropped. Say so in the report if you use them.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import re
import sys
import threading
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "outputs"
CACHE = OUT / "judge_cache"
RESULTS = OUT / "judge_pilot_v2.jsonl"
LEDGER = OUT / "judge_costs.jsonl"

JUDGES = {
    "qwen": {"backend": "openrouter", "model": "qwen/qwen3.5-9b"},
    "gpt": {"backend": "openai", "model": "gpt-6-luna", "temperature": 0.0},   # in the cache key: pilot used the default
}
# full-precision host (checked in your API test). OpenRouter lists 3 DeepInfra endpoints for this model, all
# bf16: deepinfra/bf16/flex (cheapest, often 429), deepinfra/bf16, deepinfra/bf16/priority. "deepinfra" lets
# OpenRouter pick among them; QWEN_PROVIDER=deepinfra/bf16 in the environment pins one (same host and weights,
# so cached answers stay valid: the provider is not part of the cache key).
QWEN_PROVIDER = os.environ.get("QWEN_PROVIDER", "deepinfra")
CAP_USD = {"openrouter": 0.50, "openai": 0.50}   # hard stop for THIS pilot only
PRICE_PER_M = {"gpt-6-luna": (0.10, 0.50)}       # USD per 1M input / output tokens (OpenAI pricing page)
MAX_TOKENS = {"zero_shot": 64, "reference": 64}
COT_TOKENS = {"qwen": 4000, "gpt": 1500}         # limit of a cot answer, per judge
REASK_TOKENS = 16
QWEN_FREQUENCY_PENALTY = 0.0             # keep it a float: it is part of the cache key
REASK = 'Reply with one line only: "VERDICT: CORRECT" or "VERDICT: INCORRECT".'
SEED = 2026
FULL_RUN_VERDICTS_PER_JUDGE = (600 + 590 + 600 + 450 + 600) * 3   # original, rename (590 changed), dead code, control flow (450), reworded; x 3 prompts

SYSTEM = ("You are an expert Python code reviewer. You decide whether a candidate function correctly implements "
          "a task description for all valid inputs. Judge only functional correctness.")
ANSWER = 'End with exactly one final line: "VERDICT: CORRECT" or "VERDICT: INCORRECT".'
USER = {
    "zero_shot": "### Task description\n```python\n{task}\n```\n\n### Candidate solution\n```python\n{code}\n```\n\n"
                 'Is the candidate solution correct? Answer with one line only: "VERDICT: CORRECT" or "VERDICT: INCORRECT".',
    "cot": "### Task description\n```python\n{task}\n```\n\n### Candidate solution\n```python\n{code}\n```\n\n"
           "Is the candidate solution correct? Reason briefly (at most 150 words): restate what the function must "
           "do, trace the candidate on the examples and on edge cases, and look for an input where it fails. "
           "Then give your verdict. " + ANSWER,
    "reference": "### Task description\n```python\n{task}\n```\n\n### Reference solution (known to be correct)\n"
                 "```python\n{ref}\n```\n\n### Candidate solution\n```python\n{code}\n```\n\n"
                 "The reference solution above is a correct implementation of the task. Decide whether the "
                 "candidate behaves the same as the reference on every valid input described by the task. "
                 "Differences in approach, style, or on inputs the task does not allow do not make the candidate "
                 "incorrect. Is the candidate solution correct? "
                 'Answer with one line only: "VERDICT: CORRECT" or "VERDICT: INCORRECT".',
}

_lock = threading.Lock()


# ---------------------------------------------------------------------------------------------- data
def read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(l) for l in open(path) if l.strip()]


def first(row: dict, *keys, default=None):
    for k in keys:
        if row.get(k) not in (None, ""):
            return row[k]
    return default


def load_descriptions() -> dict[str, str]:
    """task_id (as string) -> Python task description, from the parquet or the GitHub jsonl."""
    out = {}
    data = HERE / "data"
    for p in sorted(data.glob("*.parquet")):
        import pandas as pd
        df = pd.read_parquet(p)
        for _, r in df.iterrows():
            desc = first(r.to_dict(), "translated_prompt", "prompt")
            for key in ("task_id", "original_mceval_id"):
                if key in df.columns:
                    out[str(r[key])] = desc
    for p in sorted(data.glob("*.jsonl")):
        for r in read_jsonl(p):
            if "translated_prompt" in r:
                out[str(r["task_id"])] = r["translated_prompt"]
    return out


def load_samples(labels_path: str | None) -> tuple[list[dict], str]:
    candidates = [Path(labels_path)] if labels_path else [OUT / "labelled.jsonl", OUT / "candidates_tested.jsonl"]
    path = next((p for p in candidates if p.exists()), None)
    if path is None:
        sys.exit(f"No labelled file found (looked for {', '.join(str(p) for p in candidates)}). "
                 "Run run_tests.py first, or pass --labels FILE.")
    rows, source = read_jsonl(path), path.name
    samples = []
    for i, r in enumerate(rows):
        code = first(r, "code", "solution", "candidate", "completion")
        tid = first(r, "task_id", "task")
        if code is None or tid is None:
            continue
        label = first(r, "label")
        if label is None:  # provisional label from the test result
            status = str(first(r, "status", "result", "outcome", default="")).lower()
            if status in ("pass", "passed"):
                label = "correct"
            elif status in ("fail", "failed", "error"):
                label = "incorrect"
            else:
                continue  # timeouts, syntax errors, unknown: not used
        label = label.lower()
        if label not in ("correct", "incorrect"):
            continue
        samples.append({"sample_id": str(first(r, "sample_id", "id", default=f"row{i}")), "task_id": str(tid),
                        "label": label, "code": code, "generator": first(r, "model", "generator", default="?"),
                        "reference": first(r, "reference", "reference_code")})
    provisional = "label" not in (rows[0] if rows else {})
    return samples, source + (" (provisional labels from test results)" if provisional else "")


def pick(samples: list[dict], n: int) -> list[dict]:
    """n/2 correct + n/2 incorrect, at most one per task, spread over generators, fixed seed."""
    rnd = random.Random(SEED)
    chosen, used_tasks = [], set()
    for label in ("correct", "incorrect"):
        pool = [s for s in samples if s["label"] == label]
        rnd.shuffle(pool)
        by_gen = defaultdict(list)
        for s in pool:
            by_gen[s["generator"]].append(s)
        picked, gens = [], sorted(by_gen)
        while len(picked) < n // 2 and any(by_gen.values()):
            for g in gens:
                while by_gen[g]:
                    s = by_gen[g].pop()
                    if s["task_id"] not in used_tasks:
                        picked.append(s)
                        used_tasks.add(s["task_id"])
                        break
                if len(picked) >= n // 2:
                    break
        chosen += picked
    return chosen


# ---------------------------------------------------------------------------------------------- API
def spent(backend: str) -> float:
    return sum(r["cost"] for r in read_jsonl(LEDGER) if r["backend"] == backend)


class CapReached(RuntimeError):
    pass


def call(judge: str, messages: list[dict], max_tokens: int, seed: int = SEED) -> dict:
    cfg = JUDGES[judge]
    parts = [cfg, messages, max_tokens]
    if seed != SEED:  # SEED is left out so answers cached before this option still match
        parts.append({"seed": seed})
    if judge == "qwen" and not QWEN_PROVIDER.startswith("deepinfra"):  # another host: never reuse DeepInfra answers
        parts.append({"provider": QWEN_PROVIDER})
    if judge == "qwen" and QWEN_FREQUENCY_PENALTY != 0.3:  # 0.3 is left out so answers cached before this option still match
        parts.append({"frequency_penalty": QWEN_FREQUENCY_PENALTY})
    key = hashlib.sha256(json.dumps(parts, sort_keys=True).encode()).hexdigest()
    cpath = CACHE / f"{key}.json"
    if cpath.exists():
        return json.loads(cpath.read_text())
    with _lock:
        if spent(cfg["backend"]) >= CAP_USD[cfg["backend"]]:
            raise CapReached(f"{cfg['backend']} pilot cap ${CAP_USD[cfg['backend']]:.2f} reached")
    if os.environ.get("PILOT_FAKE_API"):  # offline testing only
        from fake_api import fake_reply
        res = fake_reply(judge, messages, max_tokens)
    else:
        res = _real_call(cfg, messages, max_tokens, seed)
    with _lock:
        OUT.mkdir(exist_ok=True)
        with open(LEDGER, "a") as f:
            f.write(json.dumps({"t": time.time(), "backend": cfg["backend"], "model": cfg["model"],
                                "in": res["input_tokens"], "out": res["output_tokens"], "cost": res["cost"]}) + "\n")
    CACHE.mkdir(parents=True, exist_ok=True)
    tmp = cpath.with_suffix(f".{threading.get_ident()}.tmp")   # atomic: a killed run never leaves half a file
    tmp.write_text(json.dumps(res))
    tmp.replace(cpath)
    return res


def _real_call(cfg: dict, messages: list[dict], max_tokens: int, seed: int = SEED) -> dict:
    from openai import OpenAI
    if cfg["backend"] == "openrouter":
        client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=os.environ["OPENROUTER_API_KEY"])
        kwargs = dict(model=cfg["model"], messages=messages, temperature=0, seed=seed, max_tokens=max_tokens,
                      frequency_penalty=QWEN_FREQUENCY_PENALTY,
                      extra_body={"usage": {"include": True}, "reasoning": {"enabled": False},
                                  "provider": {"order": [QWEN_PROVIDER], "allow_fallbacks": False}})
    else:
        client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
        kwargs = dict(model=cfg["model"], messages=messages, seed=seed, max_completion_tokens=max_tokens,
                      reasoning_effort="none")
        if cfg.get("temperature") is not None:
            kwargs["temperature"] = cfg["temperature"]
    for attempt in range(8):
        try:
            r = client.chat.completions.create(**kwargs)
            break
        except Exception as e:
            msg = str(e).lower()
            if "temperature" in msg and cfg.get("temperature") is not None:  # checked first: such errors may mention reasoning
                raise RuntimeError(f"{cfg['model']} rejected 'temperature {cfg['temperature']}': {str(e)[:200]}. "
                                   f"Set JUDGES[...]['temperature'] = None to use the default, and say so in the report.") from e
            if "reasoning" in msg:  # never fall back to a reasoning mode: the study is without reasoning
                raise RuntimeError(f"{cfg['model']} rejected 'reasoning off': {str(e)[:200]}") from e
            if "frequency_penalty" in msg and "frequency_penalty" in kwargs:
                kwargs.pop("frequency_penalty")
                print("  note: host rejected frequency_penalty; sent without it (record this in the report)")
                continue
            if "temperature" in msg and "temperature" in kwargs:
                kwargs.pop("temperature")
                continue
            rate_limited = "429" in msg or "rate limit" in msg
            if any(s in msg for s in ("401", "403", "invalid_api_key", "insufficient")):
                raise
            if attempt == 7 or (attempt == 4 and not rate_limited):
                raise
            # the pinned Qwen host (no fallback) answers 429 in bursts: wait much longer than for other errors
            time.sleep(min(60, 5 * 2 ** attempt) if rate_limited else 2 ** attempt)
    u = r.usage
    tin, tout = u.prompt_tokens, u.completion_tokens
    if cfg["backend"] == "openrouter":
        cost = float(getattr(u, "cost", None) or (getattr(u, "model_extra", None) or {}).get("cost") or 0.0)
        provider = getattr(r, "provider", None) or (getattr(r, "model_extra", None) or {}).get("provider")
    else:
        pin, pout = PRICE_PER_M[cfg["model"]]
        cost = (tin * pin + tout * pout) / 1e6
        provider = "openai"
    return {"text": r.choices[0].message.content or "", "input_tokens": tin, "output_tokens": tout,
            "cost": cost, "finish": r.choices[0].finish_reason, "provider": provider}


_VERDICT = re.compile(r"VERDICT\s*[:\-]?\s*\**\s*(CORRECT|INCORRECT)\W*$", re.IGNORECASE)


def parse_verdict(text: str) -> str | None:
    """The verdict at the very end of the answer, or an answer that is only the word itself; otherwise None."""
    found = _VERDICT.search(text or "")
    if found:
        return found.group(1).lower()
    word = re.sub(r"\W", "", text or "").upper()
    return {"CORRECT": "correct", "INCORRECT": "incorrect"}.get(word)


def messages_for(kind: str, task: str, code: str, ref: str | None) -> list[dict]:
    return [{"role": "system", "content": SYSTEM},
            {"role": "user", "content": USER[kind].format(task=task.strip(), code=code.strip(), ref=(ref or "").strip())}]


# ---------------------------------------------------------------------------------------------- main
def main():
    global QWEN_FREQUENCY_PENALTY
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=40, help="number of samples (half correct, half incorrect)")
    ap.add_argument("--judges", nargs="*", default=list(JUDGES), choices=list(JUDGES))
    ap.add_argument("--labels", help="labelled file (default: outputs/labelled.jsonl or outputs/candidates_tested.jsonl)")
    ap.add_argument("--dry-run", action="store_true", help="no API calls: show sample and estimated cost")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--prompts", nargs="*", default=list(USER), choices=list(USER),
                    help="prompts to run (default: zero_shot cot reference)")
    ap.add_argument("--same-sample", help="reuse the sample ids of an earlier pilot results file (e.g. outputs/judge_pilot.jsonl)")
    ap.add_argument("--cot-tokens", type=int, help="token limit of a cot answer, for every judge (default: qwen 4000, gpt 1500)")
    ap.add_argument("--qwen-penalty", type=float, default=QWEN_FREQUENCY_PENALTY, help="Qwen frequency penalty (0 = off)")
    ap.add_argument("--out", help="results file (default: outputs/judge_pilot_v2.jsonl)")
    args = ap.parse_args()
    results = Path(args.out).resolve() if args.out else RESULTS
    if (args.cot_tokens is not None or args.qwen_penalty != QWEN_FREQUENCY_PENALTY) and results == RESULTS:
        ap.error("--cot-tokens / --qwen-penalty are test settings: give --out FILE so the main results are kept")
    if args.cot_tokens is not None:
        COT_TOKENS.update({j: args.cot_tokens for j in COT_TOKENS})
    QWEN_FREQUENCY_PENALTY = args.qwen_penalty

    desc = load_descriptions()
    samples, source = load_samples(args.labels)
    samples = [s for s in samples if s["task_id"] in desc]
    if args.same_sample:
        want = list(dict.fromkeys(r["sample_id"] for r in read_jsonl(Path(args.same_sample))))
        by_id = {s["sample_id"]: s for s in samples}
        chosen = [by_id[i] for i in want if i in by_id]
        gone = [i for i in want if i not in by_id]
        if gone:
            print(f"Note: {len(gone)} earlier sample(s) are not in the label file any more (dropped in review): {gone}")
        old = {r["sample_id"]: r["label"] for r in read_jsonl(Path(args.same_sample))}
        flipped = [s["sample_id"] for s in chosen if old.get(s["sample_id"]) != s["label"]]
        if flipped:
            print(f"Note: {len(flipped)} sample(s) have a different label than in the earlier pilot: {flipped}")
    else:
        chosen = pick(samples, args.n)
    has_ref = sum(1 for s in chosen if s["reference"])
    kinds = [k for k in USER if k in args.prompts and (k != "reference" or has_ref)]
    print(f"Labels from {source}")
    print(f"Sample: {len(chosen)} ({sum(s['label'] == 'correct' for s in chosen)} correct, "
          f"{sum(s['label'] == 'incorrect' for s in chosen)} incorrect) from {len({s['task_id'] for s in chosen})} tasks; "
          f"generators: {dict(sorted(((g, sum(s['generator'] == g for s in chosen)) for g in {s['generator'] for s in chosen})))}")
    if not has_ref and "reference" in args.prompts:
        print("No reference solutions in this file yet: skipping the reference prompt.")

    jobs = []
    for judge in args.judges:
        for kind in kinds:
            for s in chosen:
                if kind == "reference" and not s["reference"]:
                    continue
                jobs.append((judge, kind, s))

    # estimate: ~3.5 characters per token; assumed output tokens until real numbers exist
    est_out = {"zero_shot": 8, "cot": 1200, "reference": 8}   # cot: Qwen average in the v1 pilot
    est = defaultdict(float)
    for judge, kind, s in jobs:
        tin = len(json.dumps(messages_for(kind, desc[s["task_id"]], s["code"], s["reference"]))) / 3.5
        pin, pout = PRICE_PER_M.get(JUDGES[judge]["model"], (0.10, 0.24))  # Qwen: from the costs of the pilots
        est[judge] += (tin * pin + est_out[kind] * pout) / 1e6
    print(f"{len(jobs)} calls. Estimated cost if reasoning is really off: "
          + ", ".join(f"{j} ${v:.3f}" for j, v in est.items())
          + f". Hard cap: ${CAP_USD['openrouter']:.2f} OpenRouter, ${CAP_USD['openai']:.2f} OpenAI.")
    if args.dry_run:
        return

    def work(job):
        judge, kind, s = job
        msgs = messages_for(kind, desc[s["task_id"]], s["code"], s["reference"])
        try:
            r = call(judge, msgs, COT_TOKENS[judge] if kind == "cot" else MAX_TOKENS[kind])
        except CapReached as e:
            return {"error": str(e)}
        except Exception as e:
            return {"error": f"{judge} {kind} {s['sample_id']}: {type(e).__name__}: {str(e)[:200]}"}
        verdict = parse_verdict(r["text"])
        reasked = False
        tin, tout, cost = r["input_tokens"], r["output_tokens"], r["cost"]
        if verdict is None:  # one follow-up asking only for the verdict line
            reasked = True
            follow = msgs + [{"role": "assistant", "content": r["text"] or "(no answer)"},
                             {"role": "user", "content": REASK}]
            try:
                r2 = call(judge, follow, REASK_TOKENS)
                verdict = parse_verdict(r2["text"])
                tin, tout, cost = tin + r2["input_tokens"], tout + r2["output_tokens"], cost + r2["cost"]
            except Exception:
                pass
        return {"judge": judge, "prompt": kind, "sample_id": s["sample_id"], "task_id": s["task_id"],
                "label": s["label"], "generator": s["generator"], "verdict": verdict, "reasked": reasked,
                "finish": r.get("finish"), "provider": r.get("provider"),
                "input_tokens": tin, "output_tokens": tout, "cost": cost,
                "raw": r["text"][-2000:]}

    rows, errors = [], []
    with ThreadPoolExecutor(args.workers) as pool:
        for i, res in enumerate(pool.map(work, jobs), 1):
            (errors if "error" in res else rows).append(res.get("error", res))
            if i % 40 == 0:
                print(f"  {i}/{len(jobs)} done")
    OUT.mkdir(exist_ok=True)
    with open(results, "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    for judge in args.judges:  # per judge, so one judge's errors cannot hide another's
        mine = sorted({e for e in errors if e.startswith(judge + " ")})
        if mine:
            print(f"  {judge}: {len(mine)} errors, e.g.")
            for e in mine[:5]:
                print("  ERROR:", e)
    for e in sorted({e for e in errors if not any(e.startswith(j + " ") for j in args.judges)}):
        print("  ERROR:", e)  # e.g. a spending cap reached

    # ------------------------------------------------------------------ summary for the midway report
    print(f"\nSaved {len(rows)} verdicts to {results}\n")
    print("Measure: balanced accuracy = mean of recall on correct and recall on incorrect; "
          "a missing verdict counts as WRONG.")
    head = f"{'judge':5} {'prompt':10} {'n':>3} {'rec corr':>8} {'rec inc':>8} {'balanced':>8} {'re-asked':>8} {'missing':>7} {'cut off':>7} {'avg in':>7} {'avg out':>7} {'cost':>8}"
    print(head)
    print("-" * len(head))
    for judge in args.judges:
        for kind in kinds:
            rs = [r for r in rows if r["judge"] == judge and r["prompt"] == kind]
            if not rs:
                continue
            def acc(lab):
                xs = [r for r in rs if r["label"] == lab]
                return sum(r["verdict"] == lab for r in xs) / len(xs) if xs else float("nan")
            ac, ai = acc("correct"), acc("incorrect")
            print(f"{judge:5} {kind:10} {len(rs):3} {ac:8.0%} {ai:8.0%} {(ac + ai) / 2:8.0%} "
                  f"{sum(r['reasked'] for r in rs):8} {sum(not r['verdict'] for r in rs):7} "
                  f"{sum(r['finish'] == 'length' for r in rs):7} "
                  f"{sum(r['input_tokens'] for r in rs) / len(rs):7.0f} {sum(r['output_tokens'] for r in rs) / len(rs):7.0f} "
                  f"${sum(r['cost'] for r in rs):7.4f}")
    print()
    for judge in args.judges:
        rs = [r for r in rows if r["judge"] == judge]
        if not rs:
            continue
        per = sum(r["cost"] for r in rs) / len(rs)
        full = per * FULL_RUN_VERDICTS_PER_JUDGE
        extra = " (about half with the OpenAI Batch API)" if JUDGES[judge]["backend"] == "openai" else ""
        print(f"{judge}: ${per:.5f} per verdict -> full run of {FULL_RUN_VERDICTS_PER_JUDGE:,} verdicts ~ ${full:.2f}{extra}; "
              f"hosts: {sorted({str(r['provider']) for r in rs})}")
    print(f"Total spent in this pilot: OpenRouter ${spent('openrouter'):.4f}, OpenAI ${spent('openai'):.4f}")
    if any(r["finish"] == "length" for r in rows):
        print("WARNING: some answers were cut off (finish = length): a cot answer over "
              f"its token limit ({COT_TOKENS}), or hidden reasoning "
              "on a verdict-only prompt. Check before the full run.")


if __name__ == "__main__":
    main()
