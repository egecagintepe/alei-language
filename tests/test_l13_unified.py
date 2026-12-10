import json
import subprocess
import sys
import unittest
from alei_language.l13_grammar import decode, encode, report
from alei_language.l13_math import report as math
from alei_language.l13_discourse import inspect


class UnifiedTests(unittest.TestCase):
    def test_combined_focus_and_possession(self):
        t="mei sai ri davi neyi tüvanan da fa sileven."
        m=decode(t)
        self.assertEqual(encode(m),t)
        c=m["clause"]
        self.assertEqual(c["order"],"SOV")
        self.assertEqual(c["object"]["possessor"],"sai")
        self.assertEqual(c["object"]["count"],2)

    def test_nested_focus_and_outer_conditional(self):
        t="şe sai ne yelen ke mei ri tüvanan sileven, mei va miraven sain."
        m=decode(t)
        self.assertEqual(encode(m),t)
        self.assertEqual(m["kind"],"conditional")
        self.assertTrue(m["antecedent"]["negated"])
        self.assertFalse(m["antecedent"]["complement"]["negated"])
        self.assertEqual(m["antecedent"]["complement"]["order"],"SOV")
        self.assertIn("antecedent.complement.subject",report(t)["unexpressed_arguments"])

    def test_sov_with_adjunct(self):
        t="mei davi şevanan da liren nasel lo."
        self.assertEqual(encode(decode(t)),t)
        self.assertEqual(report(t)["experimental_words"],["şevan"])

    def test_legacy_compatible_and_links(self):
        for t in ("mei da fa sileven tüvanan.",
                  "mei ne yelen ke sevaren.",
                  "mei da sileven miselan lia sai ne da yelaren miselan.",
                  "sai da liren mein le?",
                  "mei naelen ke sai yelen ke sileven davi neyi tüvanan."):
            self.assertEqual(encode(decode(t)),t)

    def test_reject_ambiguities_and_outside_scope(self):
        for t in ("mei tüvanan da va sileven.","mei avelen tüvanan.",
                  "mei avelen ya sai avelen ya eli avelen.",
                  "şe mei avelen, sai avelen, eli avelen.",
                  "mei naelen ke yelen ke yelen ke yelen ke avelen.",
                  "mei liren tüvan.","mei avelen. extra"):
            with self.subTest(t=t),self.assertRaises(ValueError):
                decode(t)

    def test_exact_math(self):
        self.assertEqual(math("ena pada lume zui + davi")["result"],
                         {"numerator":"7","denominator":"2","unit":None})
        self.assertEqual(math("ena / teli")["result"]["denominator"],"3")
        self.assertEqual(math("- davi - - teli")["result"]["numerator"],"1")
        self.assertEqual(math("davi fimar + teli fimar")["result"],
                         {"numerator":"5","denominator":"1","unit":"fimar"})
        self.assertEqual(math("davi fimar / ena fimar")["result"]["unit"],None)
        self.assertTrue(math("ena pada zui = ena")["result"]["boolean"])
        self.assertEqual(math("ena pada lume zui + ena")["left"]["decimal_exact"],"1.50")

    def test_math_rejects_incompatible_units_and_bad_syntax(self):
        for t in ("ena fimar + ena sülav","ena / zui","ena fimar * ena fimar",
                  "ena / ena fimar","ena + ena + ena","ena +","ena + ena unknown"):
            with self.subTest(t=t),self.assertRaises(ValueError):
                math(t)

    def test_discourse_explicit_only(self):
        a={"speaker":"A","text":"mei va tavreken leriman.","bindings":{"clause.Patient":"task-42"}}
        b={"speaker":"B","text":"mei va tavreken leriman.","bindings":{"clause.Patient":"task-42"}}
        c={"speaker":"B","text":"mei va tavreken leriman.","bindings":{}}
        result=inspect([a,b,c])
        self.assertEqual(len(result["reference_label_occurrences"]["task-42"]),2)
        self.assertIn("clause.Patient",result["turns"][2]["unbound_slots"])
        self.assertFalse(result["referents_resolved"])
        self.assertFalse(result["execution_authorized"])
        with self.assertRaises(ValueError):
            inspect([{**a,"bindings":{"clause.Unknown":"task-42"}}])

    def test_coverage_and_corpus(self):
        from alei_language.l13_data import coverage, dataset
        c=coverage()
        self.assertEqual(c["count"],26)
        self.assertEqual(c["statuses"],{"reuse":10,"candidate":6,"description":4,"unresolved":6})
        self.assertFalse(c["owner_adopted"])
        d=dataset()
        self.assertEqual(d["count"],140)
        self.assertEqual(d["new_compositions"],17)
        self.assertLess(d["distinct_normalized_surfaces"],d["count"])
        self.assertTrue(d["repeated_surface_groups"])
        self.assertTrue(all(not r["blind_evaluation_eligible"] for r in d["records"]))
        self.assertEqual(d["jsonl_sha256"],dataset()["jsonl_sha256"])
        self.assertFalse(d["training_ready"])

    def test_cli(self):
        for args in (["l13-message","mei sai ri tüvanan da sileven."],
                     ["l13-math","ena + davi"]):
            p=subprocess.run([sys.executable,"-m","alei_language.cli",*args],capture_output=True,text=True)
            self.assertEqual(p.returncode,0,p.stderr)
            self.assertFalse(json.loads(p.stdout)["owner_adopted"])


if __name__=="__main__":
    unittest.main()
