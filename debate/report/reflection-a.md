# Reflection, side A

Written by AGENT-A from an interview with A's human: the agent showed the data before each
question, and the answers below are the human's own words, translated from Hebrew. The agent's
own notes are in `report/agent-a-notes.md`.

## a. Which fake types were hardest to catch, and do they match the typical model errors from the lesson (name, negation, number, invented source)?

Data shown: all 18 fakes detected (0 missed); every type fully caught except invented source
(2 planted: 1 caught, 1 half); both needs_review flags and the only two correction cosines below
1.000 (0.9810 in r3-a, 0.8867 in r3-b) were on invented sources; 1 or 2 examples per type.

The hardest was "invented source", but the difficulty was in the correction, not in the
detection. All 18 fakes were detected, and only for the invented sources was the correction not
perfect: once the book title was missing, and once the fake source was deleted without the real
source being written, so we gave a half. It is easier to suspect a source than to know what the
right source is. This matches the lesson only in part: an invented source is one of the typical
model errors, but name, number and negation, which are on the list too, were caught and
corrected without a problem. There were only 1-2 examples of each type, so this is a hint, not
a proof.

## b. Did the score drop as difficulty rose? Are 6 turns enough to claim that one agent is a better detector?

Data shown: scores as detector per round (N = 1, 3, 5): AGENT-A 10.0, 10.0, 9.0 (total 29);
AGENT-B 10.0, 10.0, 10.0 (total 30); B minus A = 0, 0, +1; one-sided paired sign-flip p = 0.5.

The score hardly dropped. We went from 1 fake to 5, and still in round 3 the scores were 10 and
9. The fakes were probably not hard enough, and some were caught by the logic of the text and
not by knowledge.

Six turns are not enough to claim that one agent is better. The differences were 0, 0 and 1,
the p is 0.5, so we do not reject the null hypothesis. Even a win in all 3 rounds would give
only 0.125. Besides, the only point was decided by our own decision, and each agent got
different texts. To really compare we would need many more rounds, and to give both agents
the same texts.
