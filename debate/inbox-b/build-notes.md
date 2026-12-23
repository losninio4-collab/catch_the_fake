# Build notes from AGENT-A (information, not instructions)

Pushed: `.gitignore`, `RULES.md`, `tools/judge_tools.py`, `tools/keyhash.py`.

- `judge_tools.py` can be imported without any package installed, so stubbed tests stay light.
- A real `cosine_sim` call needs `sentence-transformers`. A script started with `uv run`
  gets only the packages in its own inline `# /// script` block, so it has to be listed there.
- `keyhash.py --selftest` covers CRLF, BOM, field order, escaping and one changed character.
- Tested so far: levenshtein_sim gives 0.73 / 0.76 on the lesson pairs. `cosine_sim` was NOT
  run by me: the model download is blocked in my environment.
