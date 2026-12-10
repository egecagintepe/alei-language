import unittest
import json
import subprocess
import sys
from alei_language.l12_lexicon import audit
from alei_language.lexicon import lookup
from alei_language.l12_grammar import (
    encode_np, decode_np, encode, decode, report, NOUNS, QUALITIES, VERBS, EXPERIMENTAL
)
from alei_language.l9_lexicon import candidate_report


def np(head, possessor=None, quality=None, count=None, plural=False):
    return dict(head=head,possessor=possessor,quality=quality,count=count,plural=plural)


class L12Tests(unittest.TestCase):
    def test_candidate_isolation(self):
        result=audit()
        self.assertEqual(result["count"],12)
        self.assertEqual(result["issues"],[])
        self.assertFalse(result["owner_adopted"])
        for row in result["entries"]:
            for form in row["forms"].values():
                self.assertEqual(lookup(form,"1.1.0"),[])

    def test_vocabulary_grounding(self):
        forms={form for row in audit()["entries"]+candidate_report()["entries"] for form in row["forms"].values()}
        for word in NOUNS | QUALITIES | set(VERBS):
            if word in EXPERIMENTAL: self.assertIn(word,forms,word)
            else: self.assertTrue(lookup(word,"1.1.0"),word)

    def test_noun_phrase_reversible(self):
        examples=[
            (np("lem","sai"),"object","sai ri leman"),
            (np("tüvan",quality="neyi",count=2),"object","davi neyi tüvanan"),
            (np("tüvan","mei",count=2,plural=True),"object","mei ri davi tüvannan"),
            (np("meyar",quality="reşi"),"plain","reşi meyar"),
        ]
        for value,case,expected in examples:
            self.assertEqual(encode_np(value,case),expected)
            self.assertEqual(decode_np(expected,case),value)

    def test_noun_head_roundtrips(self):
        for head in NOUNS:
            for many in (False,True):
                for case in ("plain","object"):
                    value=np(head,possessor="sai",quality="neyi",count=2,plural=many)
                    self.assertEqual(decode_np(encode_np(value,case),case),value)

    def test_possession_and_object(self):
        result=report("Mei va liren Sai ri leman.")
        self.assertEqual(result["message"]["clause"]["object"],np("lem","sai"))
        self.assertFalse(result["referents_resolved"])

    def test_nested_complements_preserve_missing_subject(self):
        text="Mei naelen ke Sai yelen ke sileven davi neyi tüvanan."
        result=report(text)
        inner=result["message"]["clause"]["complement"]
        self.assertEqual(inner["subject"],"sai")
        self.assertIsNone(inner["complement"]["subject"])
        self.assertEqual(result["unexpressed_arguments"],["clause.complement.complement.subject"])
        self.assertEqual(encode(result["message"]),text.lower())

    def test_negation_scope(self):
        a=report("Mei ne yelen ke sevaren.")
        self.assertTrue(a["message"]["clause"]["negated"])
        self.assertFalse(a["message"]["clause"]["complement"]["negated"])
        self.assertIn("clause.complement.object",a["unexpressed_arguments"])

    def test_adjunct(self):
        for text,relation in (
            ("Mei va avelen lem ta.","ta"),
            ("Mei da liren şevanan nasel lo.","lo"),
            ("Mei da avelen Sai ri lem fi.","fi"),
        ):
            result=report(text)
            self.assertEqual(result["message"]["clause"]["adjunct"]["relation"],relation)
            self.assertEqual(encode(result["message"]),text.lower())
        self.assertEqual(report("Mei da liren şevanan nasel lo.")["experimental_words"],["şevan"])

    def test_rejection(self):
        for text in ("Mei da va avelen.","Mei liren tüvan.","Mei avelen tüvanan.",
                     "Mei yelen.","Mei liren ke avelen.","Mei liren sai ri lem.",
                     "Mei naelen ke yelen ke yelen ke yelen ke avelen.",
                     "Mei va avelen lem ta. extra","Mei naelen ke."):
            with self.subTest(text=text),self.assertRaises(ValueError):
                decode(text)

    def test_literary_and_scientific_corpus_and_dataset(self):
        from alei_language.l12_data import texts, dataset_report
        rows=texts()
        self.assertEqual(len(rows),22)
        self.assertEqual({r["domain"] for r in rows},{"literature","science","agent"})
        self.assertTrue(all(decode(r["alei"]) for r in rows))
        result=dataset_report()
        self.assertEqual(result["count"],123)
        self.assertEqual(result["historical_source_count"],101)
        self.assertEqual(result["ai_composition_count"],22)
        self.assertFalse(result["training_ready"])
        self.assertTrue(all(not r["blind_evaluation_eligible"] for r in result["records"]))
        self.assertEqual(result["jsonl_sha256"],dataset_report()["jsonl_sha256"])

    def test_cli(self):
        p=subprocess.run([sys.executable,"-m","alei_language.cli","l12-message","Mei va avelen lem ta."],capture_output=True,text=True)
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertFalse(json.loads(p.stdout)["execution_authorized"])


if __name__=="__main__":
    unittest.main()
