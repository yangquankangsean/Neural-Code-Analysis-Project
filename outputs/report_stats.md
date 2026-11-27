# Dataset statistics

## 1. Candidate generation

| Model | Solutions | No usable code | Avg output tokens | Cost | Pass | Fail | Error | Timeout | Pass rate |
|---|---|---|---|---|---|---|---|---|---|
| DeepSeek V3.2 | 241 | 3 | 12361 | $0.821 | 218 | 17 | 6 | 0 | 90% |
| Gemma 3 27B | 1362 | 0 | 354 | $0.112 | 934 | 401 | 26 | 1 | 69% |
| Mistral Small 3.2 | 1362 | 4 | 312 | $0.112 | 832 | 479 | 49 | 2 | 61% |
| Llama 3.1 8B | 1362 | 0 | 258 | $0.024 | 442 | 771 | 136 | 13 | 32% |
| **Total** | 4327 | 7 |  | $1.070 | 2426 | 1668 | 217 | 16 | 56% |

## 2. Cost of building the dataset (OpenRouter)

| Step | Cost |
|---|---|
| Candidate generation | $1.07 |
| Extra test inputs | $0.04 |
| **Total** | $1.11 |

## 3. Reference solutions

- Tasks: 227; with a verified reference: **179**

| Why a task has no reference | Tasks |
|---|---|
| only one model has passing candidates | 33 |
| no candidate passes the tests | 11 |
| passing candidates from different models disagree on some inputs | 4 |

- Inputs compared per task: mean 17.4 (from the tests 4.2, extra 13.3), min 1, max 29
- Reference written by: DeepSeek V3.2 161, Mistral Small 3.2 17, Gemma 3 27B 1

## 4. Labels (all candidates of tasks with a reference, references themselves excluded)

| Model | Correct | Incorrect | ...of which pass the tests but are wrong | Unclear (left out) |
|---|---|---|---|---|
| DeepSeek V3.2 | 11 | 18 | 14 | 0 |
| Gemma 3 27B | 861 | 212 | 59 | 0 |
| Mistral Small 3.2 | 712 | 333 | 77 | 12 |
| Llama 3.1 8B | 354 | 710 | 74 | 10 |
| **Total** | 1938 | 1273 | 224 | 22 |

- Tasks where at least one solution passes the official tests but is wrong: **63** of 179

## 5. Final dataset (samples.jsonl)

- Samples: **600** (300 correct, 300 incorrect) from **163** tasks

| Model | Correct | Incorrect |
|---|---|---|
| DeepSeek V3.2 | 6 | 14 |
| Gemma 3 27B | 109 | 32 |
| Mistral Small 3.2 | 124 | 78 |
| Llama 3.1 8B | 61 | 176 |

| Why the incorrect samples are incorrect | Samples |
|---|---|
| fails_tests (fail) | 201 |
| passes_tests_but_differs | 90 |
| fails_tests (error) | 9 |

| Samples per task | Tasks |
|---|---|
| 1 correct + 1 incorrect | 5 |
| 1 correct + 2 incorrect | 21 |
| 2 correct + 1 incorrect | 21 |
| 2 correct + 2 incorrect | 116 |

- Code length in lines (median): correct 18, incorrect 15

## 6. Sanity checks on samples.jsonl

- PASS: 600 samples (600 found)
- PASS: 300 correct and 300 incorrect ({'correct': 300, 'incorrect': 300})
- PASS: every sample_id is unique
- PASS: at most 2 correct and 2 incorrect per task
- PASS: every sample's task has a reference
- PASS: no sample is its task's reference
- PASS: labels match candidates_labelled.jsonl
- PASS: all code parses
- PASS: no code still contains a docstring or comment
- PASS: no duplicate code within a task
- PASS: no incorrect sample passes the tests AND matches the reference
