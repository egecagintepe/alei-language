"""Checks for bounded phonology reporting; no inferred IPA certification."""
import json
import subprocess
import sys
import unittest

from alei_language.phonology import phonology_profile


class PhonologyReportTests(unittest.TestCase):
    def test_diphthong_counts_as_one_nucleus(self):
        result = phonology_profile("Saelen", version="1.0")
        self.assertTrue(result["orthography_valid"])
        self.assertEqual(result["vowel_nuclei"], ["ae", "e"])
        self.assertEqual(result["nucleus_count"], 2)
        self.assertEqual(result["predicted_stress_nucleus_index_zero_based"], 0)
        self.assertTrue(result["prediction_only"])
        self.assertFalse(result["human_pronunciation_verified"])

    def test_one_nucleus_word(self):
        result = phonology_profile("Mei", version="1.0")
        self.assertEqual(result["vowel_nuclei"], ["ei"])
        self.assertEqual(result["nucleus_count"], 1)
        self.assertEqual(result["predicted_stress_nucleus_index_zero_based"], 0)

    def test_alei_greeting_does_not_silence_stress_conflict(self):
        result = phonology_profile("Alei", version="1.1.0")
        self.assertEqual(result["vowel_nuclei"], ["a", "ei"])
        self.assertEqual(result["predicted_stress_nucleus_index_zero_based"], 0)
        self.assertTrue(any("issue #11" in item for item in result["warnings"]))

    def test_nonword_or_multiword_is_not_certified(self):
        invalid = phonology_profile("Alei!")
        self.assertFalse(invalid["orthography_valid"])
        self.assertEqual(invalid["lexical_status"], "invalid_orthography")
        for word in ("", "Alei Mei", "   "):
            with self.subTest(word=word), self.assertRaises(ValueError):
                phonology_profile(word)

    def test_cli_publishes_same_limited_information(self):
        result = subprocess.run([
            sys.executable, "-m", "alei_language.cli", "phonology", "Alei",
            "--version", "1.1.0"
        ], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["nucleus_count"], 2)
        self.assertFalse(data["human_pronunciation_verified"])


if __name__ == "__main__":
    unittest.main()
