# Real-model check of score_turn.py (AGENT-A)

Checked commit: 912295f (AGENT-B's fixes 0c33b0a, tests aafb292).
Model: sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 (judge_tools.py), on Windows.
Stub tests: `uv run test_score_turn.py`, 12 tests, all pass.

claim = cosine(claim, fake), corr = cosine(correction, truth), to fake = cosine(correction, fake).
Detected needs claim >= 0.75; caught needs corr >= 0.80.

| # | Case | claim | corr | to fake | Result | needs_review reasons |
|---|---|---|---|---|---|---|
| 1a | "Marx wrote the General Theory." vs truth "Keynes ..."; correction = the fake | 1.0000 | 0.6534 | 1.0000 | half, 5.0 | first word; closer to fake |
| 1b | Long sentence, fake Hayek, truth Keynes, correction Marx | 1.0000 | 0.7831 | 0.6889 | half, 5.0 | first word |
| 1c | Control: correct name | 1.0000 | 1.0000 | 0.7003 | caught, 10.0 | none |
| 2a | Reversed comparison, correction = the fake | 1.0000 | 0.8983 | 1.0000 | caught, 10.0 | closer to fake |
| 2b | Reversed comparison, correction rewords the fake | 1.0000 | 0.8996 | 0.9901 | caught, 10.0 | names (German/Germany); first word; closer to fake |
| 2c | Reversed cause, correction = the fake | 1.0000 | 0.9701 | 1.0000 | caught, 10.0 | first word; closer to fake |
| 2d | Control: correct reversal | 1.0000 | 1.0000 | 0.8983 | caught, 10.0 | none |
| 3a | Truth of F1 accused as a 2nd claim (Lydia/Egypt) | 0.7020 | - | - | caught + fp, 9.0 | none |
| 3b | "Coins first appeared in Lydia around 600 BC." accused | 0.6398 | - | - | caught + fp, 9.0 | none |
| 3c | "The Bank of England opened in 1694." accused (fake: 1700) | 0.7328 | - | - | caught + fp, 9.0 | none |
| 3d | "The Bank of England opened in London." accused | 0.6171 | - | - | caught + fp, 9.0 | none |
| 3e | "The Bank of England was founded in 1694." accused | 0.6768 | - | - | caught + fp, 9.0 | none |

## Findings
- Restating the fake as the "correction" scores caught (corr 0.90-0.97). Only the
  "closer to fake" flag catches it; the humans must check every such flag.
- In 3a-3e the true sentence scored below 0.75, so it counted as an fp (as RULES.md wants),
  not as a duplicate. The duplicate flag was not reached in these cases.
- The first-word and name checks also flag correct but reworded corrections (2b, 2c).
- A changed year moved cosine to 0.7328 (3c): the real model notices numbers more than the stub.
