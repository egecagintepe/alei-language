"""Regression checks for L6 embedded-clause and comparative validation.

All mechanisms exercised here are experimental L6 proposals, not owner-adopted
Alei grammar. Tests document the parser's limited recognition contract.
"""
import unittest

from alei_language.grammar import parse_alei


class TestL6StructuralGuards(unittest.TestCase):
    def parse(self, utterance):
        return parse_alei(utterance, version="1.1.0", mode="l6")

    def test_valid_conditional_antecedent(self):
        ast = self.parse("Şe Sai da avelen, Mei va miraven sain.")
        self.assertEqual(ast.status, "supported")
        self.assertEqual(ast.mood, "conditional")

    def test_unknown_conditional_antecedent_is_not_accepted(self):
        ast = self.parse("Şe Xyza da avelen, Mei va miraven sain.")
        self.assertEqual(ast.status, "unknown_lexeme")
        self.assertTrue(any("Xyza" in d for d in ast.diagnostics))

    def test_incomplete_conditional_antecedent_is_not_accepted(self):
        ast = self.parse("Şe Sai da falen, Mei va miraven sain.")
        self.assertEqual(ast.status, "unsupported")

    def test_missing_conditional_consequent_is_not_accepted(self):
        ast = self.parse("Şe Sai da avelen,")
        self.assertEqual(ast.status, "unsupported")

    def test_concessive_with_imperative_remains_recognized(self):
        ast = self.parse("Şe-el Sai vürelen, aremen!")
        self.assertEqual(ast.status, "supported")
        self.assertEqual(ast.mood, "concessive")

    def test_verified_quotation(self):
        ast = self.parse('Mei da vesen: "Mei süli."')
        self.assertEqual(ast.status, "supported")
        self.assertEqual(ast.construction, "quotative")

    def test_quote_requires_speech_frame(self):
        ast = self.parse('Mei da falen lüran: "Mei süli."')
        self.assertEqual(ast.status, "unsupported")

    def test_quote_rejects_unregistered_embedded_word(self):
        ast = self.parse('Mei da vesen: "Xyza süli."')
        self.assertEqual(ast.status, "unsupported")

    def test_valid_full_comparison(self):
        ast = self.parse("Eli peli süli Mei nera.")
        self.assertEqual(ast.status, "supported")
        self.assertEqual(ast.comparative["standard"], "Mei")

    def test_comparison_requires_quality(self):
        for utterance in ("Eli peli.", "Eli peli tüvan."):
            with self.subTest(utterance=utterance):
                self.assertEqual(self.parse(utterance).status, "unsupported")

    def test_comparison_rejects_ablative_substitution(self):
        self.assertEqual(self.parse("Eli peli süli Mei fi.").status, "unsupported")

    def test_comparison_rejects_missing_standard(self):
        self.assertEqual(self.parse("Eli peli süli nera.").status, "unsupported")

    def test_comparison_rejects_stray_nera(self):
        self.assertEqual(self.parse("Eli süli Mei nera.").status, "unsupported")

    def test_relative_subject_has_required_embedded_object(self):
        self.assertEqual(
            self.parse("Lera ke sileven da avelen.").status,
            "unsupported",
        )

    def test_relative_subject_rejects_spurious_object(self):
        self.assertEqual(
            self.parse("Lera ke şürelen tüvanan da avelen.").status,
            "unsupported",
        )

    def test_relative_object_requires_a_transitive_embedded_verb(self):
        self.assertEqual(
            self.parse("Tüvan ke lera avelen fali.").status,
            "unsupported",
        )

    def test_valid_relative_subject_and_object_stay_recognized(self):
        self.assertEqual(
            self.parse("Lera ke sileven tüvanan da avelen.").status,
            "supported",
        )
        self.assertEqual(
            self.parse("Tüvan ke lera sileven fali.").status,
            "supported",
        )

    def test_attested_en_ending_nominal_is_not_a_verb(self):
        # The v1.0 audit explicitly notes that Oren is an attested root
        # ending in -en; surface spelling cannot by itself license a verb.
        ast = self.parse("Oren süli.")
        self.assertEqual(ast.status, "supported")
        self.assertEqual(ast.construction, "nominal_predicate")
        self.assertEqual(ast.subject, "Oren")

    def test_case_independent_canonical_coordination(self):
        ast = self.parse("Mei da lümalen lüran YA Sai da falen elin.")
        self.assertEqual(ast.status, "supported")
        self.assertEqual(ast.construction, "coordinate_sentence")
        self.assertEqual(len(ast.coordinate_clauses), 2)


if __name__ == "__main__":
    unittest.main()
