import unittest

from alei_language.numerals import encode_number, decode_number, number_report


class NumeralTests(unittest.TestCase):
    def test_source_examples(self):
        for value, word in [
            ("0", "zui"), ("10", "des"), ("20", "davi des"),
            ("21", "davi des ena"), ("321", "teli hade davi des ena"),
            ("1000", "mavi"), ("1.5", "ena pada lume"),
        ]:
            with self.subTest(value=value):
                self.assertEqual(encode_number(value), word)
                self.assertEqual(decode_number(word), value)

    def test_every_supported_integer_round_trips(self):
        for n in range(10000):
            value = str(n)
            self.assertEqual(decode_number(encode_number(value)), value)

    def test_fraction_zero_and_exact_scale(self):
        for value in ("0.00", "1.050", "9999.9999", "123.0040"):
            self.assertEqual(decode_number(encode_number(value)), value)
        self.assertEqual(encode_number("1,50"), "ena pada lume zui")
        self.assertEqual(decode_number("ENA  PADA LUME ZUİ"), "1.50")

    def test_reject_unsupported_numeric_inputs(self):
        for value in ("", "-1", "+2", "01", "10000", "1e3", "1.", ".5",
                      "1.2.3", "1,000.0", "1." + "0" * 65, 1.2, True):
            with self.subTest(value=value), self.assertRaises(ValueError):
                encode_number(value)

    def test_reject_unsupported_word_sequences(self):
        for value in ("", "pada ena", "ena pada", "ena pada des", "zui des",
                      "des des", "davi teli", "des hade", "ena des", "mora",
                      "ena pada ena pada ena", "zui ena", "mavi mavi", "ZUI"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                decode_number(value)

    def test_report_marks_bounded_scope(self):
        result = number_report("teli hade davi des ena", direction="decode")
        self.assertEqual(result["decimal_exact"], "321")
        self.assertEqual(result["source_section"], "v1.0 §4.10")
        self.assertFalse(result["full_numeral_grammar"])
        self.assertEqual(result["language_version"], "1.1.0")


if __name__ == "__main__":
    unittest.main()
