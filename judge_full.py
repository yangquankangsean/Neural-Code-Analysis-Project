"""
Full judge run (RQ1 + RQ2): every sample and every variant, both judges, all three prompts.

Uses exactly the prompts, model settings, verdict parsing, re-ask and cache of judge_pilot_v2.py (imported,
not copied), so the 240 pilot answers are reused for free and the full run is comparable to the pilot.

What is judged (one "item" = a task description + a piece of code, judged against the sample's label):
  original      all 600 samples of outputs/labelled.jsonl                                  (RQ1)
  rename        outputs/refactorings.jsonl, variant rename,       status == ok             (RQ2)
  control_flow  outputs/refactorings.jsonl, variant control_flow, status == ok             (RQ2)
  dead_code     outputs/refactorings.jsonl, variant dead_code,    status == ok             (RQ2)
  reworded      original code, task description from outputs/rewordings.jsonl, only tasks with
                final == use in outputs/rewording_review_final.csv                         (RQ2)
Refactorings keep the behaviour (checked in make_refactorings.py), rewordings keep the meaning (three
review layers), so every variant keeps the label of its sample. The reference prompt always shows the
sample's reference_code unchanged.

Order: all original items first (both judges, all prompts), then the variants, so a run that stops early
(cap, deadline) still has complete RQ1 results.

Results: outputs/judge_full.jsonl, one line per (judge, prompt, variant, sample_id), appended as answers
come in. Re-running skips lines already there; anything else answered before is in outputs/judge_cache/,
so a crash or Ctrl-C loses nothing and nothing is paid twice.

Spending cap: CAP_USD below, per backend, counted over the whole ledger outputs/judge_costs.jsonl (pilots
included; ~$0.08 OpenRouter + ~$0.03 OpenAI spent before this run).

Usage (project folder, venv active, both keys exported):
  python judge_full.py --dry-run                 # no API calls: counts and estimated cost
  python judge_full.py --limit 5                 # smoke test: 5 samples (and their variants)
  python judge_full.py 2>&1 | tee outputs/log_judge_full.txt
  python judge_full.py --variants original       # only RQ1
  python judge_full.py --summary                 # no API calls: summary of judge_full.jsonl so far
  python judge_full.py --repeat                  # noise baseline (after the main run), see below
  python judge_full.py --repeat --summary        # no API calls: chance flip rate per judge and prompt

Noise baseline (--repeat): judges REPEAT_N original samples (half correct, half incorrect, fixed seed) a second
time with a different API seed (REPEAT_SEED; the seed is then part of the cache key, so these are new calls),
same prompts and settings, into outputs/judge_repeat.jsonl. Its flip rate against judge_full.jsonl is how often
a verdict changes by chance alone; compare each variant's flip rate with it.

A follow-up that fails with an API error is NOT saved as a missing verdict: the item counts as an error and is
retried on the next run (its first answer is cached, so only the follow-up is paid again).
"""
import argparse
import csv
import json
import os
import sys
import threading
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed

import judge_pilot_v2 as jp

OUT = jp.OUT
RESULTS = OUT / "judge_full.jsonl"
REPEAT_RESULTS = OUT / "judge_repeat.jsonl"
REPEAT_N = 100              # originals judged a second time for the noise baseline
REPEAT_SEED = 2027          # API seed for the second judgement (main run: jp.SEED)
PILOT = OUT / "judge_pilot_v2.jsonl"
CAP_USD = {"openrouter": 3.00, "openai": 3.00}   # whole ledger, pilots included
VARIANTS = ["original", "rename", "control_flow", "dead_code", "reworded"]
PROMPTS = list(jp.USER)                           # zero_shot, cot, reference


# ---------------------------------------------------------------------------------------------- items
def load_items(limit=None):
    """All (variant, sample) items: dicts with variant, sample_id, task_id, label, generator, label_reason,
    task (description), code, reference."""
    desc = jp.load_descriptions()
    samples = jp.read_jsonl(OUT / "labelled.jsonl")
    for s in samples:
        s["task_id"] = str(s["task_id"])
    if limit:
        samples = samples[:limit]
    by_id = {s["sample_id"]: s for s in samples}

    def item(variant, s, code, task):
        return {"variant": variant, "sample_id": s["sample_id"], "task_id": s["task_id"], "label": s["label"],
                "label_reason": s["label_reason"], "generator": s["model"], "task": task, "code": code,
                "reference": s["reference_code"]}

    items = [item("original", s, s["code"], desc[s["task_id"]]) for s in samples]

    for r in jp.read_jsonl(OUT / "refactorings.jsonl"):
        s = by_id.get(r["sample_id"])
        if s and r["status"] == "ok":
            items.append(item(r["variant"], s, r["code"], desc[s["task_id"]]))

    use = {r["task_id"] for r in csv.DictReader(open(OUT / "rewording_review_final.csv")) if r["final"] == "use"}
    reworded = {str(r["task_id"]): r["reworded_prompt"] for r in jp.read_jsonl(OUT / "rewordings.jsonl")}
    for s in samples:
        if s["task_id"] in use:
            items.append(item("reworded", s, s["code"], reworded[s["task_id"]]))
    return items


def repeat_items(items):
    """REPEAT_N originals, half correct and half incorrect, picked with a fixed seed."""
    import random
    rnd = random.Random(REPEAT_SEED)
    orig = [it for it in items if it["variant"] == "original"]
    picked = []
    for lab in ("correct", "incorrect"):
        xs = sorted((it for it in orig if it["label"] == lab), key=lambda it: it["sample_id"])
        picked += rnd.sample(xs, min(REPEAT_N // 2, len(xs)))
    return picked


def done_keys(path=RESULTS):
    return {(r["judge"], r["prompt"], r["variant"], r["sample_id"]) for r in jp.read_jsonl(path)}


# ---------------------------------------------------------------------------------------------- judging
def judge_one(judge, kind, it, seed=jp.SEED):
    msgs = jp.messages_for(kind, it["task"], it["code"], it["reference"])
    r = jp.call(judge, msgs, jp.COT_TOKENS[judge] if kind == "cot" else jp.MAX_TOKENS[kind], seed)
    verdict = jp.parse_verdict(r["text"])
    reasked = False
    tin, tout, cost = r["input_tokens"], r["output_tokens"], r["cost"]
    if verdict is None:  # one follow-up asking only for the verdict line (as in the pilot)
        reasked = True
        follow = msgs + [{"role": "assistant", "content": r["text"] or "(no answer)"},
                         {"role": "user", "content": jp.REASK}]
        # an API error here propagates: the item is an error (retried next run), not a missing verdict
        r2 = jp.call(judge, follow, jp.REASK_TOKENS, seed)
        verdict = jp.parse_verdict(r2["text"])
        tin, tout, cost = tin + r2["input_tokens"], tout + r2["output_tokens"], cost + r2["cost"]
    return {"judge": judge, "prompt": kind, "variant": it["variant"], "sample_id": it["sample_id"],
            "task_id": it["task_id"], "label": it["label"], "label_reason": it["label_reason"],
            "generator": it["generator"], "seed": seed, "verdict": verdict, "reasked": reasked, "finish": r.get("finish"),
            "provider": r.get("provider"), "input_tokens": tin, "output_tokens": tout, "cost": cost,
            "raw": r["text"][-2000:]}


def estimate(jobs):
    """Cost from the real average cost per (judge, prompt) in the pilot; cached calls cost nothing."""
    per = defaultdict(list)
    for r in jp.read_jsonl(PILOT):
        per[(r["judge"], r["prompt"])].append(r["cost"])
    est = defaultdict(float)
    for judge, kind, it in jobs:
        xs = per.get((judge, kind)) or [0.0]
        est[judge] += sum(xs) / len(xs)
    return est


# ---------------------------------------------------------------------------------------------- summary
def summary(rows):
    print("Balanced accuracy = mean of recall on correct and on incorrect; a missing verdict counts as WRONG.")
    print("flip = share of samples whose verdict differs from the same judge+prompt on the original "
          "(only samples judged in both).")
    orig = {(r["judge"], r["prompt"], r["sample_id"]): r["verdict"] for r in rows if r["variant"] == "original"}
    head = (f"{'judge':5} {'prompt':10} {'variant':12} {'n':>4} {'rec corr':>8} {'rec inc':>8} {'balanced':>8} "
            f"{'flip':>6} {'missing':>7} {'cut off':>7} {'cost':>8}")
    print(head)
    print("-" * len(head))
    for judge in jp.JUDGES:
        for kind in PROMPTS:
            for v in VARIANTS:
                rs = [r for r in rows if r["judge"] == judge and r["prompt"] == kind and r["variant"] == v]
                if not rs:
                    continue

                def rec(lab):
                    xs = [r for r in rs if r["label"] == lab]
                    return sum(r["verdict"] == lab for r in xs) / len(xs) if xs else float("nan")

                ac, ai = rec("correct"), rec("incorrect")
                pairs = [(r["verdict"], orig[(judge, kind, r["sample_id"])]) for r in rs
                         if (judge, kind, r["sample_id"]) in orig]
                flip = f"{sum(a != b for a, b in pairs) / len(pairs):6.0%}" if v != "original" and pairs else f"{'':6}"
                print(f"{judge:5} {kind:10} {v:12} {len(rs):4} {ac:8.0%} {ai:8.0%} {(ac + ai) / 2:8.0%} {flip} "
                      f"{sum(not r['verdict'] for r in rs):7} {sum(r['finish'] == 'length' for r in rs):7} "
                      f"${sum(r['cost'] for r in rs):7.4f}")
    print(f"\nTotal in the ledger: OpenRouter ${jp.spent('openrouter'):.4f}, OpenAI ${jp.spent('openai'):.4f} "
          f"(cap ${CAP_USD['openrouter']:.2f} / ${CAP_USD['openai']:.2f})")


def repeat_summary(rows):
    """Chance flip rate: second judgement (judge_repeat.jsonl) vs the first (originals in judge_full.jsonl)."""
    first = {(r["judge"], r["prompt"], r["sample_id"]): r["verdict"] for r in jp.read_jsonl(RESULTS)
             if r["variant"] == "original"}
    print("Noise baseline: share of samples whose verdict changed when judged again with another API seed "
          "(same prompt, same settings). Compare each variant's flip rate with this.")
    head = f"{'judge':5} {'prompt':10} {'n':>4} {'flip':>6} {'missing':>7} {'cost':>8}"
    print(head)
    print("-" * len(head))
    for judge in jp.JUDGES:
        for kind in PROMPTS:
            rs = [r for r in rows if r["judge"] == judge and r["prompt"] == kind]
            pairs = [(r["verdict"], first[(judge, kind, r["sample_id"])]) for r in rs
                     if (judge, kind, r["sample_id"]) in first]
            if not pairs:
                continue
            print(f"{judge:5} {kind:10} {len(pairs):4} {sum(a != b for a, b in pairs) / len(pairs):6.0%} "
                  f"{sum(not r['verdict'] for r in rs):7} ${sum(r['cost'] for r in rs):7.4f}")


# ---------------------------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--dry-run", action="store_true", help="no API calls: counts and estimated cost")
    ap.add_argument("--summary", action="store_true", help="no API calls: summarise judge_full.jsonl")
    ap.add_argument("--limit", type=int, help="only the first N samples of labelled.jsonl (and their variants)")
    ap.add_argument("--judges", nargs="*", default=list(jp.JUDGES), choices=list(jp.JUDGES))
    ap.add_argument("--prompts", nargs="*", default=PROMPTS, choices=PROMPTS)
    ap.add_argument("--variants", nargs="*", default=VARIANTS, choices=VARIANTS)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--repeat", action="store_true",
                    help=f"noise baseline: judge {REPEAT_N} originals again with seed {REPEAT_SEED} into {REPEAT_RESULTS.name}")
    args = ap.parse_args()

    results, seed = (REPEAT_RESULTS, REPEAT_SEED) if args.repeat else (RESULTS, jp.SEED)
    if args.summary:
        (repeat_summary if args.repeat else summary)(jp.read_jsonl(results))
        return

    jp.CAP_USD.update(CAP_USD)   # jp.call checks jp.CAP_USD
    items = load_items(args.limit)
    if args.repeat:
        items = repeat_items(items)
        args.variants = ["original"]
    done = done_keys(results)
    jobs = [(judge, kind, it) for v in args.variants for it in items if it["variant"] == v
            for judge in args.judges for kind in args.prompts
            if (judge, kind, v, it["sample_id"]) not in done]
    # interleave the judges so both backends work at the same time (originals still come first)
    jobs.sort(key=lambda j: VARIANTS.index(j[2]["variant"]))

    counts = defaultdict(int)
    for it in items:
        counts[it["variant"]] += 1
    print("Items per variant:", {v: counts[v] for v in VARIANTS if v in args.variants})
    print(f"Calls to make: {len(jobs)} ({len(done)} already in {results.name}); "
          f"judges {args.judges}, prompts {args.prompts}")
    est = estimate(jobs)
    print("Estimated cost at pilot prices, if nothing were cached: "
          + ", ".join(f"{j} ${v:.2f}" for j, v in est.items())
          + f". Spent so far: OpenRouter ${jp.spent('openrouter'):.4f}, OpenAI ${jp.spent('openai'):.4f}; "
            f"cap ${CAP_USD['openrouter']:.2f} / ${CAP_USD['openai']:.2f}.")
    if args.dry_run or not jobs:
        return

    lock = threading.Lock()
    errors, stop = [], threading.Event()
    start, n_done = time.time(), 0

    def work(job):
        if stop.is_set():
            return None
        judge, kind, it = job
        try:
            return judge_one(judge, kind, it, seed)
        except jp.CapReached as e:
            stop.set()
            return {"error": str(e)}
        except Exception as e:
            if "rejected 'reasoning off'" in str(e) or "rejected 'temperature" in str(e):
                stop.set()
            return {"error": f"{judge} {kind} {it['variant']} {it['sample_id']}: {type(e).__name__}: {str(e)[:200]}"}

    # Ctrl-C: drop the queued calls and exit at once (calls in progress are cached if they finish; nothing
    # half-written reaches the results file, which only this thread writes)
    pool, f = ThreadPoolExecutor(args.workers), open(results, "a")
    try:
        futures = [pool.submit(work, j) for j in jobs]
        for fut in as_completed(futures):
            res = fut.result()
            if res is None:
                continue
            with lock:
                if "error" in res:
                    errors.append(res["error"])
                    print("  ERROR:", res["error"], flush=True)
                else:
                    f.write(json.dumps(res) + "\n")
                    f.flush()
                n_done += 1
                if n_done % 100 == 0:
                    rate = n_done / (time.time() - start)
                    print(f"  {n_done}/{len(jobs)} done, ~{(len(jobs) - n_done) / rate / 60:.0f} min left; "
                          f"spent OpenRouter ${jp.spent('openrouter'):.3f}, OpenAI ${jp.spent('openai'):.3f}",
                          flush=True)
    except KeyboardInterrupt:
        stop.set()
        f.close()
        print(f"\nStopped (Ctrl-C) after {n_done} answers this run. Re-run the same command to go on.", flush=True)
        os._exit(130)   # don't wait for the calls in progress (they may be retrying for minutes)
    pool.shutdown()
    f.close()

    print(f"\nFinished: {n_done - len(errors)} answers saved, {len(errors)} errors"
          + (" (stopped early: see the errors above)" if stop.is_set() else "")
          + ". Re-run the same command to retry the errors; cached answers cost nothing.\n")
    (repeat_summary if args.repeat else summary)(jp.read_jsonl(results))
    if errors:
        sys.exit(1)


if __name__ == "__main__":
    main()
