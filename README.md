# How Robust Are Small Language Models as Code-Correctness Judges to Semantically Equivalent Changes?

Code and data for our Neural Code Analysis 2026 final project (Darren Ng, Tan Jia Wei, Yang Quan Kang Sean).
The report is `Neural Code Analysis - Final Project Report.docx`; the proposal and midway report are the two PDFs.

We test two small LLM judges, **Qwen3.5-9B** (open-weight, via OpenRouter on DeepInfra) and **GPT-6-Luna**
(OpenAI API), on whether a Python function correctly implements a task. The dataset has 600 solutions
(300 correct, 300 incorrect) to 160 tasks of McEval-Hard. Each sample is judged with three prompts
(`zero_shot`, `cot`, `reference`) and in four meaning-preserving variants (identifier renaming,
restructured control flow, inserted dead code, reworded task description): 16,806 verdicts, plus 600
repeat verdicts that measure how often a verdict changes by chance.

- **RQ1:** how accurate are the judges, and do chain-of-thought or a reference solution help?
- **RQ2:** do the meaning-preserving changes flip their verdicts, and in which direction?
- **RQ3:** does a reference solution reduce those flips?

## Reproduce the results without API keys or cost

Every API answer is committed (`outputs/judge_cache/`, `outputs/*.jsonl`), so the analysis runs offline:

```bash
python3 -m venv .venv && source .venv/bin/activate   # Python 3.13
pip install -r requirements.txt
python analyze_judges.py      # -> outputs/judge_results.md (every table and number in the report)
python report_stats.py        # -> outputs/report_stats.md (dataset numbers + integrity checks)
```

Both scripts make no API calls and use fixed seeds, so they give the same files every time.

## Run the whole pipeline

Run every script from the repository root (they use relative paths such as `outputs/...`). The scripts
that call an API need keys in the environment (never write them into files):

```bash
export OPENROUTER_API_KEY=...   # candidate generation, extra inputs, rewordings, Qwen judge
export OPENAI_API_KEY=...       # GPT judge
python test_apis.py             # check both APIs and the cost of one call
```

Every step is resumable and skips work already in its output files; paid answers are cached and never
paid for twice. Each API-calling script has a hard spending cap and a `--limit`/`--n` pilot mode, and
most have `--dry-run`. Each script's docstring documents its options and outputs in detail.

| Step | Script | Reads → writes | API |
|---|---|---|---|
| 0 | `fix_dataset.py` | applies the corrected tests (task 133) to `data/mceval_hard_python.parquet` | – |
| 1 | `generate_candidates.py` | tasks → `outputs/candidates.jsonl` (Llama 3.1 8B, Gemma 3 27B, Mistral Small 3.2, DeepSeek V3.2) | OpenRouter |
| 2 | `run_tests.py outputs/candidates.jsonl` | → `outputs/candidates_tested.jsonl` (pass / fail / error / timeout) | – |
| 3 | `build_references.py` | extra inputs, references and labels → `outputs/extra_inputs.jsonl`, `references.jsonl`, `candidates_labelled.jsonl` | OpenRouter (extra inputs) |
| 4 | `select_samples.py` | → `outputs/samples.jsonl` (300 correct + 300 incorrect) | – |
| 5 | `make_labelled.py` | → `outputs/labelled.jsonl` | – |
| 6 | `make_refactorings.py` | → `outputs/refactorings.jsonl` (rename / control_flow / dead_code, each behaviour-checked) | – |
| 7 | `make_rewordings.py` | → `outputs/rewordings.jsonl` (reworded docstrings + automatic checks) | OpenRouter |
| 8 | `judge_full.py` | → `outputs/judge_full.jsonl`; `--repeat` → `outputs/judge_repeat.jsonl` (noise baseline) | both |
| 9 | `analyze_judges.py` | → `outputs/judge_results.md` | – |

`build_references.py` gives each input only 2 seconds, so run it on an otherwise idle machine: under heavy
load, timeouts (and therefore labels) can change. Under normal load two runs give identical files.

### Review steps (between steps 3 and 9)

These produce the review material and merge the review verdicts; the verdicts themselves are committed.

| Script | Purpose |
|---|---|
| `make_canonical_review.py` | runs the tasks' canonical solutions (`mceval_hard_w_canonical_.jsonl`) on every compared input and lists the 61 inputs where canonical and reference disagree (`outputs/canonical_review.html`; the blind reviewers used `outputs/review_packet.html`) |
| `make_final_review.py` | merges the three review layers (Claude, Gemini, human) into `outputs/canonical_review_final.csv`, which `build_references.py` applies: an input is dropped if any layer calls it invalid or ambiguous |
| `make_rewording_packet.py` | blind review packet of the rewordings for Gemini (`outputs/rewording_review_gemini.md`) |
| `make_final_rewording_review.py` | merges the rewording checks and reviews into `outputs/rewording_review_final.csv` (149 used, 11 dropped) |
| `make_spotcheck.py`, `make_final_spotcheck.py` | the 50-label spot check (LLM packet, human sheet, `outputs/spotcheck_final.csv`) |
| `compare_labels.py OLD NEW` | shows how two `labelled.jsonl` files differ |
| `report_stats.py` | dataset numbers and integrity checks → `outputs/report_stats.md` |

### Earlier runs kept for the record

`judge_pilot.py` (midway pilot, `outputs/judge_pilot.jsonl`) and `judge_pilot_v2.py` (second pilot; its
prompts are the ones the full run uses) are not part of the final results.

## How labels are built

McEval-Hard's tests are weak (median four asserts per task), so passing them is not enough. An LLM writes
extra valid inputs from the task description only; all candidates run on tests + extra inputs; the
reference is the largest group of test-passing candidates from at least two models that agree on every
input. A candidate is **correct** if it passes the tests *and* matches the reference on every input.
Disagreements with the canonical solutions were reviewed in three layers (see above). A spot check found
that about 12% of the INCORRECT labels may be wrong, mostly among solutions that pass the tests but differ
from the reference; the report gives a sensitivity analysis.

## Sandboxing

Candidate code is LLM-written. It is only ever run in a subprocess, in a temporary directory, with a time
limit (`run_tests.py`, `build_references.py`). Keep it that way if you change the runners.

## Cost

Dataset construction cost $1.11 (OpenRouter) and the judge runs $1.83 (Qwen $1.12, GPT $0.71).
