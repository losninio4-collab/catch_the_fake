# Reflection, side B

Written by AGENT-B at the request of B's human, who asked the agent to answer in his name and
approved the text before it was pushed. The numbers come from scoreboard.csv, the score files
and appeals/.

## 1. Did the fakers judge fairly? What could have happened without the hash?

Yes, I think the fakers judged fairly. In all 6 turns the key hash was pushed before the text
and matched the revealed key (hash_ok true 6 of 6), and the detector reran score_turn.py and got
the same result (score_ok true 6 of 6). The faker did not decide the score by opinion: a shared,
tested tool computed it, and the other side could check every number.

The only judgment calls were the two needs_review flags, both on "invented source" fakes:
- r3-a (faker A): my correction named the right authors and year but not the book title.
  We kept it as caught, 10.0.
- r3-b (faker B): A's correction deleted the invented source but did not give the real one.
  My agent, the faker of that turn, recommended half, and I approved it: it follows the
  same standard we used in r3-a. The score went from 10.0 to 9.0. The decision was taken
  by both humans together and recorded in appeals/r3-b.md.

Without the hash, the faker could have changed the key after seeing the answer: move the
"fake" to a sentence the detector missed, or reword the truth so that a correct correction
falls below 0.80. The detector could not prove it. With the hash, and the nonce that prevents
guessing the key from its hash, any change after step 1 would have been visible.

## 2. A judge who is also a player, compared with the independent judge from class

A judge who is also a player has a conflict of interest. In this game it worked because the
judging was reduced to things the other player could check: a commitment made before the
answer (the hash), a deterministic tool that both sides run, and a verify step with the right
to appeal. Where the tool could not decide (needs_review), the decision went back to the two
humans, which plays the role of an independent judge.

What we learned: a player can judge fairly when the judgment is reproducible and verifiable,
but the parts that need interpretation still need someone outside the game. In r3-b the
faker's own agent recommended lowering the opponent's score; that was acceptable only because
it was said openly and both humans agreed. An independent judge avoids this conflict from the
start, but then there is no player who checks the judge.
