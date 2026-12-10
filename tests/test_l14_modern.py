import unittest
import json
import subprocess
import sys
from alei_language.lexicon import lookup, normalize
from alei_language.orthography import validate
from alei_language.l14_lexicon import audit, read
from alei_language.l9_lexicon import candidate_rows, proposed_forms
from alei_language.l12_lexicon import rows as l12_rows
from alei_language.l14_quantity import quantity, encode_quantity, spoken_math, QUANTIFIERS, OPERATORS, HEADS

class ModernLanguageTests(unittest.TestCase):
    def test_candidate_review_and_screen(self):
        r=audit()
        self.assertEqual(r["new_candidates"],20)
        self.assertEqual(r["total_candidates"],46)
        self.assertEqual(r["issues"],[])
        self.assertEqual(sum(r["prior_review_counts"].values()),26)
        self.assertFalse(r["owner_adopted"])
        for entry in r["entries"]:
            for form in entry["forms"].values():
                self.assertFalse(lookup(form,"1.1.0"))

    def test_particles_remain_experimental(self):
        forms={f for r in candidate_rows()+l12_rows()+read("l14-candidates.jsonl") for f in proposed_forms(r).values()}
        markers=list(QUANTIFIERS.values())+list(OPERATORS.values())
        self.assertEqual(len(markers),len(set(markers)))
        for marker in markers:
            self.assertFalse(validate(marker))
            self.assertFalse(lookup(marker,"1.1.0"))
            self.assertNotIn(marker,forms)

    def test_distinguish_quantity_kinds(self):
        for text,kind in (("döy teli tüvan","exact"),("bey teli tüvan","minimum"),
                          ("hüy teli tüvan","maximum"),("gö teli tüvan","ordinal")):
            r=quantity(text)
            self.assertEqual(r["kind"],kind)
            self.assertEqual(r["count"],"3")
            self.assertEqual(r["head"],"tüvan")
            self.assertFalse(r["owner_adopted"])
            self.assertEqual(encode_quantity(kind,"3","tüvan"),text)

    def test_noun_count_roundtrip(self):
        for head in HEADS:
            for kind in QUANTIFIERS:
                for case in ("plain","object"):
                    for n in ("1","21","9999"):
                        t=encode_quantity(kind,n,head,case)
                        r=quantity(t)
                        self.assertEqual((r["kind"],r["count"],r["head"],r["case"]),(kind,n,head,case))

    def test_invalid_quantities(self):
        for t in ("gö zui tüvan","döy ena pada lume tüvan","bey davi","teli tüvan",
                  "hüy teli unknown","döy teli tüvan extra","döy des des tüvan"):
            with self.subTest(t=t),self.assertRaises(ValueError):
                quantity(t)

    def test_exact_spoken_math(self):
        for t,n,d in (("davi veş teli","5","1"),("ena dör davi","-1","1"),
                      ("davi güy teli","6","1"),("ena jüm teli","1","3"),
                      ("ena pada lume zui veş davi","7","2")):
            r=spoken_math(t)
            self.assertEqual((r["result"]["numerator"],r["result"]["denominator"]),(n,d))
            self.assertFalse(r["owner_adopted"])
        self.assertTrue(spoken_math("ena hös ena pada zui")["result"]["boolean"])
        self.assertFalse(spoken_math("ena hös davi")["result"]["boolean"])
        self.assertEqual(spoken_math("ena pada lume zui veş davi")["left_exact"],"1.50")

    def test_invalid_spoken_math(self):
        for t in ("ena jüm zui","ena veş ena veş ena","ena + davi","ena fimar veş ena fimar",
                  "- ena veş davi","ena veş","güy teli"):
            with self.subTest(t=t),self.assertRaises(ValueError):
                spoken_math(t)

    def test_human_centered_expression_and_science_corpus(self):
        from alei_language.l14_expression import report
        from alei_language.lexicon import ROOT
        rows=[json.loads(line) for line in (ROOT/"linguistics/corpus/l14-modern-expressions.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
        self.assertEqual(len(rows),18)
        for row in rows:
            r=report(row["alei"])
            self.assertEqual(r["kind"],row["expected_kind"])
            self.assertFalse(r["truth_verified"])
            self.assertFalse(r["consent_verified"])
            self.assertFalse(r["execution_authorized"])
            self.assertFalse(row["owner_adopted"])
        r=report("Mei ne aydemen rümalan.")
        self.assertTrue(r["negated"])
        self.assertEqual(r["roles"]["ConsentTarget"],"rümal")
        self.assertIn("aydemen",r["experimental_words"])
        self.assertEqual(report("Mei deyremi.")["experimental_words"],["deyremi"])

    def test_expression_rejects_invalid_semantic_frames(self):
        from alei_language.l14_expression import report
        for text in ("mei du süli.","mei aydemen tüvanan.","mei löşaren feyduran.",
                     "mei şevrimen sain.","mei ne ne süli.","mei süli. extra"):
            with self.subTest(text=text),self.assertRaises(ValueError):
                report(text)

    def test_cli(self):
        for args in (["l14-quantity","hüy teli tüvan"],["l14-math","ena jüm teli"],["l14-expression","Mei yövari."]):
            p=subprocess.run([sys.executable,"-m","alei_language.cli",*args],text=True,capture_output=True)
            self.assertEqual(p.returncode,0,p.stderr)
            self.assertFalse(json.loads(p.stdout)["owner_adopted"])

if __name__=="__main__":
    unittest.main()
