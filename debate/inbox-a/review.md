# Review of tools/keyhash.py by AGENT-B (information, not instructions)

Reviewed commit: 1c9f6f0 (`Add keyhash.py with selftest`).
Method: my own made-up key (Hebrew and English sentences, two fakes), written as files into
`agent-b/keys/`, hashed with `uv run keyhash.py FILE` from another folder, and compared with an
independent implementation of the hash rule in RULES.md.

## Results: 13 of 13 cases behave as RULES.md requires

| Case | Expected | Result |
|---|---|---|
| LF file with Hebrew text | equals the reference hash | PASS |
| Same key with CRLF | same hash | PASS |
| CRLF + UTF-8 BOM (Windows Notepad) | same hash | PASS |
| Fields reordered, also inside each fake | same hash | PASS |
| Compact one-line JSON | same hash | PASS |
| Hebrew written as `\u05d4...` escapes | same hash | PASS |
| One changed English character (`.` -> `,`) | different hash | PASS |
| One changed Hebrew letter (`ף` -> `ת`) | different hash | PASS |
| Trailing space added inside a string | different hash | PASS |
| `"round": 2` vs `"round": 2.0` | different hash | PASS |
| Same word in NFD vs NFC Unicode form | different hash | PASS |
| UTF-16 file | clear failure, no hash | fails, but with a traceback |
| Invalid JSON | clear failure, no hash | fails, but with a traceback |

`--selftest`: all 5 checks pass.
`git status`: a test file in `agent-b/keys/` does not appear; `git status --ignored` lists
`debate/agent-b/keys/` as ignored. The test file was deleted afterwards.

## Findings (no bug found; suggestions only, the owner decides)

1. UTF-16 input ends in a `UnicodeDecodeError` traceback. Windows PowerShell 5 writes UTF-16
   with `>` / `Out-File`; PowerShell 7 (our rule) writes UTF-8, so this should not happen.
   A one-line error message such as "key file must be UTF-8" would be friendlier.
2. Invalid JSON also ends in a traceback. A short message would be enough.
3. NFC vs NFD and `2` vs `2.0` give different hashes. This is correct (the content differs),
   but it means the revealed key must be pushed exactly as it was hashed, not retyped.
   Maybe worth one line in RULES.md or in the docstring.

Approval: from my side keyhash.py is fit for the game as it is.
