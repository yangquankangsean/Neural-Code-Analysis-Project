# Dataset statistics

## 1. Candidate generation

| Model | Solutions | No usable code | Avg output tokens | Cost | Pass | Fail | Error | Timeout | Pass rate |
|---|---|---|---|---|---|---|---|---|---|
| DeepSeek V3.2 | 241 | 3 | 12361 | $0.821 | 219 | 16 | 6 | 0 | 91% |
| Gemma 3 27B | 1362 | 0 | 354 | $0.112 | 934 | 401 | 26 | 1 | 69% |
| Mistral Small 3.2 | 1362 | 4 | 312 | $0.112 | 831 | 480 | 49 | 2 | 61% |
| Llama 3.1 8B | 1362 | 0 | 258 | $0.024 | 442 | 771 | 136 | 13 | 32% |
| **Total** | 4327 | 7 |  | $1.070 | 2426 | 1668 | 217 | 16 | 56% |

## 2. Cost of building the dataset (OpenRouter)

| Step | Cost |
|---|---|
| Candidate generation | $1.07 |
| Extra test inputs | $0.04 |
| **Total** | $1.11 |

## 3. Reference solutions

- Tasks: 227; with a verified reference: **178**

| Why a task has no reference | Tasks |
|---|---|
| only one model has passing candidates | 34 |
| no candidate passes the tests | 11 |
| passing candidates from different models disagree on some inputs | 4 |

- Inputs compared per task: mean 17.2 (from the tests 4.2, extra 13.0), min 1, max 29
- Reference written by: DeepSeek V3.2 166, Mistral Small 3.2 12

## 4. Labels (all candidates of tasks with a reference, references themselves excluded)

| Model | Correct | Incorrect | ...of which pass the tests but are wrong | Unclear (left out) |
|---|---|---|---|---|
| DeepSeek V3.2 | 11 | 12 | 8 | 0 |
| Gemma 3 27B | 877 | 191 | 39 | 0 |
| Mistral Small 3.2 | 747 | 306 | 53 | 3 |
| Llama 3.1 8B | 377 | 685 | 50 | 6 |
| **Total** | 2012 | 1194 | 150 | 9 |

- Tasks where at least one solution passes the official tests but is wrong: **49** of 178

## 5. Final dataset (samples.jsonl)

- Samples: **600** (300 correct, 300 incorrect) from **159** tasks

| Model | Correct | Incorrect |
|---|---|---|
| DeepSeek V3.2 | 6 | 7 |
| Gemma 3 27B | 111 | 34 |
| Mistral Small 3.2 | 123 | 78 |
| Llama 3.1 8B | 60 | 181 |

| Why the incorrect samples are incorrect | Samples |
|---|---|
| fails_tests (fail) | 220 |
| passes_tests_but_differs | 69 |
| fails_tests (error) | 10 |
| crashes_on_extra_inputs | 1 |

| Samples per task | Tasks |
|---|---|
| 1 correct + 1 incorrect | 2 |
| 1 correct + 2 incorrect | 16 |
| 2 correct + 1 incorrect | 16 |
| 2 correct + 2 incorrect | 125 |

- Code length in lines (median): correct 18, incorrect 16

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
