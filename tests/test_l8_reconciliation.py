"""Version and semantic-role regression checks for the conservative parser."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

from alei_language.grammar import parse_alei, parse_clause
from alei_language.lexicon import ROOT


class L8ReconciliationTests(unittest.TestCase):
    def test_all_historical_gaps_have_exactly_one_review(self):
        def read(name):
            path = ROOT / "linguistics/grammar" / name
            return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
        original = read("grammar-gap-register.jsonl")
        review = read("l8-gap-reconciliation.jsonl")
        self.assertEqual(len(original), 18)
        self.assertEqual(len(review), 18)
        self.assertEqual({r["gap_id"] for r in original}, {r["gap_id"] for r in review})
        self.assertTrue(all(r["owner_adopted"] is False for r in review))
        self.assertTrue(all(r["review_type"] == "assistant_source_comparison" for r in review))

    def test_narrow_parser_uses_requested_version(self):
        self.assertEqual(parse_clause("Mei miraven sain.", version="1.1.0")["status"], "parsed")
        self.assertEqual(parse_clause("Mei miraven sain.", version="1.0")["status"], "unsupported")

    def test_perceptual_subject_and_object_roles(self):
        ast = parse_alei("Mei liren nüran.", version="1.1.0")
        self.assertEqual(ast.status, "supported")
        self.assertTrue(ast.predicate.valency_satisfied)
        self.assertEqual({a.role: a.value for a in ast.predicate.arguments},
                         {"Experiencer": "mei", "Stimulus": "nüra"})

    def test_beneficiary_is_not_patient(self):
        ast = parse_alei("Mei miraven sain.", version="1.1.0")
        self.assertTrue(ast.predicate.valency_satisfied)
        self.assertEqual({a.role: a.value for a in ast.predicate.arguments},
                         {"Agent": "mei", "Beneficiary": "sai"})

    def test_wanted_object_is_goal(self):
        ast = parse_alei("Mei naelen nemin.", version="1.1.0")
        self.assertTrue(ast.predicate.valency_satisfied)
        self.assertEqual({a.role: a.value for a in ast.predicate.arguments},
                         {"Experiencer": "mei", "Goal": "nemi"})

    def test_imperative_does_not_invent_patient(self):
        ast = parse_alei("Sileven!", version="1.1.0")
        self.assertEqual(ast.speech_act, "imperative")
        self.assertFalse(ast.predicate.valency_satisfied)
        self.assertEqual(ast.predicate.arguments[0].value, "implied_2nd_person")

    def test_thinking_imperative_has_experiencer(self):
        ast = parse_alei("Aremen!", version="1.1.0")
        self.assertTrue(ast.predicate.valency_satisfied)
        self.assertEqual(ast.predicate.arguments[0].role, "Experiencer")

    def test_numeric_cli_contract(self):
        process = subprocess.run([sys.executable, "-m", "alei_language.cli", "number",
                                  "ena pada lume zui", "--direction", "decode"],
                                 capture_output=True, text=True)
        self.assertEqual(process.returncode, 0, process.stderr)
        data = json.loads(process.stdout)
        self.assertEqual(data["decimal_exact"], "1.50")
        self.assertFalse(data["full_numeral_grammar"])


if __name__ == "__main__":
    unittest.main()
