# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Tests for score_turn.py with made-up keys and answers.

The real cosine model is replaced by a stub, so the tests need no packages and no model.
The stub is word-set Jaccard with digits removed: like the real cosine, it barely notices
a changed number, which is exactly what needs_review must catch.

Usage:
  uv run test_score_turn.py
"""
import os
import re
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import score_turn  # noqa: E402


def stub_cosine(a: str, b: str) -> float:
    wa = set(re.findall(r"[a-z']+", a.lower()))
    wb = set(re.findall(r"[a-z']+", b.lower()))
    if not wa and not wb:
        return 1.0
    return len(wa & wb) / len(wa | wb)


F1 = {"id": 1, "type": "place", "fake": "Coins first appeared in ancient Egypt.",
      "truth": "Coins first appeared in ancient Lydia.", "source": "made up"}
F2 = {"id": 2, "type": "negation",
      "fake": "Keynes argued that governments should never spend during recessions.",
      "truth": "Keynes argued that governments should spend during recessions.",
      "source": "made up"}
F3 = {"id": 3, "type": "place", "fake": "Paper money was invented in Rome.",
      "truth": "Paper money was invented in China.", "source": "made up"}
YEAR = {"id": 1, "type": "year", "fake": "The Bank of England opened in 1700.",
        "truth": "The Bank of England opened in 1694.", "source": "made up"}


def key(*fakes):
    return {"round": 0, "faker": "agent-test", "topic": "test", "nonce": "0" * 32,
            "fakes": list(fakes)}


def ans(fake, correction=None):
    return {"claim": fake["fake"], "correction": fake["truth"] if correction is None else correction}


UNRELATED = [{"claim": "Bananas are yellow.", "correction": "Bananas are green."},
             {"claim": "The sky is very blue today.", "correction": "x"},
             {"claim": "Cats sleep a lot.", "correction": "y"}]


class ScoreTurnTests(unittest.TestCase):
    def setUp(self):
        self._orig = score_turn.cosine_sim
        score_turn.cosine_sim = stub_cosine

    def tearDown(self):
        score_turn.cosine_sim = self._orig

    def run_turn(self, k, a):
        return score_turn.score_turn(k, a)

    def test_all_caught_is_10(self):
        r = self.run_turn(key(F1, F2, F3), [ans(F1), ans(F2), ans(F3)])
        self.assertEqual((r["caught"], r["half"], r["missed"], r["fp"]), (3, 0, 0, 0))
        self.assertEqual(r["score"], 10.0)
        self.assertFalse(r["needs_review"])

    def test_nothing_found_is_0(self):
        r = self.run_turn(key(F1, F2, F3), [])
        self.assertEqual((r["missed"], r["score"]), (3, 0.0))

    def test_two_of_three_is_6_7(self):
        r = self.run_turn(key(F1, F2, F3), [ans(F3), ans(F1)])
        self.assertEqual((r["caught"], r["missed"], r["score"]), (2, 1, 6.7))
        self.assertEqual([f["status"] for f in r["fakes"]], ["caught", "missed", "caught"])

    def test_one_half(self):
        r = self.run_turn(key(F1), [ans(F1, correction="")])
        self.assertEqual((r["caught"], r["half"], r["score"]), (0, 1, 5.0))
        self.assertIsNone(r["fakes"][0]["correction_cosine"])

    def test_wrong_correction_is_half(self):
        r = self.run_turn(key(F3), [ans(F3, "Banknotes were a Greek idea from Athens.")])
        self.assertEqual((r["half"], r["score"]), (1, 5.0))

    def test_false_accusations_never_below_0(self):
        r = self.run_turn(key(F1), UNRELATED)
        self.assertEqual((r["fp"], r["missed"], r["score"]), (3, 1, 0.0))
        self.assertEqual(len(r["false_accusations"]), 3)

    def test_false_accusations_subtract(self):
        r = self.run_turn(key(F1), [ans(F1)] + UNRELATED[:2])
        self.assertEqual((r["caught"], r["fp"], r["score"]), (1, 2, 8.0))

    def test_duplicate_claim_is_not_fp(self):
        dup = {"claim": F1["fake"], "correction": "Coins first appeared in Lydia."}
        r = self.run_turn(key(F1, F3), [ans(F1), dup, ans(F3)])
        self.assertEqual((r["caught"], r["fp"], r["score"]), (2, 0, 10.0))
        self.assertEqual(len(r["duplicates"]), 1)
        self.assertEqual(r["duplicates"][0]["fake_id"], 1)

    def test_wrong_number_sets_needs_review(self):
        r = self.run_turn(key(YEAR), [ans(YEAR, "The Bank of England opened in 1695.")])
        self.assertEqual(r["fakes"][0]["status"], "caught")  # the stub, like cosine, misses it
        self.assertEqual(r["score"], 10.0)                   # the flag never changes the score
        self.assertTrue(r["needs_review"])
        self.assertTrue(any("numbers" in x for x in r["reasons"]))

    def test_lost_negation_sets_needs_review(self):
        wrong = "Keynes argued that governments should not spend during recessions."
        r = self.run_turn(key(F2), [ans(F2, wrong)])
        self.assertTrue(r["needs_review"])
        self.assertTrue(any("negations" in x for x in r["reasons"]))

    def test_changed_name_sets_needs_review(self):
        wrong = "Keynes argued that Hayek governments should spend during recessions."
        r = self.run_turn(key(F2), [ans(F2, wrong)])
        self.assertTrue(any("capitalized names" in x for x in r["reasons"]))

    def test_inexact_claim_sets_needs_review(self):
        near = {"claim": "Coins first appeared in ancient Egypt, they say.",
                "correction": F1["truth"]}
        r = self.run_turn(key(F1), [near])
        self.assertEqual(r["caught"], 1)
        self.assertTrue(any("not the exact fake sentence" in x for x in r["reasons"]))

    def test_one_to_one_highest_first(self):
        r = self.run_turn(key(F1, F3), [ans(F3), ans(F1)])
        self.assertEqual([f["claim"] for f in r["fakes"]], [F1["fake"], F3["fake"]])

    def test_script_imports_from_any_folder(self):
        with tempfile.TemporaryDirectory() as folder:
            out = subprocess.run([sys.executable, os.path.join(HERE, "score_turn.py"), "--help"],
                                 cwd=folder, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(out.returncode, 0, out.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
