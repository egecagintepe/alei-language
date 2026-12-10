import json
import subprocess
import sys
import unittest
from alei_language.lexicon import ROOT, lookup
from alei_language.l15_language import report
from alei_language.l15_science import report as science
from alei_language.l15_lexicon import audit, weighted
from alei_language.l9_lexicon import proposed_forms

class RenaissanceTests(unittest.TestCase):
    def test_new_lexical_screen(self):
        r=audit()
        self.assertEqual(r["new_candidates"],12)
        self.assertEqual(r["total_candidates"],58)
        self.assertEqual(r["issues"],[])
        self.assertGreater(r["review_pair_count"],0)
        self.assertFalse(r["phonetic_validation"])
        for entry in r["new_entries"]:
            for form in proposed_forms(entry).values():
                self.assertFalse(lookup(form,"1.1.0"))

    def test_similarity_heuristic(self):
        self.assertEqual(weighted("Gördan","Gördan"),0)
        self.assertEqual(weighted("do","dö"),1)
        self.assertEqual(weighted("da","du"),2)
        self.assertEqual(weighted("sa","s"),2)
        self.assertEqual(weighted("do","dö"),weighted("dö","do"))

    def test_all_corpus_examples(self):
        path=ROOT/"linguistics/corpus/l15-renaissance-expressions.jsonl"
        rows=[json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
        self.assertEqual(len(rows),22)
        for row in rows:
            with self.subTest(id=row["id"]):
                r=report(row["alei"])
                self.assertEqual(r["analysis"]["kind"],row["expected_kind"])
                self.assertFalse(r["truth_verified"])
                self.assertFalse(r["execution_authorized"])
                self.assertFalse(r["consent_verified"])
                self.assertFalse(row["owner_adopted"])

    def test_quantified_scope(self):
        r=report("Mei naelen ke Sai sileven bey teli tüvanan.")["analysis"]
        self.assertEqual(r["quantity_scope"],"clause.complement.object")
        self.assertEqual(r["quantity"]["kind"],"minimum")
        self.assertEqual(r["quantity"]["count"],"3")
        self.assertEqual(report("Mei hüy des davi tüvanan va sileven.")["analysis"]["quantity"]["count"],"12")
        r=report("Şe Sai da sileven döy teli tüvanan, Mei va miraven sain.")["analysis"]
        self.assertEqual(r["quantity_scope"],"antecedent.object")

    def test_annotations_do_not_certify_claim(self):
        for label,expected in (("Liren","claimed_observation"),("Tiren","claimed_hearing"),
                               ("Lüminen","claimed_inference"),("Neyrek","expressed_doubt")):
            r=report(label+": Eli da avelen lem ta.")
            self.assertEqual(r["information_annotation"]["source"],expected)
            self.assertFalse(r["source_verified"])
        r=report("Veyrim zui pada növi lume zui: Eli da avelen lem ta.")
        self.assertEqual(r["information_annotation"]["probability"],"0.750")
        self.assertEqual(r["annotation_scope"],"whole_proposition")

    def test_reject_invalid_scope_and_annotations(self):
        for t in ("mei liren döy teli tüvan.", "mei liren gö zui tüvanan.",
                  "mei liren döy ena tüvanan lia sai liren tüvanan.",
                  "mei liren döy ena tüvanan ya sai liren bey ena tüvanan.",
                  "veyrim davi: mei avelen.", "liren: sai avelen le?",
                  "tiren: ne avelen!", "liren: tiren: mei avelen.",
                  "şira, mei avelen!", "mei şevrimen tüvanan.",
                  "mei ne yelen ke şevrimen tüvanan.", "şira, şevrimen tüvanan!"):
            with self.subTest(t=t),self.assertRaises(ValueError):
                report(t)

    def test_scientific_values_and_exact_conversion(self):
        r=science("Feydur davi pada lume mA","A")
        self.assertEqual(r["value_exact"],"2.5")
        self.assertEqual(r["conversion"],{"numerator":"1","denominator":"400","unit":"A"})
        self.assertEqual(science("görvem ena pada zui V","mV")["value_exact"],"1.0")
        self.assertEqual(science("görvem ena pada zui V","mV")["conversion"]["numerator"],"1000")
        self.assertEqual(science("oren davi h","min")["conversion"]["numerator"],"120")
        self.assertEqual(science("görvem - ena V")["value_exact"],"-1")
        self.assertFalse(r["measurement_verified"])

    def test_invalid_science(self):
        for t,target in (("feydur ena V",None),("görvem ena v",None),
                         ("döşem - ena K",None),("görvem ena V","A"),
                         ("görvem ena V","mv"),("görvem ena V extra",None),
                         ("görvem - V",None),("döşem ena °C",None)):
            with self.subTest(t=t),self.assertRaises(ValueError):
                science(t,target)

    def test_cli(self):
        for args in (["l15-message","Şira, miraven mein."],
                     ["l15-science","Feydur davi mA","--to","A"]):
            p=subprocess.run([sys.executable,"-m","alei_language.cli",*args],capture_output=True,text=True)
            self.assertEqual(p.returncode,0,p.stderr)
            self.assertFalse(json.loads(p.stdout)["owner_adopted"])

if __name__=="__main__":
    unittest.main()
