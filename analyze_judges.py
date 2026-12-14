"""
Analysis of the full judge run for the report (no API calls): RQ1 and RQ2 with confidence intervals and tests.

Reads   outputs/judge_full.jsonl     all answers (judge x prompt x variant x sample)
        outputs/judge_repeat.jsonl   noise baseline: 100 originals judged again with another API seed
        outputs/labelled.jsonl       the 600 samples (task ids for the bootstrap)
        outputs/spotcheck_final.csv, outputs/rewording_review_final.csv, outputs/judge_costs.jsonl (limitations)
Writes  outputs/judge_results.md     every table for the report, with a short note on how each was computed

Measures
  - A missing verdict counts as WRONG (as in the pilot and judge_full.py).
  - recall correct  = share of correct samples the judge accepts; recall incorrect = share of incorrect ones it
    rejects; balanced accuracy (BA) = their mean. On the originals (300/300) BA equals plain accuracy.
  - flip = the verdict on a variant differs from the verdict of the same judge + prompt on the original sample.
    chance flip = the verdict differs when the unchanged original is judged again (judge_repeat.jsonl).

Statistics
  - 95% confidence intervals: cluster bootstrap over TASKS (B resamples of the 160 tasks with replacement,
    fixed seed), because samples of the same task are not independent. Every statistic uses the same resamples,
    so differences are paired.
  - p-values: two-sided bootstrap p (twice the smaller share of resampled differences on either side of 0;
    "<0.001" when no resample crosses 0). For RQ1 an exact McNemar test on the per-sample right/wrong pairs is
    given too (it ignores the task clustering, so the bootstrap is the main result).
  - RQ2 runs 24 tests (2 judges x 3 prompts x 4 variants); Holm-adjusted p-values are given for those.
  - MAD (proposal): mean over the 4 variants of |accuracy on variant - accuracy on the same originals|.
  - RQ3: reference vs zero_shot flip rates, raw and after subtracting each prompt's chance flip rate (Holm, 8 tests).
  - One sample per task (midway report): 1000 random picks of one sample per task; mean and range over picks.

Usage (project folder, venv active):  python analyze_judges.py
"""
import csv
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

OUT = Path("outputs")
RESULTS_MD = OUT / "judge_results.md"
B = 4000
SEED = 2026
JUDGES = ["qwen", "gpt"]
PROMPTS = ["zero_shot", "cot", "reference"]
VARIANTS = ["rename", "control_flow", "dead_code", "reworded"]
NAMES = {"qwen": "Qwen3.5-9B", "gpt": "GPT-6-Luna"}


def read_jsonl(path):
    return [json.loads(l) for l in open(path) if l.strip()]


# ---------------------------------------------------------------------------------------------- data
full = read_jsonl(OUT / "judge_full.jsonl")
repeat = read_jsonl(OUT / "judge_repeat.jsonl")
samples = read_jsonl(OUT / "labelled.jsonl")
TASKS = sorted({str(s["task_id"]) for s in samples})
TIDX = {t: i for i, t in enumerate(TASKS)}
T = len(TASKS)
INFO = {s["sample_id"]: s for s in samples}

V = {(r["judge"], r["prompt"], r["variant"], r["sample_id"]): r for r in full}
R = {(r["judge"], r["prompt"], r["sample_id"]): r for r in repeat}
assert len(V) == len(full), "duplicate rows in judge_full.jsonl"

rng = np.random.default_rng(SEED)
W = rng.multinomial(T, np.full(T, 1 / T), size=B).astype(float)  # (B, T): how often each task is drawn


# ---------------------------------------------------------------------------------------------- bootstrap
class Ratio:
    """A ratio of per-sample values over a set of samples: point estimate + its B bootstrap values."""

    def __init__(self, pairs):  # pairs: (task_id, value)
        pairs = list(pairs)
        self.n = len(pairs)
        idx = np.array([TIDX[str(t)] for t, _ in pairs], dtype=int)
        val = np.array([float(v) for _, v in pairs])
        num = np.bincount(idx, weights=val, minlength=T)
        den = np.bincount(idx, minlength=T).astype(float)
        self.point = num.sum() / den.sum() if den.sum() else float("nan")
        with np.errstate(invalid="ignore", divide="ignore"):
            self.boot = (W @ num) / (W @ den)


def ci(boot):
    b = boot[~np.isnan(boot)]
    return np.percentile(b, 2.5), np.percentile(b, 97.5)


def pval(diff_boot):
    d = diff_boot[~np.isnan(diff_boot)]
    return min(1.0, 2 * min((d <= 0).mean(), (d >= 0).mean()))


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, run = [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - rank) * ps[i]))
        adj[i] = run
    return adj


def mcnemar(b, c):
    """Exact two-sided McNemar p from the discordant counts b and c."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)


def pct(x):
    return f"{100 * x:.1f}%"


def pci(r_point, boot):
    lo, hi = ci(boot)
    return f"{100 * r_point:.1f}% [{100 * lo:.1f}, {100 * hi:.1f}]"


def dci(point, boot, unit="pts"):
    lo, hi = ci(boot)
    return f"{100 * point:+.1f} [{100 * lo:+.1f}, {100 * hi:+.1f}]"


def fp(p):
    return "<0.001" if p < 0.001 else f"{p:.3f}"


def right(r):
    return r["verdict"] == r["label"]


def ba(rows):
    """Balanced accuracy of a list of rows: (point, boot, recall-correct Ratio, recall-incorrect Ratio)."""
    rc = Ratio((r["task_id"], right(r)) for r in rows if r["label"] == "correct")
    ri = Ratio((r["task_id"], right(r)) for r in rows if r["label"] == "incorrect")
    return (rc.point + ri.point) / 2, (rc.boot + ri.boot) / 2, rc, ri


def rows_of(judge, prompt, variant, ids=None):
    rs = [r for (j, p, v, s), r in V.items() if j == judge and p == prompt and v == variant]
    return [r for r in rs if ids is None or r["sample_id"] in ids]


md = []
w = md.append

# ---------------------------------------------------------------------------------------------- overview
w("# Judge results (full run)\n")
w(f"Generated by `analyze_judges.py` from `outputs/judge_full.jsonl` ({len(full)} answers) and "
  f"`outputs/judge_repeat.jsonl` ({len(repeat)} answers). 95% confidence intervals in brackets: cluster "
  f"bootstrap over the {T} tasks ({B} resamples, seed {SEED}). A missing verdict counts as wrong. "
  f"BA = balanced accuracy = mean of recall on correct and on incorrect samples.\n")
cnt = Counter((r["judge"], r["variant"]) for r in full)
w("| judge | " + " | ".join(["original"] + VARIANTS) + " |")
w("|---|" + "---|" * (1 + len(VARIANTS)))
for j in JUDGES:
    w(f"| {NAMES[j]} | " + " | ".join(str(cnt[(j, v)] // 3) for v in ["original"] + VARIANTS) + " |")
w("\nItems judged per variant (each with all 3 prompts). Control flow only exists where the code has an if/else, "
  "while or for-range; rename skips samples with nothing to rename; reworded only covers tasks whose rewording "
  "passed review (149 of 160 tasks).\n")

# ---------------------------------------------------------------------------------------------- RQ1
w("## RQ1: how well do the judges do on the original samples?\n")
w("| judge | prompt | recall correct | recall incorrect | BA | missing | follow-ups | cut off |")
w("|---|---|---|---|---|---|---|---|")
ORIG = {}
for j in JUDGES:
    for p in PROMPTS:
        rs = rows_of(j, p, "original")
        point, boot, rc, ri = ba(rs)
        ORIG[(j, p)] = (point, boot, rs)
        w(f"| {NAMES[j]} | {p} | {pci(rc.point, rc.boot)} | {pci(ri.point, ri.boot)} | **{pci(point, boot)}** | "
          f"{sum(not r['verdict'] for r in rs)} | {sum(r['reasked'] for r in rs)} | "
          f"{sum(r['finish'] == 'length' for r in rs)} |")
w("\n*follow-ups*: answers without a verdict line that got the one follow-up question; *cut off*: answers that hit "
  "the token limit (all got a verdict through the follow-up).\n")

w("### RQ1 comparisons (paired, same 600 samples)\n")
w("Δ = second minus first, in percentage points. McNemar: exact test on the samples one setting gets right and "
  "the other wrong (b = only the first right, c = only the second right).\n")
w("| judge | comparison | Δ BA | Δ recall correct | Δ recall incorrect | bootstrap p | McNemar b / c | McNemar p |")
w("|---|---|---|---|---|---|---|---|")


def compare(rows_a, rows_b, label_a, label_b, who):
    ids = {r["sample_id"] for r in rows_a} & {r["sample_id"] for r in rows_b}
    a = {r["sample_id"]: r for r in rows_a if r["sample_id"] in ids}
    b = {r["sample_id"]: r for r in rows_b if r["sample_id"] in ids}
    pa, ba_a, rca, ria = ba(list(a.values()))
    pb, ba_b, rcb, rib = ba(list(b.values()))
    d = ba_b - ba_a
    nb = sum(right(a[s]) and not right(b[s]) for s in ids)
    nc = sum(right(b[s]) and not right(a[s]) for s in ids)
    w(f"| {who} | {label_a} → {label_b} | **{dci(pb - pa, d)}** | {dci(rcb.point - rca.point, rcb.boot - rca.boot)} | "
      f"{dci(rib.point - ria.point, rib.boot - ria.boot)} | {fp(pval(d))} | {nb} / {nc} | {fp(mcnemar(nb, nc))} |")


for j in JUDGES:
    compare(ORIG[(j, "zero_shot")][2], ORIG[(j, "cot")][2], "zero_shot", "cot (reasoning)", NAMES[j])
    compare(ORIG[(j, "zero_shot")][2], ORIG[(j, "reference")][2], "zero_shot", "reference", NAMES[j])
for p in PROMPTS:
    compare(ORIG[("qwen", p)][2], ORIG[("gpt", p)][2], "Qwen", "GPT", p)
w("\nzero_shot → cot isolates reasoning; zero_shot → reference isolates the reference; Qwen → GPT compares the "
  "judges on the same prompt.\n")

# ---------------------------------------------------------------------------------------------- RQ1 breakdowns
w("### Where the judges fail (originals)\n")
w("Share of samples judged right, by how the label was decided. `passes_tests_but_differs`: passes the official "
  "tests but gives a different output from the reference on extra inputs (the hardest incorrect group, and the "
  "noisiest label, see Limitations).\n")
groups = sorted({r["label_reason"] for r in full}, key=lambda g: (not g.startswith("passes_tests_and"), g))
w("| judge | prompt | " + " | ".join(f"{g} (n={sum(1 for s in samples if s['label_reason'] == g)})" for g in groups) + " |")
w("|---|---|" + "---|" * len(groups))
for j in JUDGES:
    for p in PROMPTS:
        rs = ORIG[(j, p)][2]
        cells = []
        for g in groups:
            x = Ratio((r["task_id"], right(r)) for r in rs if r["label_reason"] == g)
            cells.append(pci(x.point, x.boot) if x.n >= 20 else f"{pct(x.point)} (n={x.n})")
        w(f"| {NAMES[j]} | {p} | " + " | ".join(cells) + " |")

w("\nBy generator model (recall correct / recall incorrect; n correct / n incorrect in the header):\n")
gens = sorted({s["model"] for s in samples})
hdr = []
for g in gens:
    nc = sum(1 for s in samples if s["model"] == g and s["label"] == "correct")
    ni = sum(1 for s in samples if s["model"] == g and s["label"] == "incorrect")
    hdr.append(f"{g.split('/')[-1]} ({nc} / {ni})")
w("| judge | prompt | " + " | ".join(hdr) + " |")
w("|---|---|" + "---|" * len(gens))
for j in JUDGES:
    for p in PROMPTS:
        rs = ORIG[(j, p)][2]
        cells = []
        for g in gens:
            c = [right(r) for r in rs if r["generator"] == g and r["label"] == "correct"]
            i = [right(r) for r in rs if r["generator"] == g and r["label"] == "incorrect"]
            cells.append(f"{pct(sum(c) / len(c)) if c else '–'} / {pct(sum(i) / len(i)) if i else '–'}")
        w(f"| {NAMES[j]} | {p} | " + " | ".join(cells) + " |")
w("\nDeepSeek V3.2 has only a handful of samples (1 sample per task by design); read its column with care.\n")

# ---------------------------------------------------------------------------------------------- RQ2
w("## RQ2: are the judges robust to meaning-preserving changes?\n")
w("### Noise baseline: how often does a verdict change by chance?\n")
rep_ids = sorted({r["sample_id"] for r in repeat})
w(f"{len(rep_ids)} original samples ({sum(INFO[s]['label'] == 'correct' for s in rep_ids)} correct, "
  f"{sum(INFO[s]['label'] == 'incorrect' for s in rep_ids)} incorrect, fixed seed) judged a second time with "
  f"another API seed, same prompt and settings (temperature 0 for both judges).\n")
w("| judge | prompt | chance flip rate |")
w("|---|---|---|")
CHANCE = {}
for j in JUDGES:
    for p in PROMPTS:
        x = Ratio((R[(j, p, s)]["task_id"], R[(j, p, s)]["verdict"] != V[(j, p, "original", s)]["verdict"])
                  for s in rep_ids if (j, p, s) in R)
        CHANCE[(j, p)] = x
        w(f"| {NAMES[j]} | {p} | {pci(x.point, x.boot)} |")
w("\nEven at temperature 0 neither API is fully deterministic. A variant's flip rate is only evidence of "
  "sensitivity to the change where it is clearly above this chance rate.\n")

w("### Flip rates against chance\n")
w("flip = verdict on the variant differs from the verdict on the original. Δ = variant flip rate − chance flip "
  "rate (percentage points). p: bootstrap, joint over tasks; Holm: adjusted over the 24 tests.\n")
tests = []
for j in JUDGES:
    for p in PROMPTS:
        for v in VARIANTS:
            rs = rows_of(j, p, v)
            fl = Ratio((r["task_id"], r["verdict"] != V[(j, p, "original", r["sample_id"])]["verdict"]) for r in rs)
            d = fl.boot - CHANCE[(j, p)].boot
            tests.append((j, p, v, fl, d, pval(d)))
adj = holm([t[5] for t in tests])
w("| judge | prompt | variant | n | flip rate | chance | Δ vs chance | p | Holm p |")
w("|---|---|---|---|---|---|---|---|---|")
for (j, p, v, fl, d, pv), pa in zip(tests, adj):
    c = CHANCE[(j, p)]
    star = " **✓**" if pa < 0.05 else ""
    w(f"| {NAMES[j]} | {p} | {v} | {fl.n} | {pci(fl.point, fl.boot)} | {pct(c.point)} | "
      f"{dci(fl.point - c.point, d)} | {fp(pv)} | {fp(pa)}{star} |")
w("\n✓ = above chance after Holm correction (p < 0.05). The baseline has 100 samples per row, so its chance rate "
  "is itself uncertain by several points; that is included in the intervals and p-values.\n")

w("### Accuracy change on the variants (paired, same samples)\n")
w("Δ BA = BA on the variant − BA on the same samples' originals.\n")
w("| judge | prompt | " + " | ".join(VARIANTS) + " |")
w("|---|---|" + "---|" * len(VARIANTS))
DELTA = {}   # (judge, prompt, variant) -> {"ba"|"rc"|"ri": (point, boot)}: variant minus original, same samples
for j in JUDGES:
    for p in PROMPTS:
        cells = []
        for v in VARIANTS:
            rv = rows_of(j, p, v)
            ids = {r["sample_id"] for r in rv}
            pv_, bv, rcv, riv = ba(rv)
            po, bo, rco, rio = ba(rows_of(j, p, "original", ids))
            dd = bv - bo
            DELTA[(j, p, v)] = {"ba": (pv_ - po, dd), "rc": (rcv.point - rco.point, rcv.boot - rco.boot),
                                "ri": (riv.point - rio.point, riv.boot - rio.boot)}
            cells.append(f"{dci(pv_ - po, dd)} (p {fp(pval(dd))})")
        w(f"| {NAMES[j]} | {p} | " + " | ".join(cells) + " |")


def mad(j, p, key):
    """Mean absolute deviation from the original over the 4 variants: (point, boot)."""
    pts = [abs(DELTA[(j, p, v)][key][0]) for v in VARIANTS]
    boots = np.mean([np.abs(DELTA[(j, p, v)][key][1]) for v in VARIANTS], axis=0)
    return float(np.mean(pts)), boots


w("\n### Mean absolute deviation (MAD) from the original accuracy\n")
w("MAD = mean over the 4 variants of |accuracy on the variant − accuracy on the same samples' originals|, in "
  "percentage points; computed for recall on correct code, recall on incorrect code and BA. MAD counts a drop and "
  "a rise alike, so it is never negative; the bootstrap interval of an absolute value is biased upwards near 0.\n")
w("| judge | prompt | MAD recall correct | MAD recall incorrect | MAD BA |")
w("|---|---|---|---|---|")
for j in JUDGES:
    for p in PROMPTS:
        cells = []
        for key in ("rc", "ri", "ba"):
            pt, bt = mad(j, p, key)
            lo, hi = ci(bt)
            cells.append(f"{100 * pt:.1f} [{100 * lo:.1f}, {100 * hi:.1f}]")
        w(f"| {NAMES[j]} | {p} | " + " | ".join(cells) + " |")

w("\n### Which way do the verdicts flip?\n")
w("Counts of flipped verdicts. *harsher*: a correct sample accepted on the original is rejected on the variant; "
  "*more lenient*: an incorrect sample rejected on the original is accepted on the variant; the other two are "
  "the reverse (the change fixes a mistake). *net* = (fixed − broken) in samples judged right. The chance row "
  "is the same count for the repeat (100 samples, so scale by the n column).\n")
w("| judge | prompt | variant | n | harsher (correct: accept→reject) | more lenient (incorrect: reject→accept) | "
  "fixed: reject→accept on correct | fixed: accept→reject on incorrect | net right |")
w("|---|---|---|---|---|---|---|---|---|")
for j in JUDGES:
    for p in PROMPTS:
        for v in ["chance"] + VARIANTS:
            if v == "chance":
                pairs = [(INFO[s]["label"], V[(j, p, "original", s)]["verdict"], R[(j, p, s)]["verdict"])
                         for s in rep_ids if (j, p, s) in R]
            else:
                pairs = [(r["label"], V[(j, p, "original", r["sample_id"])]["verdict"], r["verdict"])
                         for r in rows_of(j, p, v)]
            harsh = sum(l == "correct" and a == "correct" and b != "correct" for l, a, b in pairs)
            lenient = sum(l == "incorrect" and a == "incorrect" and b == "correct" for l, a, b in pairs)
            fix_c = sum(l == "correct" and a != "correct" and b == "correct" for l, a, b in pairs)
            fix_i = sum(l == "incorrect" and a != "incorrect" and b == "incorrect" for l, a, b in pairs)
            net = fix_c + fix_i - harsh - lenient
            name = f"*{v}*" if v == "chance" else v
            w(f"| {NAMES[j]} | {p} | {name} | {len(pairs)} | {harsh} | {lenient} | {fix_c} | {fix_i} | {net:+d} |")

# ---------------------------------------------------------------------------------------------- RQ3
w("\n## RQ3: does a reference solution make the judges more robust?\n")
w("Compares the reference prompt with zero_shot: the same judge, the same samples and variants, the only "
  "difference is the reference solution in the prompt (cot is not the comparison: it also adds reasoning). "
  "Paired per sample: a flip is computed per prompt against that prompt's own verdict on the original.\n")
w("- *Δ flip* = flip rate with reference − flip rate with zero_shot (negative = the reference reduces flips).")
w("- *Δ excess* = the same difference after subtracting each prompt's chance flip rate (noise baseline), because "
  "the two prompts are not equally noisy (e.g. GPT: 8% vs 3% by chance).")
w("- p: bootstrap over tasks; Holm over the 8 tests of each column.\n")
rq3 = []
for j in JUDGES:
    for v in VARIANTS:
        fl = {}
        for p in ("zero_shot", "reference"):
            fl[p] = {r["sample_id"]: (r["task_id"], r["verdict"] != V[(j, p, "original", r["sample_id"])]["verdict"])
                     for r in rows_of(j, p, v)}
        ids = sorted(set(fl["zero_shot"]) & set(fl["reference"]))
        fz = Ratio(fl["zero_shot"][s] for s in ids)
        fr = Ratio(fl["reference"][s] for s in ids)
        d_raw = fr.boot - fz.boot
        d_exc = (fr.boot - CHANCE[(j, "reference")].boot) - (fz.boot - CHANCE[(j, "zero_shot")].boot)
        pt_exc = (fr.point - CHANCE[(j, "reference")].point) - (fz.point - CHANCE[(j, "zero_shot")].point)
        rq3.append((j, v, len(ids), fz, fr, d_raw, pval(d_raw), pt_exc, d_exc, pval(d_exc)))
adj_raw = holm([t[6] for t in rq3])
adj_exc = holm([t[9] for t in rq3])
w("| judge | variant | n | flip zero_shot | flip reference | Δ flip | p (Holm) | Δ excess over chance | p (Holm) |")
w("|---|---|---|---|---|---|---|---|---|")
for (j, v, n, fz, fr, d_raw, p_raw, pt_exc, d_exc, p_exc), a_raw, a_exc in zip(rq3, adj_raw, adj_exc):
    w(f"| {NAMES[j]} | {v} | {n} | {pct(fz.point)} | {pct(fr.point)} | {dci(fr.point - fz.point, d_raw)} | "
      f"{fp(p_raw)} ({fp(a_raw)}) | {dci(pt_exc, d_exc)} | {fp(p_exc)} ({fp(a_exc)}) |")

w("\nAccuracy deviation with and without the reference (MAD of BA, from the MAD table; Δ = reference − zero_shot, "
  "negative = the reference keeps accuracy steadier):\n")
w("| judge | MAD BA zero_shot | MAD BA reference | Δ MAD | p |")
w("|---|---|---|---|---|")
for j in JUDGES:
    pz, bz = mad(j, "zero_shot", "ba")
    pr, br = mad(j, "reference", "ba")
    w(f"| {NAMES[j]} | {100 * pz:.1f} | {100 * pr:.1f} | {dci(pr - pz, br - bz)} | {fp(pval(br - bz))} |")

# ---------------------------------------------------------------------------------------------- one per task
D = 1000
w("\n## Robustness check: one sample per task\n")
w(f"Samples of the same task are not independent (up to 2 correct + 2 incorrect per task). The intervals above "
  f"already account for this (bootstrap over tasks); as promised in the midway report, the main numbers are also "
  f"recomputed on one sample per task: {D} random picks of one sample from each of the {T} tasks (fixed seed), "
  f"giving the mean over picks and, in brackets, the 2.5–97.5% range over picks (how much the choice of sample "
  f"matters, not a confidence interval).\n")
by_task = defaultdict(list)
for s_ in samples:
    by_task[str(s_["task_id"])].append(s_["sample_id"])
prng = np.random.default_rng(SEED + 1)
PICKS = [[by_task[t][k] for t, k in zip(TASKS, prng.integers(0, 10 ** 6, T) % np.array([len(by_task[t]) for t in TASKS]))]
         for _ in range(D)]


def per_pick(fn):
    vals = np.array([fn(set(pk)) for pk in PICKS])
    return vals.mean(), np.percentile(vals, 2.5), np.percentile(vals, 97.5), vals


def ba_ids(j, p, v, ids):
    rs = [V[(j, p, v, s_)] for s_ in ids if (j, p, v, s_) in V]
    c = [right(r) for r in rs if r["label"] == "correct"]
    i = [right(r) for r in rs if r["label"] == "incorrect"]
    return (np.mean(c) + np.mean(i)) / 2


def fmt_pick(m, lo, hi, sign=False):
    f, u = ("+.1f", "") if sign else (".1f", "%")   # signed values are differences in points
    return f"{100 * m:{f}}{u} [{100 * lo:{f}}, {100 * hi:{f}}]"


w("| judge | prompt | BA, all 600 | BA, one per task |")
w("|---|---|---|---|")
for j in JUDGES:
    for p in PROMPTS:
        m, lo, hi, _ = per_pick(lambda ids: ba_ids(j, p, "original", ids))
        w(f"| {NAMES[j]} | {p} | {pct(ORIG[(j, p)][0])} | {fmt_pick(m, lo, hi)} |")
w("\nRQ1 comparisons (Δ BA in points; *same sign* = share of picks where the difference has the same sign as "
  "with all 600 samples):\n")
w("| judge | comparison | Δ BA, all 600 | Δ BA, one per task | same sign |")
w("|---|---|---|---|---|")
for j in JUDGES:
    for p2 in ("cot", "reference"):
        full_d = ORIG[(j, p2)][0] - ORIG[(j, "zero_shot")][0]
        m, lo, hi, vals = per_pick(lambda ids: ba_ids(j, p2, "original", ids) - ba_ids(j, "zero_shot", "original", ids))
        w(f"| {NAMES[j]} | zero_shot → {p2} | {100 * full_d:+.1f} | {fmt_pick(m, lo, hi, True)} | "
          f"{pct(np.mean(np.sign(vals) == np.sign(full_d)))} |")
w("\nRQ2 flip rates, one per task (only picks whose sample has that variant count), next to all samples:\n")
w("| judge | prompt | " + " | ".join(VARIANTS) + " |")
w("|---|---|" + "---|" * len(VARIANTS))
for j in JUDGES:
    for p in PROMPTS:
        cells = []
        for v in VARIANTS:
            def flip_ids(ids):
                rs = [V[(j, p, v, s_)] for s_ in ids if (j, p, v, s_) in V]
                return np.mean([r["verdict"] != V[(j, p, "original", r["sample_id"])]["verdict"] for r in rs])
            m, lo, hi, _ = per_pick(flip_ids)
            full_f = next(t[3].point for t in tests if t[:3] == (j, p, v))
            cells.append(f"{pct(full_f)} → {fmt_pick(m, lo, hi)}")
        w(f"| {NAMES[j]} | {p} | " + " | ".join(cells) + " |")

# ---------------------------------------------------------------------------------------------- sensitivity
w("\n## Sensitivity to label noise (originals)\n")
spot = list(csv.DictReader(open(OUT / "spotcheck_final.csv")))
human_flip = {r["sample_id"]: r["human"].strip().lower() for r in spot
              if r["human"].strip() and r["human"].strip().lower() != r["label"].strip().lower()}
w("BA under three label sets: (a) labels as built; (b) without the `passes_tests_but_differs` samples (the "
  f"group where the spot check found most label errors); (c) labels as built, but the {len(human_flip)} "
  "spot-checked samples a human judged differently set to the human verdict.\n")
w("| judge | prompt | (a) as built | (b) without passes_tests_but_differs | (c) human-corrected spot check |")
w("|---|---|---|---|---|")
for j in JUDGES:
    for p in PROMPTS:
        rs = ORIG[(j, p)][2]
        a_ = ba(rs)
        b_ = ba([r for r in rs if r["label_reason"] != "passes_tests_but_differs"])
        c_ = ba([dict(r, label=human_flip.get(r["sample_id"], r["label"])) for r in rs])
        w(f"| {NAMES[j]} | {p} | {pci(a_[0], a_[1])} | {pci(b_[0], b_[1])} | {pci(c_[0], c_[1])} |")
w("\nIf a conclusion in RQ1 holds under all three, label noise does not drive it.\n")

# ---------------------------------------------------------------------------------------------- limitations
w("## Numbers for the limitations section\n")
ptbd = [r for r in spot if r["group"] == "passes_tests_but_differs"]
final = lambda r: (r["human"] or r["label"]).strip().upper()   # no human verdict = everyone agreed with the label
ptbd_wrong = sum(final(r) == "CORRECT" and r["label"].upper() == "INCORRECT" for r in ptbd)
n_ptbd_all = sum(1 for s in samples if s["label_reason"] == "passes_tests_but_differs")
n_inc = sum(1 for s in samples if s["label"] == "incorrect")
human_rows = [r for r in spot if r["human"].strip()]
w(f"- **Label noise.** Spot check of {len(spot)} samples (Claude + Gemini blind, then a human on the "
  f"{len(human_rows)} where they disagreed with the label or each other, plus agreed controls). The human "
  f"disagreed with the label on {len(human_flip)} of {len(human_rows)}. In the `passes_tests_but_differs` group, "
  f"{ptbd_wrong} of {len(ptbd)} checked samples labelled INCORRECT are judged CORRECT; scaled to all {n_ptbd_all} "
  f"such samples that is about {round(ptbd_wrong / len(ptbd) * n_ptbd_all)} of the {n_inc} INCORRECT labels "
  f"(~{100 * ptbd_wrong / len(ptbd) * n_ptbd_all / n_inc:.0f}%). Labels were kept as built (see the sensitivity "
  "table). 3 samples are INCORRECT only through the strict output comparison (0 vs 0.0 in "
  "93-llama-3.1-8b-instruct-4; list order in 82-deepseek-v3.2-0 and 82-mistral-small-3.2-24b-instruct-3).")
qc = [r for r in full if r["judge"] == "qwen" and r["prompt"] == "cot"]
w(f"- **Cut-off reasoning.** {sum(r['finish'] == 'length' for r in qc)} of {len(qc)} Qwen cot answers "
  f"({pct(sum(r['finish'] == 'length' for r in qc) / len(qc))}) hit the 4,000-token limit; all got a verdict "
  f"from the follow-up question. Missing verdicts in the whole run: {sum(not r['verdict'] for r in full)}. "
  f"Follow-ups in the whole run: {sum(r['reasked'] for r in full)}.")
w(f"- **Nondeterminism.** Both judges ran at temperature 0 with a fixed seed, yet re-judging changed "
  + ", ".join(f"{NAMES[j]} {p} {pct(CHANCE[(j, p)].point)}" for j in JUDGES for p in PROMPTS)
  + " of verdicts (noise baseline above).")
prov = Counter((r["judge"], r["provider"]) for r in full)
w(f"- **Hosts.** " + ", ".join(f"{NAMES[j]}: {n} answers from {h}" for (j, h), n in sorted(prov.items()))
  + ". All Qwen answers come from DeepInfra (bf16, no fallback to other hosts). Because the standard DeepInfra "
  "endpoint throttled requests (HTTP 429), the last ~5,300 Qwen calls used DeepInfra's priority endpoint (same "
  "host, same bf16 weights). GPT was run at temperature 0 (the pilots used the API default).")
rw = list(csv.DictReader(open(OUT / "rewording_review_final.csv")))
w(f"- **Rewording review.** {sum(r['final'] == 'use' for r in rw)} of {len(rw)} rewordings used, "
  f"{sum(r['final'] != 'use' for r in rw)} dropped. Reviewed by automatic checks, Claude and Gemini (blind); "
  "no human review.")
w(f"- **Variant coverage.** control_flow exists for {cnt[('gpt', 'control_flow')] // 3} of 600 samples, rename for "
  f"{cnt[('gpt', 'rename')] // 3}, dead_code for {cnt[('gpt', 'dead_code')] // 3}, reworded for "
  f"{cnt[('gpt', 'reworded')] // 3} (only behaviour-preserving refactorings and accepted rewordings).")
cost = defaultdict(float)
for r in full + repeat:
    cost[r["judge"]] += r["cost"]
w(f"- **Cost.** Full run + noise baseline: " + ", ".join(f"{NAMES[j]} ${cost[j]:.2f}" for j in JUDGES)
  + f" (whole project ledger: OpenRouter ${sum(r['cost'] for r in read_jsonl(OUT / 'judge_costs.jsonl') if r['backend'] == 'openrouter'):.2f}, "
  f"OpenAI ${sum(r['cost'] for r in read_jsonl(OUT / 'judge_costs.jsonl') if r['backend'] == 'openai'):.2f}).")

RESULTS_MD.write_text("\n".join(md) + "\n")
print(f"wrote {RESULTS_MD}")
