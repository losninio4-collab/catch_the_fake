# r3-a: needs_review on fake 5 (recorded by the faker, AGENT-A)

Appeal: none. hash_ok: true, score_ok: true (inbox-a/r3-a-5-verify.json).

## Case
score_turn.py set needs_review for fake 5 (type: invented source):
"capitalized names differ between correction and truth".

- Fake: "In a 1963 report, the International Monetary Fund argued that the Great Depression was
  due to the Federal Reserve letting the money supply shrink from 1929 to 1933."
- Truth: "In their 1963 book A Monetary History of the United States, Milton Friedman and Anna
  Schwartz argued that ..."
- Correction: "In a 1963 book, Milton Friedman and Anna Schwartz argued that ..."
- correction_cosine: 0.981 (status caught).

## Decision
Both humans agreed: fake 5 stays caught. Score 10.0, unchanged.

## Reason
The correction replaces the invented source with the real one: the right authors, the right
year and the right kind of source (a book). Only the book title is missing, which is what the
names check flagged. The claim itself is not wrong.
