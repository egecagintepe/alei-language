import json
import subprocess
import sys
import unittest
from alei_language.l17_scope import report, marker_audit
from alei_language.l17_numbers import encode,decode
from alei_language.l17_science import report as science,equation,name_audit
from alei_language.l17_discourse import inspect
from alei_language.l17_review import report as review
from alei_language.l16_data import compositions
from alei_language.l16_grammar import report as old

class StandardizationTests(unittest.TestCase):
    def test_existing_civilization_corpus(self):
        for row in compositions():
            with self.subTest(id=row["id"]):
                r=report(row["alei"])
                self.assertEqual(r["tree"],old(row["alei"])["tree"])
                if r["spoken_scope"] is not None and "[" in r["normalized_alei"]:
                    self.assertEqual(report(r["spoken_scope"])["tree"],r["tree"])

    def test_spoken_and_written_scope(self):
        t="ne [ [ mei da sileven tüvanan ] ya [ sai da yelaren miselan ] ]."
        r=report(t)
        self.assertEqual(r["tree"]["kind"],"proposition_negation")
        self.assertEqual(r["tree"]["child"]["kind"],"and")
        self.assertEqual(report(r["spoken_scope"])["tree"],r["tree"])
        self.assertEqual(report(r["normalized_alei"])["tree"],r["tree"])

    def test_quantifiers(self):
        for marker,kind in (("sam","universal"),("jau","existential"),("fau","exclusive_focus")):
            r=report(marker+" hae lera vau hae ñi da sileven tüvanan vau.")
            self.assertEqual(r["tree"]["quantifier"],kind)
            self.assertEqual(r["tree"]["body"]["subject"]["kind"],"gap")
            self.assertEqual(report(r["normalized_alei"])["tree"],r["tree"])
        self.assertEqual(report("sam [ tüvan ] [ mei da sileven ñin ].")["tree"]["body"]["object"]["kind"],"gap")

    def test_middle_passive_active(self):
        a=report("Mei da falen lüran.")["tree"]
        m=report("vo [ lüra da falen ].")["tree"]
        p=report("il [ lüra da falen ] [ mei ].")["tree"]
        self.assertEqual(a["kind"],"verb")
        self.assertEqual(m["voice"],"middle")
        self.assertEqual(m["patient"]["head"],"lüra")
        self.assertIsNone(m["agent"])
        self.assertEqual(p["voice"],"passive")
        self.assertEqual(p["agent"]["head"],"mei")
        self.assertTrue(report("il [ lüra da falen ].")["tree"]["agent_unexpressed"])
        for t in ("vo [ lüra da falen ].","il [ lüra da falen ] [ mei ]."):
            r=report(t); self.assertEqual(report(r["spoken_scope"])["tree"],r["tree"])

    def test_other_scopes(self):
        examples=[
            ("jor [ mei ] [ sai da avelen ].","causative"),
            ("nau [ mei da liren şevanan ].","past_experiential_negation"),
            ("şae [ sai da avelen ] [ mei da nelaren ].","counterfactual"),
            ("şe-el [ sai vürelen ] [ mei va miraven sain ].","concessive"),
            ("şe hae sai va avelen vau hae mei va nelaren vau.","conditional")]
        for t,k in examples:
            with self.subTest(t=t):
                r=report(t); self.assertEqual(r["tree"]["kind"],k)
                self.assertEqual(report(r["spoken_scope"])["tree"],r["tree"])
                self.assertFalse(r["truth_verified"])

    def test_invalid_scope(self):
        for t in ("sam [ lera ] [ mei da sileven tüvanan ].","jau [ lera ] [ ñi liren ñin ].",
                  "vo [ lüra da sileven ].","il [ mei da liren sain ].",
                  "nau [ mei ne da liren şevanan ].","nau [ mei va liren şevanan ].",
                  "şae [ mei avelen ].","jor [ mei ] [ sai süli ].","sam lera da avelen.",
                  "sam hae lera ] hae ñi avelen vau.","ne [ mei avelen ] le?"):
            with self.subTest(t=t),self.assertRaises(ValueError): report(t)

    def test_numbers(self):
        for x in ("0","-12.500","9999","10000","123456789012345678901234567890.0100","-0.00","9"*64+"."+"1"*64):
            self.assertEqual(decode(encode(x)),("number",x))
        self.assertEqual(decode(encode("00042","identifier")),("identifier","00042"))
        for x in ("   ","dai zui ena","joi","joi ena pada davi","ne joi ena","dai ena pada","dai ena "+"ena "*64):
            with self.subTest(x=x),self.assertRaises(ValueError): decode(x)

    def test_units(self):
        r=science("feydur davi pada lume mili amper","A")
        self.assertEqual(r["conversion"],{"numerator":"1","denominator":"400","unit":"A"})
        self.assertEqual(science("döşem zui selsiyus","K")["conversion"]["numerator"],"5463")
        self.assertEqual(science("döşem zui selsiyus","K")["conversion"]["denominator"],"20")
        self.assertEqual(science("döşem ne pora des selsiyus","kelvin")["conversion"]["numerator"],"4663")
        self.assertEqual(science("döşem davi hade növi des teli pada ena lume K","°C")["conversion"]["numerator"],"0")
        self.assertEqual(science("oren dai ena zui zui zui zui sülav","s")["value_exact"],"10000")
        self.assertEqual(science("şevüla teli kulon","mC")["conversion"]["numerator"],"3000")
        for t,target in (("feydur ena volt",None),("döşem ne ena K",None),("görvem ena V","A"),("görvem joi ena V",None)):
            with self.subTest(t=t),self.assertRaises(ValueError): science(t,target)

    def test_equations(self):
        for name,left,right,value,unit in [
            ("ohm","feydur davi A","hedram teli Ω","6","V"),
            ("power","görvem teli V","feydur davi A","6","W"),
            ("energy","gevdur teli W","oren davi s","6","J"),
            ("charge","feydur teli A","oren davi s","6","C")]:
            self.assertEqual(equation(name,left,right)["result"],{"numerator":value,"denominator":"1","unit":unit})
        with self.assertRaises(ValueError): equation("ohm","görvem davi V","hedram teli Ω")

    def test_discourse(self):
        t=[{"speaker":"A","text":"Mei da liren şevanan.","links":{}},
           {"speaker":"A","text":"Mei va hüvaren.","links":{"clause.object":{"turn":1,"slot":"clause.object"}}}]
        r=inspect(t)
        self.assertEqual(r["turns"][1]["caller_links"]["clause.object"]["candidate_antecedent"]["np"]["head"],"şevan")
        self.assertFalse(r["referents_resolved"])
        self.assertEqual(inspect([t[0],{**t[1],"links":{}}])["turns"][1]["unlinked_omissions"],["clause.object"])
        with self.assertRaises(ValueError): inspect([t[0],{**t[1],"links":{"clause.object":{"turn":2,"slot":"clause.object"}}}])

    def test_review(self):
        r=review()
        self.assertEqual(r["root_count"],122)
        self.assertEqual(r["historical_gap_count"],18)
        self.assertEqual(sum(r["root_recommendations"].values()),122)
        self.assertTrue(all(x["decision"] is None for x in r["roots"]))
        self.assertFalse(r["release_ready"])
        self.assertEqual(marker_audit()["exact_collisions"],[])
        self.assertEqual(marker_audit()["orthographic_issues"],{})
        self.assertEqual(name_audit()["unresolved_collisions"],[])
        self.assertEqual(name_audit()["orthographic_issues"],{})

    def test_spoken_question_and_case(self):
        r=report("Sai yelen ke [ sileven tüvanan ] le?")
        self.assertEqual(report(r["spoken_scope"])["tree"],r["tree"])
        self.assertEqual(report("İl hae lüra da falen vau.")["tree"]["voice"],"passive")
        with self.assertRaises(ValueError): report("Il hae lüra da falen vau.")

    def test_comparison_focus_and_hortative(self):
        r=report("Mei ri lem peli lavari Sai ri lem nera.")
        self.assertEqual(r["tree"]["quality"],"lavari")
        self.assertEqual(r["tree"]["comparator"]["possessor"]["head"],"sai")
        self.assertEqual(report("Mei el saelen sain.")["tree"]["slot"],"subject")
        self.assertEqual(report("Mei da sileven tüvanan el.")["tree"]["slot"],"object")
        r=report("Mei naelen mi nemin.")
        self.assertEqual(r["tree"]["modifier"],"approximate_amount")
        self.assertIsNone(r["tree"]["child"]["object"]["quantity"])
        self.assertEqual(report("Jü hae Meina avelen lem ta vau.")["speech_act"],"hortative")
        for t in ("Mei peli [ Sai süli ] Sai nera.","Mei el naelen mi nemin.",
                  "Jü [ Sai avelen ].","Ne [ jü [ meina avelen ] ].","Mei naelen mi teli tüvanan."):
            with self.subTest(t=t),self.assertRaises(ValueError): report(t)

    def test_new_corpus_and_export(self):
        from alei_language.l17_data import check,dataset
        c=check()
        self.assertEqual(c["count"],36)
        self.assertEqual(c["failures"],[],c["failures"])
        self.assertEqual(c["structurally_recognized"],36)
        d=dataset()
        self.assertEqual(d["count"],413)
        self.assertTrue(all(not x["blind_evaluation_eligible"] for x in d["records"]))
        self.assertFalse(d["training_ready"])
        self.assertEqual(d["jsonl_sha256"],dataset()["jsonl_sha256"])

    def test_cli(self):
        for args in (["l17-message","vo [ lüra da falen ]."],["l17-number","00042","--direction","encode","--kind","identifier"],
                     ["l17-science","feydur davi A","--to","mA"],["l17-equation","ohm","feydur davi A","hedram teli Ω"]):
            r=subprocess.run([sys.executable,"-m","alei_language.cli",*args],capture_output=True,text=True)
            self.assertEqual(r.returncode,0,r.stderr)
            self.assertFalse(json.loads(r.stdout)["owner_adopted"])

if __name__=="__main__":
    unittest.main()
