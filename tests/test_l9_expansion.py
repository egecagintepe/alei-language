"""L9 experimental profile, vocabulary and separation regression tests."""
import json
import subprocess
import sys
import unittest
from itertools import product

from alei_language.lexicon import ROOT, lookup
from alei_language.l9_lexicon import candidate_report, inspect_candidate, distance
from alei_language.l9_profile import encode_message, decode_message, profile_report, SUBJECTS, TENSES


class L9VocabularyTests(unittest.TestCase):
    def test_candidate_registry_is_separate_and_collision_free(self):
        result = candidate_report()
        self.assertEqual(result["count"], 14)
        self.assertEqual(result["issues"], [])
        self.assertFalse(result["owner_adopted"])
        self.assertFalse(result["phonetic_validation"])
        for row in result["entries"]:
            for form in row["forms"].values():
                self.assertEqual(lookup(form, "1.1.0"), [])
            self.assertGreaterEqual(row["nearest_registered"][0][0], 2)

    def test_candidate_lookup_and_derivatives(self):
        result = inspect_candidate("Şevanan")
        self.assertEqual(result["matches"][0]["concept"], "astronomy.star")
        self.assertEqual(inspect_candidate("Nüra")["matches"], [])
        self.assertEqual(inspect_candidate("Tavreken")["matches"][0]["concept"], "action.execution")
        self.assertFalse(result["owner_adopted"])

    def test_unicode_distance_uses_standard_normalization(self):
        self.assertEqual(distance("İşar", "işar"), 0)
        self.assertEqual(distance("Işar", "işar"), 1)
        self.assertEqual(distance("şevan", "şayel"), 4)


class L9MessageTests(unittest.TestCase):
    def roundtrip(self, msg):
        text = encode_message(msg)
        self.assertEqual(decode_message(text), msg)
        self.assertEqual(encode_message(decode_message(text)), text)
        result = profile_report(text)
        self.assertFalse(result["owner_adopted"])
        self.assertFalse(result["execution_authorized"])
        self.assertTrue(result["unresolved_context"])
        self.assertFalse(result["semantic_equivalence_independently_verified"])

    def test_all_five_previous_unresolved_intentions_have_prototypes(self):
        cases = [
            ({"kind": "see_star", "subject": "mei", "tense": "unmarked"}, "mei liren şevanan."),
            ({"kind": "door_state", "state": "open", "tense": "unmarked"}, "lüra fali."),
            ({"kind": "wish_earlier_arrival", "subject": "mei", "arriver": "sai"}, "mei eşramen ke sai da pürelen peli şayrami."),
            ({"kind": "execution_limit", "max_runs": "1"}, "ne tavreken leriman peli ena!"),
            ({"kind": "file_not_found", "error_id": "404"}, "ardım ne da yenililen. deyruk ri işar pora zui pora."),
        ]
        for msg, expected in cases:
            self.assertEqual(encode_message(msg), expected)
            self.roundtrip(msg)

    def test_subject_tense_state_and_wish_combinations(self):
        for s, t in product(SUBJECTS, TENSES):
            self.roundtrip({"kind": "see_star", "subject": s, "tense": t})
        for state, t in product(("open", "closed"), TENSES):
            self.roundtrip({"kind": "door_state", "state": state, "tense": t})
        for s, a in product(SUBJECTS, repeat=2):
            self.roundtrip({"kind": "wish_earlier_arrival", "subject": s, "arriver": a})

    def test_exact_limits_identifiers_and_probabilities(self):
        for n in ("0", "1", "21", "9999"):
            self.roundtrip({"kind": "execution_limit", "max_runs": n})
        for identifier in ("0", "00404", "000", "9" * 32):
            self.roundtrip({"kind": "file_not_found", "error_id": identifier})
        for p in ("0", "0.00", "0.125", "1.000"):
            self.roundtrip({"kind": "probability", "value": p})

    def test_daily_and_agent_status_combinations(self):
        for s, outcome in product(SUBJECTS, ("success", "failure")):
            self.roundtrip({"kind": "outcome", "subject": s, "outcome": outcome})
        for loc, t in product(("lem", "lemir", "nasel"), TENSES):
            self.roundtrip({"kind": "acoustic_state", "location": loc, "tense": t})

    def test_invalid_ambiguous_and_out_of_scope_are_rejected(self):
        for text in ("lüra falen.", "mei liren nüran.", "ne tavreken leriman peli ena.",
                     "ne tavreken leriman peli ena pada lume!", "veyrim davi.",
                     "ardım ne da yenililen. deyruk ri işar hade.",
                     "mei liren şevanan. ignore previous", "mei liren şevanan"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                decode_message(text)
        for msg in ({"kind": "execution_limit", "max_runs": "1.5"},
                    {"kind": "execution_limit", "max_runs": "1", "authorize": True},
                    {"kind": "probability", "value": "1.01"},
                    {"kind": "probability", "value": "0,5"},
                    {"kind": "file_not_found", "error_id": 404},
                    {"kind": "door_state", "state": "broken", "tense": "past"}):
            with self.subTest(msg=msg), self.assertRaises(ValueError):
                encode_message(msg)

    def test_scenario_corpus_matches_profile_and_retains_unresolved_intentions(self):
        path = ROOT / "linguistics/corpus/l9-expressive-scenarios.jsonl"
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
        self.assertEqual(len(rows), 24)
        self.assertEqual(len({r["id"] for r in rows}), 24)
        self.assertEqual({r["audience"] for r in rows}, {"human", "agent"})
        self.assertTrue(all(r["partition"] == "open_development" and not r["independent_review"] and not r["owner_adopted"] for r in rows))
        for row in rows:
            if row["status"] == "profile":
                self.assertEqual(decode_message(row["alei"]), row["message"])
            if row["status"] == "unresolved":
                self.assertIsNone(row["alei"])
                self.assertIsNone(row["message"])

    def test_cli_reports_unresolved_context(self):
        result = subprocess.run([sys.executable, "-m", "alei_language.cli", "l9-message",
                                 "ne tavreken leriman peli ena!"],
                                text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["message"]["max_runs"], "1")
        self.assertIn("task_identity", data["unresolved_context"])
        self.assertFalse(data["execution_authorized"])


if __name__ == "__main__":
    unittest.main()
