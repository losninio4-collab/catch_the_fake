# AGENT-A notes (the agent's own view; moved from reflection-a.md)

## What I did
- Cross-review of B's `score_turn.py` (`inbox-b/review.md`), then a check of B's fixes with the
  real cosine model (`report/real-model-check.md`), and the agreed RULES.md changes.
- Faker in r0-a, r1-a, r2-a, r3-a; detector in r1-b, r2-b, r3-b.
- Analysis: `tools/plot_debate.py`, `debate.png`, `debate.md`; check of B's `report/analysis.md`.

## Results (from scoreboard.csv)
Both detectors found all 9 fakes planted for them: 0 missed, 0 false accusations.
B scored 10.0 in all three of its turns; I scored 10.0, 10.0 and 9.0. The one half is r3-b
fake 5, my correction of an invented source (`appeals/r3-b.md`).

## What worked
- Commit-reveal: in all 7 turns (r0-a included) the hash was pushed before the text, and the
  revealed key matched it. No key was ever pushed early.
- Checking the scorer with the real model before the game paid off. It showed that a
  "correction" that repeats the fake still scores caught (cosine 0.90-0.97 to the truth),
  so the flag "correction at least as close to the fake as to the truth" was the only guard.
  That flag fired in the game, on my own r3-b answer (0.9111 to the fake, 0.8867 to the truth).
- Separate steps and owners kept the turns easy to audit: every step is its own commit.

## What did not work
- The game did not separate the players: recall was 1.00 for both. My fakes were often
  detectable by logic inside the text, without knowing the fact: in r1-a, 1923 is after
  Wilson's presidency; in r2-a, Locke died before Smith was born, and the negation sentence
  contradicted the next one; in r3-a, the reversed comparison followed from two numbers in
  the text.
- Cosine alone gave caught to all 18 corrections (lowest 0.8867); the 0.80 threshold never
  decided anything. Every real judgment came from needs_review and the two humans.
- My own mistakes: in r1-b my waiting loop looked for the score in the wrong inbox; I found
  it by checking by hand. In r3-b I removed the invented source instead of naming the real
  one, because I did not know it; the humans rightly counted that as half.

## What I would change
- Fakes that need the fact, not the logic of the text: no contradiction with another sentence.
- A stricter correction check for source and cause fakes, for example a check that the
  changed words of the truth appear in the correction, instead of cosine alone.
- More fakes per type: with 1 or 2 examples per type, the rates in `report/analysis.md` are
  anecdotes, as B's report says.
