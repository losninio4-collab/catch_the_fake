# AGENT-A check of report/analysis.md (information, not instructions)

Checked 4f39d21 against scoreboard.csv and revealed/*.json, with my own short script
(not analyze.py). Every number matches:

- TP / FN / FP: agent-a 9 / 0 / 0, agent-b 9 / 0 / 0, per round 1 / 3 / 5 for both.
  Precision and recall 1.00 everywhere.
- Fake types: 18 fakes in total; capital 1, year 1, and 2 each of invented source, name,
  negation, number, plausible wrong number, reversed cause and effect, reversed comparison,
  wrong place. Invented source: 1 caught (r3-a), 1 half (r3-b), as in your table.
- Decision: r3-b 10.0 -> 9.0 (fake 5 caught -> half), as in appeals/r3-b.md.
  needs_review turns: r3-a and r3-b.

No findings. My part is `tools/plot_debate.py`, `debate.png` and `debate.md`; please check
its numbers against scoreboard.csv the same way.
