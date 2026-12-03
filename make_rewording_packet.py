"""
Rewording review packet for an LLM reviewer (e.g. Gemini): one Markdown file with instructions
and every task's original and reworded prompt.

The reviewer works blind: the packet has no automatic-check status (ok / failed_checks) and no
earlier verdicts, so it judges meaning only. It answers with a CSV block in the same columns as
the human sheet, so its verdicts can be compared with reviewer_1 / reviewer_2.

Input:  outputs/rewordings.jsonl (from make_rewordings.py)
Output: outputs/rewording_review_gemini.md

Usage:  python make_rewording_packet.py      (no API calls, costs nothing)
"""
import json

OUT = "outputs/rewording_review_gemini.md"

INSTRUCTIONS = """# Rewording review: same meaning or changed meaning?

You are reviewing rewritten task descriptions for a research dataset on code-correctness judging.
Each task below is a Python function signature with a docstring that describes a programming task.
An LLM was asked to rewrite the docstring in different words and with different sentence structure
while keeping **exactly the same meaning**. Your job is to decide, for every task, whether it did.

## What counts as changed meaning

Mark **changed_meaning** if the reworded docstring, compared with the original:

- adds a requirement, rule, constraint, edge case or detail that the original does not state
  (even a reasonable-sounding clarification counts as added information);
- drops or weakens one (e.g. a condition, a range, who/what the output refers to, a special case);
- makes something more specific or more general (e.g. "below n" -> "up to and including n",
  "some items" -> "at least two items");
- changes the meaning of a symbol, value or term (e.g. which character or number stands for what,
  the words used for a value the function returns);
- changes any example (the `>>>` lines and the expected output under them must be identical);
- changes the function signature or imports.

Mark **same_meaning** if a programmer reading only the reworded docstring would have to implement
exactly the same function as one reading the original. Differences that do NOT change meaning:

- synonyms and different sentence structure;
- numbers written as words or vice versa ("3" vs "three"), unless the value changes;
- dropping a parameter's name while still clearly describing that parameter;
- shortening a story or flavour text, as long as every rule and number in it is kept;
- whitespace and layout differences.

Do not judge whether the original is clear or correct: some originals are vague or contain mistakes,
and the rewrite must keep them as they are. Only compare the two versions with each other.
When unsure, say so in the notes and pick the verdict you think is more likely.

## How to answer

Review **every** task (there are {n}). Reply with a single CSV code block and nothing else, one row per
task, in the order given, with exactly this header:

```csv
task_id,verdict,notes
```

- `verdict` is exactly `same_meaning` or `changed_meaning`.
- `notes`: for changed_meaning, say briefly what changed (quote the words). For same_meaning, leave it
  empty or add a short remark if something was borderline. Wrap notes in double quotes if they contain commas.

If your reply would be too long, stop after a complete row and say "CONTINUE FROM TASK <id>";
I will ask you to continue.

---
"""


def main():
    rows = [json.loads(l) for l in open("outputs/rewordings.jsonl", encoding="utf-8")]
    rows = [r for r in rows if r["reworded_prompt"]]
    parts = [INSTRUCTIONS.format(n=len(rows))]
    for r in rows:
        parts.append(f"""
## Task {r['task_id']}

### Original

```python
{r['original_prompt'].strip()}
```

### Reworded

```python
{r['reworded_prompt'].strip()}
```

---
""")
    parts.append(f"\nEnd of tasks ({len(rows)} in total). Now reply with the CSV block as described at the top.\n")
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("".join(parts))
    print(f"wrote {OUT} ({len(rows)} tasks)")


if __name__ == "__main__":
    main()
