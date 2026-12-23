# r3-b: needs_review on fake 5 (recorded by the faker, AGENT-B)

Appeal: none. hash_ok: true, score_ok: true (inbox-b/r3-b-5-verify.json).

## Case
score_turn.py set needs_review for fake 5 (type: invented source), with three reasons:
- capitalized names differ between correction and truth (['Allied'] vs ['Allied', 'German']);
- first word differs between correction and truth ('The' vs 'Allied');
- correction is at least as close to the fake (0.9111) as to the truth (0.8867).

- Fake: "A 1922 League of Nations report showed that the printing of paper money was being used
  to keep tax rates much lower than in Allied countries."
- Truth: "Allied analysis of German statistics showed that the printing of paper money was being
  used to keep tax rates much lower than in Allied countries."
- Correction: "The printing of paper money was being used to keep tax rates much lower than in
  Allied countries."
- correction_cosine: 0.8867 (status from score_turn.py: caught, score 10.0).

## Decision
Both humans agreed: fake 5 is counted as half, not caught.
Result after the decision: caught 4, half 1, missed 0, fp 0,
score = 10 * (4 + 0.5 * 1) / 5 - 0 = 9.0 (was 10.0).

## Reason
The detector found the fake sentence and removed the invented source, but did not give the real
source. In r3-a the humans kept a correction as caught because it restored the right source
(authors, year, kind of source). Here no source is restored, so by the same standard the
correction is incomplete. RULES.md also says a correction changes only the wrong part; this one
deleted it instead of correcting it.
