import json
import subprocess
import sys
import unittest
from alei_language.lexicon import ROOT, lookup
from alei_language.l16_lexicon import audit, review, catalog, inspect
from alei_language.l16_grammar import report, inventory_report
from alei_language.l16_data import check_corpus, dataset

class CivilizationTests(unittest.TestCase):
    def test_expanded_vocabulary(self):
        a=audit()
        self.assertEqual(a["new_candidates"],64)
        self.assertEqual(a["prior_candidates"],58)
        self.assertEqual(a["total_candidates"],122)
        self.assertEqual(a["target_concepts"],64)
        self.assertEqual(len(a["domains"]),8)
        self.assertEqual(a["issues"],[])
        self.assertFalse(a["owner_adopted"])
        self.assertGreater(a["canonical_pair_compounds_screened"],70000)

    def test_review_queue_is_not_adoption(self):
        a=review()
        self.assertEqual(a["count"],58)
        self.assertEqual(sum(a["recommendations"].values()),58)
        self.assertTrue(all(x["decision"] is None and not x["owner_adopted"] for x in a["records"]))
        self.assertFalse(a["release_ready"])
        path=ROOT/"governance/proposals/l16-v1.2-candidate-decisions.jsonl"
        rows=[json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
        self.assertEqual(len(rows),122)
        self.assertEqual(len({x["id"] for x in rows}),122)
        self.assertTrue(all(x["decision"] is None and not x["owner_adopted"] for x in rows))
        self.assertEqual({x["id"]:x["recommendation"] for x in rows if x["recommendation"]!="new_proposal"},
                         {x["id"]:x["recommendation"] for x in a["records"]})
        self.assertEqual(sum(x["recommendation"]=="new_proposal" for x in rows),64)

    def test_inventory_and_provenance(self):
        a=inventory_report()
        self.assertEqual(a["nominal_heads"],519)
        self.assertEqual(a["qualities"],74)
        self.assertEqual(a["registered_verbs"],105)
        self.assertGreater(a["framed_predicates"],60)
        self.assertFalse(a["owner_adopted"])
        self.assertFalse(lookup("arüva","1.1.0"))
        self.assertEqual(inspect("arüva")["nominal"][0]["source"],"experimental_candidate")
        self.assertEqual(inspect("lem")["nominal"][0]["source"],"working_standard")

    def test_productive_noun_phrase(self):
        p=report("Mei da liren Sai ri döy des davi neyi yüseni tüvanan.")["tree"]
        o=p["object"]
        self.assertEqual(o["possessor"]["head"],"sai")
        self.assertEqual(o["quantity"],{"kind":"exact","count":"12"})
        self.assertEqual(o["qualities"],["neyi","yüseni"])
        self.assertEqual(o["head"],"tüvan")
        self.assertEqual(p["object_role"],"Stimulus")

    def test_relative_scope(self):
        a=report("Mei da sileven tüvanan rö [ Sai da yelaren ñin ].")["tree"]
        r=a["object"]["relative"]
        self.assertEqual(r["object"],{"kind":"gap","case":"object"})
        self.assertEqual(r["subject"]["head"],"sai")
        a=report("Mei da liren leran rö [ ñi da yelaren tüvanan ].")["tree"]
        self.assertEqual(a["object"]["relative"]["subject"],{"kind":"gap","case":"plain"})

    def test_direct_and_indirect_speech(self):
        r=report('Eli da vesen: "İnsan × AI — Alei!"')
        self.assertEqual(r["tree"]["literal"],"İnsan × AI — Alei!")
        self.assertFalse(r["truth_verified"])
        self.assertEqual(report(r["normalized_alei"])["tree"],r["tree"])
        r=report("Eli da vesen ke [ Mei ne aydemen rümalan ].")
        self.assertTrue(r["tree"]["complement"]["negated"])
        self.assertFalse(r["consent_verified"])
        self.assertFalse(r["execution_authorized"])

    def test_question_forms(self):
        for t in ("Keli da pürelen?","Sai naelen mivan?","Sai vena?",
                  "Sai da sileven vera tüvanan?","Sai va avelen orai?",
                  "Sai va avelen vena ta?"):
            with self.subTest(t=t):
                self.assertEqual(report(t)["speech_act"],"content_question")
        self.assertEqual(report("Sai va avelen le?")["speech_act"],"polar_question")

    def test_recursive_scope_and_roundtrip(self):
        cases=[
            "Şe [ Sai ne yelen ke [ yenilen ardıman ] ] [ Mei va miraven sain ].",
            "[ Mei da sileven miselan ] lia [ [ Sai ne da yelaren miselan ] ya [ Eli da yelaren miselan ] ].",
            "Mei naelen ke [ Sai sileven bey teli tüvanan ].",
            "Mei hüy davi ardıman va yenilen.",
            "Mei ri samel ri lem da noreli.",
            "Mei da sileven tüvanan rö [ Sai da yelaren ñin ].",
        ]
        for t in cases:
            with self.subTest(t=t):
                r=report(t); rr=report(r["normalized_alei"])
                self.assertEqual(r["tree"],rr["tree"])
                self.assertEqual(r["normalized_alei"],rr["normalized_alei"])

    def test_transparent_semantic_np(self):
        r=report("Mei liren meyar-li-reş-ze-seliman.")
        o=r["tree"]["object"]
        self.assertEqual(o["head"],"meyar-li-reş-ze-selim")
        self.assertFalse(o["description"]["exact_identity_known"])
        self.assertEqual(o["description"]["relations"][0]["relation"],"typical_color")
        self.assertFalse(report("Len-pe-belem da rima lo.")["tree"]["subject"]["description"]["exact_identity_known"])

    def test_explicit_multiple_adjuncts(self):
        r=report("Mei va avelen yarem ta Sai ve.")
        self.assertEqual([a["relation"] for a in r["tree"]["adjuncts"]],["ta","ve"])
        self.assertEqual(r["tree"]["adjuncts"][1]["np"]["head"],"sai")

    def test_information_and_action_separation(self):
        r=report("Veyrim zui pada növi lume zui: Eli da vimelen.")
        self.assertEqual(r["information_annotation"]["probability"],"0.750")
        self.assertFalse(r["source_verified"])
        self.assertFalse(report("Şira, davelen nemin Mei ta!")["execution_authorized"])

    def test_reject_invalid_scope_and_frames(self):
        for t in ("Mei da va liren sain.","Mei da liren ñin.",
                  "Mei da sileven tüvanan rö [ Sai da yelaren tüvanan ].",
                  "Mei da sileven tüvanan rö [ ñi da yelaren ñin ].",
                  "Sai naelen mivan le?","Sai da avelen?",
                  "Mei şevrimen tüvanan.","Mei ne yelen ke [ şevrimen tüvanan ].",
                  "Mei liren meyar-li-hokaran.","Mei da sileven gö zui tüvanan.",
                  "Mei da vesen ke [ Sai avelen.","Mei liren sain: \"Alei!\"",
                  "Veyrim davi: Eli da vimelen.","Mei liren sain. extra"):
            with self.subTest(t=t),self.assertRaises(ValueError):
                report(t)

    def test_all_new_compositions(self):
        r=check_corpus()
        self.assertEqual(r["count"],143)
        self.assertEqual(r["lexical_contexts"],64)
        self.assertEqual(r["failures"],[],r["failures"])
        self.assertEqual(r["structurally_recognized"],143)

    def test_combined_corpus(self):
        a=dataset()
        self.assertEqual(a["count"],377)
        self.assertLess(a["distinct_surface_keys"],a["count"])
        self.assertTrue(a["duplicate_surface_groups"])
        self.assertFalse(a["training_ready"])
        self.assertTrue(all(not x["blind_evaluation_eligible"] for x in a["records"]))
        self.assertEqual(a["jsonl_sha256"],dataset()["jsonl_sha256"])

    def test_cli(self):
        for args in (["l16-message","Mei da vesen ke [ Sai avelen ]."],
                     ["l16-lookup","arüva"],["l16-inventory"]):
            p=subprocess.run([sys.executable,"-m","alei_language.cli",*args],capture_output=True,text=True)
            self.assertEqual(p.returncode,0,p.stderr)
            self.assertFalse(json.loads(p.stdout)["owner_adopted"])

if __name__=="__main__":
    unittest.main()
