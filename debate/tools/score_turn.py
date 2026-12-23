# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "sentence-transformers",
# ]
# ///
"""Score one "Catch the fake" turn: compare the detector's answer with the faker's key.

Usage: uv run score_turn.py KEY.json ANSWER.json   -> JSON with the full scoring
Rules: RULES.md, Scoring. detected: cosine(claim, fake) >= 0.75, one-to-one, highest first;
caught: also cosine(correction, truth) >= 0.80; half: detected, correction missing or lower.
score = 10 * (caught + 0.5 * half) / N - fp, minimum 0, 1 decimal.
needs_review never changes the score; it only asks the two humans to look.
"""
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from judge_tools import cosine_sim  # noqa: E402  (path set from this file's location)

DETECT = 0.75
CORRECT = 0.80
NEGATIONS = {"not", "no", "never", "none", "nor", "neither", "nobody", "nothing", "without"}


def load_json(path: str):
    with open(path, encoding="utf-8-sig") as f:
        return json.load(f)


def _numbers(s: str) -> list:
    return sorted(re.findall(r"\d+(?:[.,]\d+)*", s))


def _names(s: str) -> list:
    """Capitalized words, except the first word of each sentence."""
    out = []
    for sentence in re.split(r"(?<=[.!?])\s+", s.strip()):
        words = re.findall(r"[A-Za-z][\w'-]*", sentence)
        out += [w for w in words[1:] if w[0].isupper()]
    return sorted(out)


def _negations(s: str) -> list:
    words = re.findall(r"[a-z']+", s.lower())
    return sorted(w for w in words if w in NEGATIONS or w.endswith("n't"))


def _first(s: str) -> str:
    m = re.match(r"\W*([A-Za-z][\w'-]*)", s)
    return m.group(1) if m else ""


def review_reasons(fake_id, claim, fake, correction, truth, to_truth=None, to_fake=None) -> list:
    """Reasons for the humans to look; to_truth / to_fake = cosine of the correction."""
    reasons = []
    if claim.strip() != fake.strip():
        reasons.append(f"fake {fake_id}: matched claim is not the exact fake sentence")
    if correction.strip():
        for label, fn in (("numbers", _numbers), ("capitalized names", _names),
                          ("negations", _negations)):
            if fn(correction) != fn(truth):
                reasons.append(f"fake {fake_id}: {label} differ between correction and truth "
                               f"({fn(correction)} vs {fn(truth)})")
        if _first(correction) != _first(truth):
            reasons.append(f"fake {fake_id}: first word differs between correction and truth "
                           f"({_first(correction)!r} vs {_first(truth)!r}), maybe a name")
        if to_truth is not None and to_fake is not None and to_fake >= to_truth:
            reasons.append(f"fake {fake_id}: correction is at least as close to the fake "
                           f"({to_fake:.4f}) as to the truth ({to_truth:.4f})")
    return reasons


def score_turn(key: dict, answer: list, sim=None) -> dict:
    sim = sim or cosine_sim
    fakes = key["fakes"]
    claims = [(a.get("claim") or "", a.get("correction") or "") for a in answer]
    pairs = sorted(((sim(c, f["fake"]), i, j) for i, (c, _) in enumerate(claims)
                    for j, f in enumerate(fakes)), key=lambda p: (-p[0], p[1], p[2]))
    claim_of, used = {}, set()
    for cos, i, j in pairs:
        if cos >= DETECT and j not in claim_of and i not in used:
            claim_of[j] = (i, cos)
            used.add(i)

    result_fakes, reasons = [], []
    counts = {"caught": 0, "half": 0, "missed": 0}
    for j, f in enumerate(fakes):
        row = {"id": f.get("id", j + 1), "type": f.get("type", ""), "fake": f["fake"]}
        if j not in claim_of:
            row.update(status="missed", claim=None, claim_cosine=None, correction_cosine=None)
        else:
            i, cos = claim_of[j]
            claim, correction = claims[i]
            corr_cos = sim(correction, f["truth"]) if correction.strip() else None
            ok = corr_cos is not None and corr_cos >= CORRECT
            row.update(status="caught" if ok else "half", claim=claim,
                       claim_cosine=round(cos, 4),
                       correction=correction or None,
                       correction_cosine=None if corr_cos is None else round(corr_cos, 4))
            to_fake = sim(correction, f["fake"]) if correction.strip() else None
            reasons += review_reasons(row["id"], claim, f["fake"], correction, f["truth"],
                                      corr_cos, to_fake)
        counts[row["status"]] += 1
        result_fakes.append(row)

    false_acc, duplicates = [], []
    for i, (claim, correction) in enumerate(claims):
        if i in used:
            continue
        best = max(((sim(claim, f["fake"]), j) for j, f in enumerate(fakes)),
                   default=(0.0, None))
        if best[0] >= DETECT:  # about a fake that another claim already matched
            fid = result_fakes[best[1]]["id"]
            duplicates.append({"claim": claim, "fake_id": fid, "claim_cosine": round(best[0], 4)})
            if claim.strip() != fakes[best[1]]["fake"].strip():
                reasons.append(f"fake {fid}: duplicate claim is not the exact fake sentence, "
                               "maybe a true sentence was accused")
        else:
            false_acc.append({"claim": claim, "correction": correction,
                              "best_cosine": round(best[0], 4)})

    n = len(fakes)
    fp = len(false_acc)
    raw = 10 * (counts["caught"] + 0.5 * counts["half"]) / n - fp if n else 0.0
    return {
        "round": key.get("round"), "faker": key.get("faker"),
        "fakes": result_fakes, "false_accusations": false_acc, "duplicates": duplicates,
        "N": n, **counts, "fp": fp, "score": round(max(0.0, raw), 1),
        "needs_review": bool(reasons), "reasons": reasons,
    }


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Score one turn of Catch the fake.")
    p.add_argument("key", help="key JSON file (UTF-8)")
    p.add_argument("answer", help="answer JSON file (UTF-8)")
    args = p.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    result = score_turn(load_json(args.key), load_json(args.answer))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
