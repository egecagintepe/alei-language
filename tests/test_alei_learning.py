"""Reproducible, non-hallucinated, opt-in answer reveal for Alei learners."""
import json
import subprocess
import sys
import unittest

from alei_language.learning import make_practice


class LearningPracticeTests(unittest.TestCase):
    def test_default_practice_is_deterministic_and_answer_free(self):
        a = make_practice(count=5, seed=102)
        b = make_practice(count=5, seed=102)
        self.assertEqual(a, b)
        self.assertFalse(a["answers_revealed"])
        self.assertEqual(a["count"], 5)
        self.assertEqual(len({x["exercise_id"] for x in a["exercises"]}), 5)
        self.assertTrue(all("source_answer" not in x for x in a["exercises"]))
        self.assertTrue(all(x["review_label"] == "accurate" for x in a["exercises"]))

    def test_reveal_answers_only_if_requested(self):
        a = make_practice(count=3, seed=7, reveal=False)
        b = make_practice(count=3, seed=7, reveal=True)
        self.assertEqual([x["prompt"] for x in a["exercises"]],
                         [x["prompt"] for x in b["exercises"]])
        self.assertTrue(all("source_answer" in x for x in b["exercises"]))
        self.assertTrue(all("assistant_review_note" in x for x in b["exercises"]))

    def test_reverse_direction_and_provenance(self):
        forward = make_practice(count=4, seed=12, direction="alei-to-tr", reveal=True)
        reverse = make_practice(count=4, seed=12, direction="tr-to-alei", reveal=True)
        for first, second in zip(forward["exercises"], reverse["exercises"]):
            self.assertEqual(first["source_id"], second["source_id"])
            self.assertEqual(first["prompt"], second["source_answer"])
            self.assertEqual(first["source_answer"], second["prompt"])
            self.assertIsInstance(first["source_line"], int)
        self.assertFalse(forward["independent_human_validated"])
        self.assertFalse(forward["graded_or_certified"])

    def test_reject_invalid_parameters(self):
        params = [
            {"count": 0},
            {"count": 102},
            {"count": True},
            {"seed": 1.5},
            {"direction": "made-up"},
        ]
        for kwargs in params:
            with self.subTest(kwargs=kwargs):
                with self.assertRaises(ValueError):
                    make_practice(**kwargs)

    def test_cli_practice_json_contract(self):
        process = subprocess.run([
            sys.executable, "-m", "alei_language.cli", "practice",
            "--count", "2", "--seed", "4", "--direction", "tr-to-alei",
        ], capture_output=True, text=True)
        self.assertEqual(process.returncode, 0, process.stderr)
        data = json.loads(process.stdout)
        self.assertEqual(data["count"], 2)
        self.assertTrue(all("source_answer" not in x for x in data["exercises"]))


if __name__ == "__main__":
    unittest.main()
