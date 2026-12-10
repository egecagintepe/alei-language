import json,subprocess,sys,unittest
from alei_language.l18_lexicon import candidates,audit,search,pronunciation,message,extension
from alei_language.l18_data import check,dataset,text_rows,lexical_rows,practice_rows
from alei_language.l18_academy import curriculum,lesson,quiz,check as grade
from alei_language.l17_scope import report as older
from alei_language.lexicon import lookup,ROOT
from alei_language.l9_lexicon import proposed_forms

class LivingLanguageTests(unittest.TestCase):
    def test_vocabulary_and_authority(self):
        a=audit()
        self.assertEqual(a["new_proposals"],120)
        self.assertEqual(a["previous_proposals"],122)
        self.assertEqual(a["total_root_inventory"],512)
        self.assertEqual(len(a["domains"]),15)
        self.assertTrue(all(n==8 for n in a["domains"].values()))
        self.assertEqual(a["issues"],[],a["issues"])
        self.assertEqual(a["new_action_frames"],8)
        self.assertEqual(a["dictionary_entries"],884)
        self.assertFalse(a["owner_adopted"])
        for r in candidates():
            self.assertFalse(lookup(r["form"],"1.1.0"))
    def test_dictionary(self):
        for q,lang in (("anne","tr"),("mother","en"),("Mayena","alei")):
            rows=search(q,lang)["results"]
            self.assertTrue(any(x["alei"]=="Mayena" for x in rows))
        self.assertFalse(any(x["authority"]=="proposal" for x in search("anne",include_proposals=False)["results"]))
        self.assertTrue(any(x["authority"]=="working_standard" for x in search("water","en")["results"]))
        self.assertEqual(search("Mayena","alei")["results"][0]["authority"],"proposal")
    def test_pronunciation(self):
        x=pronunciation("Mayena")
        self.assertTrue(x["orthography_valid"])
        self.assertTrue(x["experimental_candidate"])
        self.assertEqual(x["nucleus_count"],3)
        self.assertFalse(x["audio_generated"])
        self.assertTrue(any("issue #11" in s for s in pronunciation("Alei")["warnings"]))
    def test_profile_isolation(self):
        self.assertEqual(message("Mei da liren mayenan.")["tree"]["object"]["head"],"mayena")
        with self.assertRaises(ValueError): older("Mei da liren mayenan.")
        with self.assertRaises(ValueError): message("Mei da liren nonexistent.")
        self.assertEqual(message("Mei da liren mayenan.")["tree"]["object"]["head"],"mayena")
        self.assertEqual(message("Mei da liren tüvanan.")["tree"],older("Mei da liren tüvanan.")["tree"])
    def test_action_frames(self):
        r=message("Mei va berlenen peralan.")["tree"]
        self.assertEqual(r["subject_role"],"Buyer")
        self.assertEqual(r["object_role"],"Goods")
        self.assertEqual(r["object"]["head"],"peral")
        self.assertFalse(message("Mei va berlenen peralan.")["execution_authorized"])
    def test_new_corpus(self):
        a=check()
        self.assertEqual(a["authored_lexical_contexts"],120)
        self.assertEqual(a["authored_living_text_lines"],154)
        self.assertEqual(a["controlled_practice_variants"],360)
        self.assertEqual(a["failures"],[],a["failures"])
        self.assertEqual(a["structurally_recognized"],634)
    def test_export(self):
        a=dataset()
        self.assertEqual(a["count"],1047)
        self.assertEqual(a["new_authored_count"],274)
        self.assertEqual(a["new_template_count"],360)
        self.assertEqual(sum(x["provenance"]=="controlled_template" for x in a["records"]),360)
        self.assertTrue(all(not x["blind_evaluation_eligible"] for x in a["records"]))
        self.assertFalse(a["training_ready"])
        self.assertEqual(a["jsonl_sha256"],dataset()["jsonl_sha256"])
    def test_curriculum(self):
        c=curriculum()
        self.assertEqual(c["lesson_count"],36)
        self.assertEqual(len(set(x["id"] for x in c["lessons"])),36)
        for l in c["lessons"]:
            x=lesson(l["id"])
            self.assertTrue(x["examples"])
            self.assertTrue(all("source_answer" not in i for i in x["examples"]))
        d=lesson("vocab-family","en-to-alei",True)
        self.assertEqual(len(d["practice"]),24)
        self.assertEqual(len(d["vocabulary"]),8)
        item=d["examples"][0]
        self.assertTrue(grade("vocab-family",item["id"],item["source_answer"],"en-to-alei")["exact_reference_match"])
        self.assertEqual(quiz("vocab-family",seed=11),quiz("vocab-family",seed=11))
        self.assertFalse(quiz("vocab-family",seed=11)["answer_key_included"])
        with self.assertRaises(ValueError):lesson("source-greetings","en-to-alei")
    def test_offline_site_snapshot(self):
        x=subprocess.run([sys.executable,str(ROOT/"scripts/build_living_site.py"),"--check"],
                         capture_output=True,text=True)
        self.assertEqual(x.returncode,0,x.stdout+x.stderr)
        page=(ROOT/"docs/site/living.html").read_text(encoding="utf-8")
        self.assertIn('src="living-data.js"',page)
        self.assertNotIn("https://",page)

    def test_cli(self):
        for args in (["l18-message","Mei da liren mayenan."],["l18-dictionary","mother","--language","en"],
                     ["l18-academy"],["l18-lesson","text-story"],["l18-quiz","vocab-family","--seed","3"]):
            x=subprocess.run([sys.executable,"-m","alei_language.cli",*args],capture_output=True,text=True)
            self.assertEqual(x.returncode,0,x.stderr)
            self.assertIsInstance(json.loads(x.stdout),dict)

if __name__=="__main__":
    unittest.main()
