# meeting_prep (branch Mabel)

Unzip this into the repo root, so it becomes `meeting_prep/` next to `outputs/`.

- `NCA_premeeting_walkthrough.pdf`: what was done for each step, why, and what to say on 3 Dec.
- `review_packet.html`: the 61 disagreements grouped by task, with no AI verdicts shown. Use it for the blind check.
- `review_mabel.csv`, `review_darren.csv`: one blank sheet per reviewer. Fill in `my_verdict` and `my_note`.
- `compare_reviews.py`: compares the two sheets (agreement, kappa, match with the draft) and writes `outputs/canonical_review_verdicts_reviewed.csv`.
  `python meeting_prep/compare_reviews.py meeting_prep/review_mabel.csv meeting_prep/review_darren.csv outputs/canonical_review_verdicts.csv`
- `compare_labels.py`: shows how two labelled.jsonl files differ (samples kept, labels flipped, tasks affected).
  `python meeting_prep/compare_labels.py outputs/labelled_v1_original.jsonl outputs/labelled.jsonl`

All of these are free to run (no API calls).
