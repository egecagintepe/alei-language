import unittest

from alei_language.surface_cost import text_cost, surface_cost_report


class SurfaceCostTests(unittest.TestCase):
    def test_distinguishes_code_points_and_utf8_bytes(self):
        self.assertEqual(text_cost("Şe ñ"), {
            "unicode_code_points": 4, "utf8_bytes": 6, "whitespace_units": 2,
        })

    def test_empty_and_whitespace(self):
        self.assertEqual(text_cost("")["whitespace_units"], 0)
        self.assertEqual(text_cost(" a  b\n c ")["whitespace_units"], 3)

    def test_complete_source_corpus_and_totals(self):
        result = surface_cost_report()
        self.assertEqual(result["example_count"], 101)
        self.assertEqual(len({r["source_id"] for r in result["examples"]}), 101)
        for lang in ("alei", "turkish"):
            for metric, total in result["totals"][lang].items():
                self.assertEqual(total, sum(r[lang][metric] for r in result["examples"]))
        self.assertEqual(result["examples"][0]["alei"], text_cost("Alei!"))
        self.assertEqual(result["examples"][0]["turkish"], text_cost("Merhaba!"))

    def test_no_false_efficiency_or_blind_evaluation_claim(self):
        result = surface_cost_report()
        self.assertEqual(result["partition"], "open_development")
        self.assertFalse(result["semantic_equivalence_verified"])
        self.assertFalse(result["independent_evaluation"])
        self.assertFalse(result["tokenizer_benchmark"])
        self.assertTrue(result["limitations"])


if __name__ == "__main__":
    unittest.main()
