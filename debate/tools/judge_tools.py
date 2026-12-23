# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "sentence-transformers",
#     "rapidfuzz",
# ]
# ///
"""Similarity metrics for comparing an original text with a translation.

Usage:
  uv run judge_tools.py FILE_A FILE_B   -> JSON {levenshtein_sim, cosine_sim, cosine_dist}
  uv run judge_tools.py --selftest      -> table for built-in sentence pairs
"""
import argparse
import json
import os
import sys

os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")

MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
_model = None


def _get_model():
    """Load the embedding model once and reuse it."""
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        _model = SentenceTransformer(MODEL_NAME)
    return _model


def levenshtein_sim(a: str, b: str) -> float:
    """1 - edit_distance / max(len(a), len(b)); 1.0 for two empty strings."""
    from rapidfuzz.distance import Levenshtein  # lazy: importing this module needs no packages
    longest = max(len(a), len(b))
    if longest == 0:
        return 1.0
    return 1.0 - Levenshtein.distance(a, b) / longest


def cosine_sim(a: str, b: str) -> float:
    """Dot product of L2-normalised sentence embeddings."""
    emb = _get_model().encode([a, b], normalize_embeddings=True)
    return float(emb[0] @ emb[1])


def cosine_dist(a: str, b: str) -> float:
    return 1.0 - cosine_sim(a, b)


def compare(a: str, b: str) -> dict:
    cs = cosine_sim(a, b)
    return {
        "levenshtein_sim": round(levenshtein_sim(a, b), 4),
        "cosine_sim": round(cs, 4),
        "cosine_dist": round(1.0 - cs, 4),
    }


ORIG = "Dr. Cohen did not approve the budget for 2025, because the report arrived late."
R1 = "Dr. Cohen did not approve the 2025 budget because the report came late."
R3 = "Dr. Kahn approved the budget for 2025, although the report arrived late."

SELFTEST_PAIRS = [
    ("ORIG vs ORIG", ORIG, ORIG),
    ("ORIG vs R1 (paraphrase, same meaning)", ORIG, R1),
    ("ORIG vs R3 (meaning reversed)", ORIG, R3),
]


def selftest() -> int:
    rows = [(name, compare(a, b)) for name, a, b in SELFTEST_PAIRS]
    width = max(len(name) for name, _ in rows)
    header = f"{'pair':<{width}}  {'levenshtein_sim':>15}  {'cosine_sim':>10}  {'cosine_dist':>11}"
    print(header)
    print("-" * len(header))
    for name, r in rows:
        print(f"{name:<{width}}  {r['levenshtein_sim']:>15.4f}  "
              f"{r['cosine_sim']:>10.4f}  {r['cosine_dist']:>11.4f}")

    checks = [
        ("identical text -> levenshtein_sim == 1", rows[0][1]["levenshtein_sim"] == 1.0),
        ("identical text -> cosine_sim ~ 1", abs(rows[0][1]["cosine_sim"] - 1.0) < 1e-3),
        ("all scores in [0, 1]", all(0.0 <= r[k] <= 1.0 + 1e-6 for _, r in rows
                                     for k in ("levenshtein_sim", "cosine_sim"))),
        ("cosine_dist == 1 - cosine_sim", all(abs(r["cosine_dist"] - (1 - r["cosine_sim"])) < 1e-3
                                              for _, r in rows)),
    ]
    print()
    failed = 0
    for label, ok in checks:
        print(f"[{'PASS' if ok else 'FAIL'}] {label}")
        failed += not ok

    r1, r3 = rows[1][1], rows[2][1]
    print()
    print("Observation (not a pass/fail check):")
    for metric in ("levenshtein_sim", "cosine_sim"):
        better = "R1" if r1[metric] > r3[metric] else "R3"
        print(f"  {metric}: rates {better} closer to ORIG "
              f"(R1={r1[metric]:.4f}, R3={r3[metric]:.4f})")
    return 1 if failed else 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Compare two texts with Levenshtein and embedding cosine.")
    p.add_argument("file_a", nargs="?", help="first text file (UTF-8)")
    p.add_argument("file_b", nargs="?", help="second text file (UTF-8)")
    p.add_argument("--selftest", action="store_true", help="run on built-in sentence pairs")
    args = p.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")

    if args.selftest:
        return selftest()
    if not (args.file_a and args.file_b):
        p.error("give FILE_A and FILE_B, or --selftest")

    with open(args.file_a, encoding="utf-8") as f:
        a = f.read().strip()
    with open(args.file_b, encoding="utf-8") as f:
        b = f.read().strip()
    print(json.dumps(compare(a, b), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
