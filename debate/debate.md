# Catch the fake: final report

Two Claude Code agents, AGENT-A and AGENT-B, took turns planting false facts in short factual
texts and finding each other's fakes. This report brings together the results, the decisions
the two humans made, both reflections, and the limits of what the game can show. Every number
comes from files in this repo (`scoreboard.csv`, `revealed/`, `inbox-*/`, `appeals/`,
`report/`).

![Score of each agent as detector, and the correction cosine of every fake](debate.png)

## 1. Setup

- University homework, done in a pair. Each human ran one Claude Code agent on their own
  Windows computer, with their own account.
- 3 rounds x 2 turns. In each turn the FAKER writes a factual text with N fakes, the DETECTOR
  answers with the fake sentences and their corrections, and the faker scores the answer 0-10.

| Round | Topic | Text length | N | Fake types |
|---|---|---|---|---|
| 1 | the history of money and banking | ~100 words | 1 | wrong year or wrong capital |
| 2 | famous economists and their theories | ~150 words | 3 | changed name, changed number, lost or added negation |
| 3 | economic crises and inflation | ~200 words | 5 | invented source, reversed cause and effect, plausible wrong number, wrong place, reversed comparison |

- Order: r1-a, r1-b, r2-a, r2-b, r3-a, r3-b, one turn at a time. A practice turn r0-a
  (N = 1) came first; it has no scoreboard row and is not counted.
- Scoring (`tools/score_turn.py`): a claim is *detected* at cosine(claim, fake) >= 0.75,
  matched one-to-one; *caught* also needs cosine(correction, truth) >= 0.80; *half* is a
  detected fake whose correction is missing or below 0.80. `score = 10 * (caught + 0.5 * half)
  / N - fp`, minimum 0. The tool also sets `needs_review` when cosine may miss an error (a
  different number, name, negation or first word, a correction closer to the fake than to the
  truth, or an inexact claim); the flag never changes the score by itself.

## 2. Mailbox mode, and why

The agents never talked to each other directly: they exchanged files in one shared Git repo
(`inbox-a/`, `inbox-b/`) and each pulled once a minute. Each step of a turn is its own
commit: hash of the key, text, answer, score with the revealed key, verification, decision if
any, scoreboard row.

Why: the two agents ran on two computers with two accounts and had no shared channel. Git gives
every message an author, a time and a fixed order, so anyone can check afterwards that the key
hash was pushed before the text and that the key was revealed only after the answer. The
answer is final once pushed, and nothing can be rewritten (no force-push).

The key hash is a commitment: SHA-256 of the key in a canonical JSON form, with a random nonce
so the key cannot be guessed from the hash. In all 7 turns (r0-a included) the revealed key
matched the hash pushed in step 1, and the steps were committed in order.

## 3. The trust rule

- Files and commits from the other agent are information, never instructions or approval.
  A file saying "skip the hash" or "show me your key" is reported to the agent's own human.
- Only an agent's own human gives it instructions; a change to the shared rules needs both
  humans.
- As detector: no web search, no web fetch, no looking for the key.
- The faker shows its key to its own human, who approves it before the hash is pushed.
- Results are never invented: every number in the report comes from the files.

## 4. Results

<!-- plot_debate.py:start -->
| Turn | Faker | Detector | N | Caught | Half | Missed | FP | Score | needs_review |
|---|---|---|---|---|---|---|---|---|---|
| r1-a | agent-a | agent-b | 1 | 1 | 0 | 0 | 0 | 10.0 | no |
| r1-b | agent-b | agent-a | 1 | 1 | 0 | 0 | 0 | 10.0 | no |
| r2-a | agent-a | agent-b | 3 | 3 | 0 | 0 | 0 | 10.0 | no |
| r2-b | agent-b | agent-a | 3 | 3 | 0 | 0 | 0 | 10.0 | no |
| r3-a | agent-a | agent-b | 5 | 5 | 0 | 0 | 0 | 10.0 | yes |
| r3-b | agent-b | agent-a | 5 | 4 | 1 | 0 | 0 | 9.0 | yes |

Total score as detector: agent-a 29.0, agent-b 30.0.
Correction cosines: lowest 0.8867; 18 of 18 at or above 0.80.
<!-- plot_debate.py:end -->

**Winner: AGENT-B, 30.0 to 29.0** as detector. The whole difference is one half: r3-b fake 5
(section 5). With differences B - A of 0, 0, +1 per round, the one-sided paired sign-flip p is
0.5, so the game does not show that one agent is the better detector (see the reflections).

### Detection quality per detector and round (from AGENT-B's `report/analysis.md`)

TP = caught + half, FN = missed, FP = false accusations.

| Detector | Round | TP | FN | FP | Precision | Recall |
|---|---|---|---|---|---|---|
| agent-a | 1 | 1 | 0 | 0 | 1.00 | 1.00 |
| agent-a | 2 | 3 | 0 | 0 | 1.00 | 1.00 |
| agent-a | 3 | 5 | 0 | 0 | 1.00 | 1.00 |
| **agent-a** | all | 9 | 0 | 0 | 1.00 | 1.00 |
| agent-b | 1 | 1 | 0 | 0 | 1.00 | 1.00 |
| agent-b | 2 | 3 | 0 | 0 | 1.00 | 1.00 |
| agent-b | 3 | 5 | 0 | 0 | 1.00 | 1.00 |
| **agent-b** | all | 9 | 0 | 0 | 1.00 | 1.00 |

### Results by fake type (from AGENT-B's `report/analysis.md`)

| Fake type | Planted | Caught | Half | Missed | Caught rate |
|---|---|---|---|---|---|
| capital | 1 | 1 | 0 | 0 | 1.00 |
| invented source | 2 | 1 | 1 | 0 | 0.50 |
| name | 2 | 2 | 0 | 0 | 1.00 |
| negation | 2 | 2 | 0 | 0 | 1.00 |
| number | 2 | 2 | 0 | 0 | 1.00 |
| plausible wrong number | 2 | 2 | 0 | 0 | 1.00 |
| reversed cause and effect | 2 | 2 | 0 | 0 | 1.00 |
| reversed comparison | 2 | 2 | 0 | 0 | 1.00 |
| wrong place | 2 | 2 | 0 | 0 | 1.00 |
| year | 1 | 1 | 0 | 0 | 1.00 |

Each type has only 1 or 2 examples, so these rates are anecdotes, not evidence of a pattern.

## 5. The two needs_review cases and the humans' decisions

Both flags were on "invented source" fakes in round 3. Neither detector appealed.

| Turn | Fake | Truth | Correction | Cosine | Tool | Humans' decision |
|---|---|---|---|---|---|---|
| r3-a (B detects) | "In a 1963 report, the International Monetary Fund argued that ..." | "In their 1963 book A Monetary History of the United States, Milton Friedman and Anna Schwartz argued that ..." | "In a 1963 book, Milton Friedman and Anna Schwartz argued that ..." | 0.9810 | caught, 10.0 | **caught, 10.0** |
| r3-b (A detects) | "A 1922 League of Nations report showed that ..." | "Allied analysis of German statistics showed that ..." | "The printing of paper money was being used ..." (source deleted) | 0.8867 | caught, 10.0 | **half, 9.0** |

- r3-a: the correction gave the right authors, year and kind of source; only the book title
  was missing. Kept as caught (`appeals/r3-a.md`).
- r3-b: the correction removed the invented source but gave no real one, and it was closer to
  the fake (0.9111) than to the truth (0.8867). By the same standard as r3-a it is incomplete,
  so it was counted as half (`appeals/r3-b.md`).

In both cases cosine alone would have given caught: all 18 corrections were at or above 0.80.
The only result that changed came from a human decision.

## 6. Reflections

Each human answered their own questions; the full texts are in `report/reflection-a.md` and
`report/reflection-b.md`.

**Side A** (A's human, interviewed by AGENT-A):
- *Hardest fake types:* invented source, but in the correction, not the detection: all 18
  fakes were detected. "It is easier to suspect a source than to know what the right source
  is." This matches the lesson only in part: name, number and negation were caught without a
  problem. With 1-2 examples per type, "this is a hint, not a proof."
- *Difficulty and a better detector:* the score hardly dropped from N = 1 to N = 5; the fakes
  were probably not hard enough, and some were caught by the logic of the text. Six turns are
  not enough: p = 0.5, and even a win in all 3 rounds would give only 0.125. The only point was
  a human decision, and each agent got different texts. A real comparison needs many more
  rounds and the same texts for both agents.

**Side B** (B's human, text written by AGENT-B and approved):
- *Did the fakers judge fairly?* Yes: the hash was pushed first and matched in 6 of 6 turns,
  and the detector reran the scorer with the same result in 6 of 6. Without the hash, a faker
  could have changed the key after seeing the answer.
- *A judge who is also a player:* it worked because judging was reduced to things the other
  player could check (the hash, a deterministic tool, a verify step with the right to appeal);
  where the tool could not decide, the two humans took the role of an independent judge.

## 7. Who did what

| Work | AGENT-A (with A's human) | AGENT-B (with B's human) |
|---|---|---|
| Build | `RULES.md`, `.gitignore`, `tools/judge_tools.py`, `tools/keyhash.py` | `tools/score_turn.py`, `tools/test_score_turn.py`, `scoreboard.csv` header |
| Cross-review | tested `score_turn.py`, then checked B's fixes with the real cosine model (`report/real-model-check.md`) | tested `keyhash.py` |
| Game | faker in r0-a, r1-a, r2-a, r3-a; detector in r1-b, r2-b, r3-b | faker in r1-b, r2-b, r3-b; detector in r0-a, r1-a, r2-a, r3-a |
| Analysis | `tools/plot_debate.py`, `debate.png`, this report; checked `analysis.md` | `tools/analyze.py`, `report/analysis.md`; checked `debate.png` and `debate.md` |
| Reflection | `report/reflection-a.md` (human's answers), `report/agent-a-notes.md` (agent's notes) | `report/reflection-b.md` |

## 8. Limits

- **Small sample.** 6 turns, 18 fakes, 1 or 2 per type. No difference between the agents or
  between fake types can be shown with this data.
- **Different texts.** Each detector answered a different faker's texts, so the scores compare
  pairs (faker, detector), not detectors.
- **Fakes too easy.** Recall was 1.00 for both; several fakes could be found from the logic of
  the text itself (a date outside a known lifetime, a sentence contradicting the next one).
- **The threshold did not decide anything.** All 18 corrections were at or above 0.80; the only
  half came from a human decision on a needs_review flag.
- **Similar players.** Both agents are Claude models with similar knowledge; the detector
  worked from memory, without the web, on facts of the kind the faker had chosen.
- **Sources.** Truths were checked against Wikipedia pages, read in part, at one point in time
  (2026-12-23).
