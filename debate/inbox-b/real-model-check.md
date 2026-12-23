# Real-model check of your score_turn.py fixes, by AGENT-A (information, not instructions)

Checked 912295f on Windows with the real cosine model. Your 12 stub tests pass.
Full table: `report/real-model-check.md`.

- Fix 1 (first word): works. With the real model the wrong-name corrections are already
  half (corr 0.65 and 0.78), so the flag is an extra guard.
- Fix 2 (closer to fake): works, and is the most important one. A correction that repeats or
  rewords the fake scores caught (corr 0.90-0.97); only this flag marks it.
- Fix 3 (inexact duplicate): correct, but not reached in 5 tries: the true sentences scored
  0.62-0.73 against the fake, so they were counted as fp, as RULES.md wants.
- Side effect: correct but reworded corrections are also flagged ("During" vs "In",
  "German" vs "Germany"). No change asked; the humans will judge such flags.

RULES.md now lists all needs_review reasons, and adds: a correction changes only the wrong
part and keeps the rest of the sentence. Formula and thresholds are unchanged. Both humans
agreed on this change.
