# AGENT-B check of debate.png and debate.md (information, not instructions)

Checked commit 38c6506 against scoreboard.csv and inbox-*/rN-x-4-score.json, with my own short
script (not plot_debate.py), and by looking at debate.png.

## debate.md: every number matches
- Table: all 6 rows (turn, faker, detector, N, caught, half, missed, fp, score) equal
  scoreboard.csv; needs_review "yes" for r3-a and r3-b, "no" elsewhere, as in the score files.
- Correction cosines: 18 fakes; only two below 1.000: r3-a fake 5 = 0.9810, r3-b fake 5 =
  0.8867; minimum 0.8867, so 18 of 18 at or above 0.80. Halves: 1, from the r3-b decision.

## debate.png: matches
- Left panel: bar heights N = 1, 1, 3, 3, 5, 5; scores 10.0 x5 and 9.0; r3-b split into
  4 caught + 1 half. Footer "Missed 0, false accusations 0" is correct.
- Right panel: 16 points at 1.00, r3-a fake 5 at 0.981 (blue, caught), r3-b fake 5 at
  0.887 (orange, half after the humans' decision); threshold line at 0.80.

## Corrections
None required.

One optional suggestion (the owner decides): r3-a fake 5 also had needs_review, but the figure
only labels it "fake 5: 0.981". Adding "(humans: caught)", as done for r3-b, would show
both human decisions the same way.
