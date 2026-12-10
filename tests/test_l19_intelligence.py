import json,tempfile,unittest
from pathlib import Path
from alei_language import l19_bench as b,l19_transmission as t,l19_data as d,l19_language as l,l19_tokenizer as tok

class IntelligenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=b.cases()
        cls.prepared=d.prepare()
    def test_public_benchmark(self):
        self.assertEqual(len(self.rows),62)
        self.assertEqual(len({r["category"] for r in self.rows}),6)
        a=b.baseline(self.rows)
        self.assertEqual(a["totals"]["exact"],62,[x for x in a["details"] if not x["exact"]])
        self.assertEqual(a["totals"]["false_specificity"],0)
        self.assertEqual(a["external_model_calls"],0)
        self.assertFalse(a["independence_verified"])
    def test_packet_separation(self):
        p=b.packet(self.rows)
        self.assertEqual(p["case_count"],62)
        for x in p["tasks"]:
            self.assertEqual(set(x),{"id","input_mode","text","requested_fields"})
        self.assertNotIn("gold",json.dumps(p))
        self.assertEqual(b.packet(self.rows,"tr")["case_count"],42)
        self.assertEqual(b.packet(self.rows,"en")["case_count"],42)
    def test_reference_and_paired_channels(self):
        self.assertEqual(b.packet(self.rows,"alei",paired_only=True)["case_count"],42)
        p=b.reference_packet()
        self.assertEqual(len(p["dictionary"]),884)
        self.assertEqual(p["language_version"],"1.1.0")
        self.assertEqual(len(p["reference_sha256"]),64)
        self.assertNotIn("gold",p)
        self.assertTrue(all("bench/" not in x["path"] for x in p["documents"]))
        a=b.compare_channels(self.rows,{"alei":[],"tr":[],"en":[]})
        self.assertEqual(len(a["case_ids"]),42)
        self.assertTrue(all(v["totals"]["cases"]==42 for v in a["results"].values()))
    def test_byte_bpe_roundtrip(self):
        texts=["Mayena!","Mei saelen sain.","İl hae lüra da falen vau.","Mei saelen sain."]
        rules=tok.train(texts,280)
        self.assertEqual(rules,tok.train(texts,280))
        for text in texts+["ñŋ İI 😀", ""]:
            self.assertEqual(tok.decode(tok.encode(text,rules),rules),text)
        with self.assertRaises(ValueError):tok.decode([9999],rules)
        with self.assertRaises(ValueError):tok.train(texts,255)
    def test_tokenizer_experiment(self):
        a=tok.experiment(self.prepared,512)
        self.assertEqual(a["aligned_train_records_per_language"],193)
        self.assertEqual(a["aligned_validation_records_per_language"],47)
        self.assertFalse(set(a["train_ids"])&set(a["validation_ids"]))
        self.assertEqual(a["separate"]["alei"]["tokens"],271)
        self.assertTrue(all(x["lossless_roundtrip"] and x["actual_vocab_size"]<=512 for x in a["separate"].values()))
        self.assertFalse(a["neural_model_trained"])
    def test_missing_and_calibration(self):
        row=self.rows[0]
        result=b.score(self.rows,[{"id":row["id"],"fields":row["gold"],"confidence":0.9}])
        self.assertEqual(result["totals"]["exact"],1)
        self.assertEqual(result["totals"]["submitted"],1)
        self.assertAlmostEqual(result["calibration"]["brier"],0.01)
        with self.assertRaises(ValueError):b.score(self.rows,[{"id":row["id"],"fields":{},"confidence":True}])
        with self.assertRaises(ValueError):b.score(self.rows,[{"id":row["id"],"fields":{}},{"id":row["id"],"fields":{}}])
        unknown=next(r for r in self.rows if "unknown" in r["gold"].values())
        k=next(k for k,v in unknown["gold"].items() if v=="unknown")
        result=b.score([unknown],[{"id":unknown["id"],"fields":{k:"invented"}}])
        self.assertEqual(result["totals"]["false_specificity"],1)
    def test_custodian(self):
        with self.assertRaises(ValueError):b.cases(b.PATH,external=True)
        row={**self.rows[0],"partition":"custodian_supplied","custodian":"example declaration"}
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"private.jsonl";p.write_text(json.dumps(row)+"\n")
            x=b.cases(p,external=True)
            self.assertEqual(len(x),1)
            self.assertFalse(b.packet(x)["independence_verified"])
            with self.assertRaises(ValueError):b.cases(p)
    def test_transmission(self):
        cohort=t.encoder_packet(self.rows)["tasks"];self.assertEqual(len(cohort),42)
        first=self.rows[0]
        output=[{"id":first["id"],"text":first["alei"]}]
        packet=t.decoder_packet(self.rows,output)
        self.assertEqual(packet["encoder_missing_or_abstained"],41)
        self.assertEqual(len(packet["tasks"]),1)
        self.assertNotIn("Annemi",json.dumps(packet))
        full=[{"id":first["id"],"fields":first["gold"]}]
        result=t.transmission_score(self.rows,output,full,full)
        self.assertEqual(result["end_to_end"]["totals"]["exact"],1)
        self.assertEqual(result["decoder_retained_field_recall"],1)
        self.assertFalse(result["adjudication_verified"])
        with self.assertRaises(ValueError):t.transmission_score(self.rows,output,[{"id":self.rows[1]["id"],"fields":{}}])
    def test_surface_cost(self):
        a=b.costs(self.rows)
        self.assertEqual(a["case_count"],42)
        self.assertIsNone(a["tokenizer"])
        self.assertFalse(a["semantic_equivalence_verified"])
        self.assertFalse(a["typed_json_comparable"])
        self.assertGreater(a["totals"]["alei"]["utf8_bytes"],0)
    def test_robustness(self):
        a=l.robustness(self.rows)
        for name,x in a["results"].items():
            self.assertEqual(x["cases"],37)
            self.assertEqual(x["expected_behavior"],37,(name,x["failures"]))
    def test_scope_and_custodian_overlap(self):
        a=l.scope_cost(self.rows)
        self.assertEqual(a["count"],16)
        self.assertTrue(a["full_ast_roundtrip_verified"])
        self.assertEqual(a["totals"]["written"]["utf8_bytes"],617)
        self.assertEqual(a["totals"]["audible_marker_text"]["utf8_bytes"],721)
        p=d.custodian_overlap([self.rows[0]])
        self.assertEqual(p["overlap_count"],1)
        self.assertFalse(p["private_text_included"])
        self.assertFalse(p["independence_verified"])
        self.assertNotIn(self.rows[0]["alei"],json.dumps(p,ensure_ascii=False))
    def test_data_gates(self):
        p=self.prepared
        self.assertEqual(p["count"],1047)
        self.assertEqual(sum(p["counts"].values()),1047)
        self.assertGreater(p["counts"]["benchmark_overlap_quarantine"],0)
        self.assertGreater(p["counts"]["development_train"],0)
        self.assertGreater(p["counts"]["development_validation"],0)
        self.assertFalse(p["training_ready"])
        tr=p["splits"]["development_train"];va=p["splits"]["development_validation"]
        self.assertFalse({x["component"] for x in tr}&{x["component"] for x in va})
        self.assertFalse({k for r in tr for k in d.text_keys(r)}&{k for r in va for k in d.text_keys(r)})
        self.assertTrue(all(x["source_provenance"]!="controlled_template" for x in tr+va))
        self.assertEqual(p["split_sha256"],d.prepare()["split_sha256"])
    def test_retrieval_and_construct(self):
        self.assertEqual(d.retrieve("Unrecorded sentence xyz.")["status"],"unsupported")
        self.assertFalse(d.retrieve("Annemi gördüm.")["free_form_translation"])
        spec={"subject":"mei","predicate":"berlenen","object":"peral","tense":"future","aspect":"unmarked","negated":False,"order":"SVO","speech_act":"assertion"}
        a=l.construct(spec)
        self.assertEqual(a["alei"],"mei va berlenen peralan.")
        self.assertEqual(a["contract"],spec)
        self.assertFalse(a["execution_authorized"])
        self.assertEqual(l.construct({**spec,"order":"SOV"})["alei"],"mei peralan va berlenen.")
        with self.assertRaises(ValueError):l.construct({**spec,"predicate":"xqz"})
        with self.assertRaises(ValueError):l.construct({**spec,"object":None})
if __name__=="__main__":unittest.main()
