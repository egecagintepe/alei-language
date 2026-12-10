"""Guardrails for source-backed review and public experimental CLI."""
import json
import subprocess
import sys
import unittest

from alei_language.corpus_review import corpus_review_report, read_reviewed_examples


class CorpusReviewTests(unittest.TestCase):
    def test_exact_pinned_source_coverage_and_unique_ids(self):
        cases = read_reviewed_examples()
        self.assertEqual(len(cases), 101)
        self.assertEqual([case["number"] for case in cases], list(range(1, 102)))
        self.assertEqual(len({case["source_id"] for case in cases}), 101)

    def test_review_never_masquerades_as_independent_validation(self):
        result = corpus_review_report()
        self.assertEqual(result["total_examples"], 101)
        self.assertFalse(result["independent_evaluation"])
        self.assertFalse(result["grammar_certification"])
        self.assertTrue(all(not c["independent_human_verified"] for c in result["examples"]))
        self.assertTrue(all(c["review_authority"] == "assistant_annotation_only" for c in result["examples"]))

    def test_source_provenance_and_gloss_are_retained(self):
        case = corpus_review_report(1)["examples"][0]
        self.assertEqual(case["source_id"], "example-sentences:1121")
        self.assertEqual(case["text"], "Alei!")
        self.assertEqual(case["source_gloss_tr"], "Merhaba!")
        self.assertEqual(case["source_line"], 1121)

    def test_positional_review_note_is_visible_for_ambiguity(self):
        case = corpus_review_report(19)["examples"][0]
        self.assertEqual(case["number"], 19)
        self.assertTrue(case["assistant_review_note"])
        self.assertTrue(case["source_section"])
        self.assertTrue(case["positional_role_annotation"])

    def test_report_group_counts_are_exhaustive(self):
        report = corpus_review_report()
        self.assertEqual(sum(report["linguistic_review_counts"].values()), 101)
        self.assertEqual(sum(report["translation_review_counts"].values()), 101)

    def test_invalid_row_selection_fails_closed(self):
        for selection in (0, 102, -1, 1.0, True):
            with self.subTest(selection=selection):
                with self.assertRaises(ValueError):
                    corpus_review_report(selection)

    def _cli(self, *args):
        return subprocess.run([sys.executable, "-m", "alei_language.cli", *args],
                              check=False, capture_output=True, text=True)

    def test_cli_can_inspect_one_attested_example(self):
        result = self._cli("audit-examples", "--number", "4")
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["total_examples"], 1)
        self.assertEqual(data["examples"][0]["number"], 4)

    def test_cli_rejects_out_of_range_example(self):
        result = self._cli("audit-examples", "--number", "102")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("between 1 and 101", result.stderr)

    def test_cli_explicitly_exposes_isolated_l6_mode(self):
        result = self._cli("parse-ast", "Mei da miraven sain.",
                           "--version", "1.1.0", "--mode", "l6")
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["status"], "supported")
        self.assertTrue(data["is_experimental"])


if __name__ == "__main__":
    unittest.main()
