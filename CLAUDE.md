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
| 1 | `generate_candidates.py [--limit N] [--models ...]` | parquet → `outputs/candidates.jsonl` | OpenRouter |
| 2 | `run_tests.py outputs/candidates.jsonl` | → `outputs/candidates_tested.jsonl` (`test_status`: pass/fail/error/timeout) | no |
| 3 | `build_references.py [--limit N]` | → `outputs/extra_inputs.jsonl`, `references.jsonl`, `candidates_labelled.jsonl` | OpenRouter (extra inputs only) |
| 4 | `select_samples.py` | → `outputs/samples.jsonl` (300 correct + 300 incorrect) | no |
| 5 | `make_labelled.py` | samples + references → `outputs/labelled.jsonl` | no |
| 6 | `judge_pilot.py [--dry-run] [--n N] [--judges qwen gpt]` | labelled → `outputs/judge_pilot.jsonl`, `judge_costs.jsonl`, `judge_cache/` | both |
| — | `make_spotcheck.py` | → `outputs/spotcheck.html`, `spotcheck_sheet.csv` (50 samples for manual label validation) | no |
| — | `report_stats.py` | → `outputs/report_stats.md` (all dataset numbers for the report + integrity checks) | no |

Each script's module docstring documents its usage and outputs in detail — read it before changing a script.

## Key design points (span multiple files)

- **Generator models are deliberately not from the judges' families** (no Qwen/OpenAI). Four models from weak to strong (Llama 3.1 8B, Gemma 3 27B, Mistral Small 3.2, DeepSeek V3.2) so both correct and incorrect solutions exist. DeepSeek ignores "reasoning off" and is ~35× pricier, so it gets 1 sample/task vs 2 for others.
- **Labels are not just "passes the official tests"** because McEval-Hard tests are weak. `build_references.py` has an LLM write extra inputs from the task description only (never a solution), runs all candidates on test + extra inputs, and picks as reference the largest output-agreement group among test-passing candidates that spans ≥2 models (DeepSeek preferred). `correct` = passes tests AND matches reference on all inputs. `label_reason` values like `passes_tests_but_differs` mark the hardest incorrect cases; `UNCLEAR_OUTPUTS` (TIMEOUT, ValueError) don't count as disagreement.
- **Shared helpers are imported across scripts**: `run_tests.py` (`entry_point`, `import_lines`, `run_tests`), `build_references.py` (`run_on_inputs`, `literal_calls`), `select_samples.py` (`strip_comments_and_docstrings`). Changing these affects later steps.
- **Comments and docstrings are stripped** from sample code so the task description only reaches the judge via the prompt; stripped code is re-run to confirm identical behavior.
- **Program assembly**: tests run as `prompt imports + candidate code + test code` in a subprocess in a temp dir with a timeout (LLM-written code — keep it sandboxed this way).
- **Idempotent / resumable**: scripts skip work already present in their output files. Judge calls are cached in `outputs/judge_cache/<sha256(cfg, messages, max_tokens)>.json`, so changing a prompt, model config or `max_tokens` invalidates the cache (and costs money). Don't delete `outputs/` files casually — they represent paid API calls.
- **Judge prompts** (`judge_pilot.py`): `zero_shot`, `cot`, and `reference` (reference-guided); verdicts are parsed from a final `VERDICT: CORRECT|INCORRECT` line. Sampling uses fixed seeds throughout (`SEED` constants) for reproducibility.
- `mceval_hard_w_canonical_.jsonl` (root) is a separate copy of the 227 tasks with a `canonical_solution` field; the current pipeline scripts read the parquet, not this file.
