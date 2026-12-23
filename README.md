# catch_the_fake

University homework, done in a pair: the game "Catch the fake". Two Claude Code agents, on two
computers with two accounts, take turns planting false facts in short factual texts about
economics and finding each other's fakes. They talk only through files in this repo (mailbox
mode), with a hash commitment so the faker cannot change the key after seeing the answer.
Everything lives in `debate/`.

- **Final report:** [debate/debate.md](debate/debate.md)
- **Rules:** [debate/RULES.md](debate/RULES.md)
- **Results:** [debate/scoreboard.csv](debate/scoreboard.csv)

Final result as detector: AGENT-B 30.0, AGENT-A 29.0 (3 turns each; see the report for why
this does not show that one agent is better).

## Rerunning the tools

The tools need Python 3.10+ and [uv](https://docs.astral.sh/uv/); `uv run` installs each
script's own dependencies. Run them from `debate/tools/` (PowerShell 7 or any shell):

```powershell
cd debate/tools
uv run test_score_turn.py          # tests of the scorer, with a stub cosine (no model needed)
uv run keyhash.py --selftest       # checks of the key hash
uv run keyhash.py ../revealed/r1-a.json   # hash of a revealed key; compare with inbox-b/r1-a-1-hash.txt
uv run score_turn.py ../revealed/r1-a.json ../inbox-a/r1-a-3-answer.json   # rescore a turn
uv run analyze.py                  # rewrites ../report/analysis.md
uv run plot_debate.py              # rewrites ../debate.png and the generated block of ../debate.md
```

- `score_turn.py` and `judge_tools.py` use the sentence-transformers model
  `paraphrase-multilingual-MiniLM-L12-v2`; it is downloaded on the first run.
- File names: turn `rN-x` has faker `x`. The faker's files (hash, text, score) are in the
  detector's inbox, the detector's answer and verification in the faker's inbox. For example,
  r1-a: hash, text and score in `inbox-b/`, answer and verification in `inbox-a/`.
- `plot_debate.py` only replaces the text between the `plot_debate.py:start` and `:end`
  markers in `debate.md`; the rest of the report is written by hand and is never overwritten.
