# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this project is

A research project on **LLM-as-a-judge for code correctness**: can small LLM judges (Qwen3.5-9B via OpenRouter, GPT-6-Luna via OpenAI) tell whether a candidate Python function correctly implements a task? The dataset is built from McEval-Hard (227 Python tasks, `data/mceval_hard_python.parquet`, columns `task_id, original_mceval_id, prompt, tests`). The proposal and midway report PDFs in the root describe the research design.

There is no package, build system, linter or test suite: it is a set of standalone Python scripts run from the project root (they use relative paths like `outputs/...` and `data/...`, so always `cd` to the root first).

## Environment

```bash
source .venv/bin/activate          # Python 3.13; needs openai, pandas, pyarrow
export OPENROUTER_API_KEY=...      # generation, extra inputs, Qwen judge
export OPENAI_API_KEY=...          # GPT judge
python test_apis.py                # sanity-check both APIs and per-call cost
```

Keys come from the environment only — never write them into files. The project runs on a small fixed course budget (~$10 total), so every API-calling script has a hard `STOP_AT_USD` / `CAP_USD` cap and a `--limit`/`--n` pilot mode. Prefer pilot runs and `--dry-run` before full runs.

## Pipeline (run in order)

| Step | Script | Reads → Writes | API? |
|---|---|---|---|
| 0 | `fix_dataset.py` | copies the professor's corrected tests (only task 133 differs) into the parquet; idempotent | no |
| 1 | `generate_candidates.py [--limit N] [--models ...]` | parquet → `outputs/candidates.jsonl` | OpenRouter |
| 2 | `run_tests.py outputs/candidates.jsonl` | → `outputs/candidates_tested.jsonl` (`test_status`: pass/fail/error/timeout) | no |
| 3 | `build_references.py [--limit N] [--review CSV]` | → `outputs/extra_inputs.jsonl`, `references.jsonl`, `candidates_labelled.jsonl`; applies the final canonical review verdicts in `outputs/canonical_review_final.csv` (`--review` picks another verdicts CSV) | OpenRouter (extra inputs only; cached) |
| 4 | `select_samples.py` | → `outputs/samples.jsonl` (300 correct + 300 incorrect) | no |
| 5 | `make_labelled.py` | samples + references → `outputs/labelled.jsonl` | no |
| 6 | `judge_pilot.py [--dry-run] [--n N] [--judges qwen gpt]` | labelled → `outputs/judge_pilot.jsonl`, `judge_costs.jsonl`, `judge_cache/` | both |
| 7 | `make_refactorings.py [--limit N]` | labelled → `outputs/refactorings.jsonl` (rename / control_flow / dead_code per sample, each behaviour-checked: `status` ok / unchanged / behaviour_changed / parse_error) | no |
| 8 | `make_rewordings.py [--dry-run] [--limit N]` | tasks in samples → `outputs/rewordings_raw.jsonl` (cached), `rewordings.jsonl`, `rewording_review.html` + `_sheet.csv` (human sheet, no longer used) | OpenRouter |
| — | `make_rewording_packet.py` | rewordings → `outputs/rewording_review_gemini.md` (blind packet for the Gemini review layer; Gemini's CSV answer is saved as `rewording_review_gemini_code.txt`) | no |
| — | `make_final_rewording_review.py` | combines the 3 rewording review layers → `outputs/rewording_review_final.csv` (`final`: use / drop) | no |
| — | `make_canonical_review.py` | runs the canonical solutions on every compared input → `outputs/canonical_review.html` + blank `canonical_review_sheet.csv` for the inputs where canonical and reference disagree | no |
| — | `make_final_review.py` | combines the 3 canonical review layers → `outputs/canonical_review_final.csv` (drop an input if ANY layer drops it) | no |
| — | `compare_labels.py OLD NEW` | how two `labelled.jsonl` files differ (samples kept, labels flipped, tasks affected) | no |
| — | `make_spotcheck.py` | → `outputs/spotcheck_sheet.csv` (the 50 picks), `spotcheck_llm_packet.md` (blind packet for Claude and Gemini; answers saved as `spotcheck_claude.json` / `spotcheck_gemini.json`), `spotcheck.html` (cards for the human checker) | no |
| — | `make_final_spotcheck.py` | LLM answers → runs each INCORRECT counterexample on candidate + reference, writes `outputs/spotcheck_final.csv` and `spotcheck_human_sheet.csv` (the samples a person must check; never overwritten once filled in); re-run after the human pass for agreement numbers | no |
| — | `report_stats.py` | → `outputs/report_stats.md` (all dataset numbers for the report + integrity checks) | no |
| 9 | `judge_full.py [--dry-run] [--limit N] [--judges ...] [--workers N] [--repeat] [--summary]` | labelled + refactorings + rewordings → `outputs/judge_full.jsonl` (16,806 answers: 2 judges × 3 prompts × original + 4 variants; done), `--repeat` → `judge_repeat.jsonl` (noise baseline); env `QWEN_PROVIDER` pins a DeepInfra endpoint | both |
| 10 | `analyze_judges.py` | judge_full + judge_repeat → `outputs/judge_results.md` (RQ1/RQ2 tables with task-cluster bootstrap CIs, McNemar, flips vs chance with Holm, label-noise sensitivity, limitation numbers) | no |

Each script's module docstring documents its usage and outputs in detail — read it before changing a script.

## Key design points (span multiple files)

- **Generator models are deliberately not from the judges' families** (no Qwen/OpenAI). Four models from weak to strong (Llama 3.1 8B, Gemma 3 27B, Mistral Small 3.2, DeepSeek V3.2) so both correct and incorrect solutions exist. DeepSeek ignores "reasoning off" and is ~35× pricier, so it gets 1 sample/task vs 2 for others.
- **Labels are not just "passes the official tests"** because McEval-Hard tests are weak. `build_references.py` has an LLM write extra inputs from the task description only (never a solution), runs all candidates on test + extra inputs, and picks as reference the largest output-agreement group among test-passing candidates that spans ≥2 models (DeepSeek preferred). `correct` = passes tests AND matches reference on all inputs. `label_reason` values like `passes_tests_but_differs` mark the hardest incorrect cases; `UNCLEAR_OUTPUTS` (TIMEOUT, ValueError) don't count as disagreement.
- **Shared helpers are imported across scripts**: `run_tests.py` (`entry_point`, `import_lines`, `run_tests`), `build_references.py` (`run_on_inputs`, `literal_calls`), `select_samples.py` (`strip_comments_and_docstrings`). Changing these affects later steps.
- **Comments and docstrings are stripped** from sample code so the task description only reaches the judge via the prompt; stripped code is re-run to confirm identical behavior.
- **Program assembly**: tests run as `prompt imports + candidate code + test code` in a subprocess in a temp dir with a timeout (LLM-written code — keep it sandboxed this way). Both runners start the child with `run_tests.PYTHON_CMD` / `CHILD_ENV` (`-s -P`, env = only `PYTHONHASHSEED=0`) so set-order-dependent candidates give the same result every run; don't switch back to `-I`, which ignores `PYTHONHASHSEED`. Generated inputs get only `PER_INPUT_TIMEOUT` = 2 s each and a few (e.g. task 149, `get_special_primes(6)`) take nearly that long, so don't run `build_references.py` while other CPU-heavy jobs are running: timeouts change and so do labels. Under normal load, two runs give identical files.
- **Idempotent / resumable**: scripts skip work already present in their output files. Judge calls are cached in `outputs/judge_cache/<sha256(cfg, messages, max_tokens)>.json`, so changing a prompt, model config or `max_tokens` invalidates the cache (and costs money). Don't delete `outputs/` files casually — they represent paid API calls.
- **Judge prompts:** `judge_pilot_v2.py` (current) has three prompts, each comparison changing one thing: `zero_shot` (verdict only), `cot` (no reference; brief reasoning, at most 150 words; cap 4,000 tokens for Qwen, 1,500 for GPT) and `reference` (reference-guided, verdict only, no reasoning). zero_shot vs reference isolates the reference, zero_shot vs cot isolates reasoning. Verdicts are parsed from a final `VERDICT: CORRECT|INCORRECT` line; a missing verdict gets one follow-up, then counts as wrong. Model-side reasoning is off for all three with no fallback (a host that rejects "reasoning off" stops the run). The first v2 run (commit 533080b on main) had no cot and a reference prompt that still asked for brief reasoning. `judge_pilot.py` is the frozen v1 midway pilot (cot and reference both with "think step by step"); leave it as the record of those results. Sampling uses fixed seeds throughout (`SEED` constants) for reproducibility. Both judges run at temperature 0: GPT's is set in `JUDGES` (part of the cache key; the pilots used GPT's default temperature, so their GPT answers are not reused) and a host that rejects it stops the run. `judge_full.py --repeat` re-judges 100 originals with another API seed (`REPEAT_SEED`, in the cache key) into `outputs/judge_repeat.jsonl`: the chance flip rate to compare variant flip rates with. `outputs/judge_full_smoke_gpt_default_temp.jsonl` holds the first smoke test's GPT rows (default temperature), moved out of `judge_full.jsonl`.
- `mceval_hard_w_canonical_.jsonl` (root) is the professor's copy of the 227 tasks (`id` = our `task_id`, `task_id` = `original_mceval_id`) with Python `canonical_solution` **bodies** (prepend `prompt` to run). Canonical solutions are not always right either (e.g. task 159), so they're used to *flag* suspect generated inputs for manual review, not as ground truth. Verdicts: `invalid_input`/`ambiguous` → input dropped; `canonical_right` → the reference must return the canonical output. The 61 disagreeing inputs have **three review layers**: (1) Claude, `outputs/canonical_review_sheet.csv` (blank) → `canonical_review_verdicts.csv`, with full context in `canonical_review.html`; (2) Gemini, `outputs/gemini_vs_claude_verdict_review.md`; (3) manual (Mabel), `outputs/manual_canonical_review.csv`. Layers 2 and 3 worked blind from `outputs/review_packet.html` (no layer-1 verdicts, no solution code). All three CSVs share `row`, `task_id`, `input`, `verdict`. `make_final_review.py` merges them into `canonical_review_final.csv` (Gemini's verdicts are hard-coded there from the report, which lists only its differences from Claude): drop if any layer says `invalid_input`/`ambiguous`, to keep false negatives down; that file is what `build_references.py` applies.
- **Variants (RQ2):** the proposal's 4 per sample. Refactorings are Tree-sitter-located *text edits* (no reformatting) and never rename the entry function or its parameters (that would change the specified interface). Control flow applies to ~75% of samples (the rest have no if/else, while or for-range); report RQ2 for control flow on the samples where `status == ok`. Rewordings: only the docstring comes from the LLM (one per task, 160 tasks, shared by all samples of that task). Three review layers: (1) automatic checks in `make_rewordings.py` (examples, numbers, names, reworded; rough text tests, many false alarms, so only a failed `examples` check drops a task on its own); (2) Claude Opus 5.5, `outputs/rewording_review_claude.csv`; (3) Gemini, blind, from `rewording_review_gemini.md`. No human review. `make_final_rewording_review.py` drops a task if either Claude or Gemini says `changed_meaning` or the examples check failed (result: 149 use / 11 drop); RQ2 rewording runs should use only tasks with `final == use` in `rewording_review_final.csv`.
