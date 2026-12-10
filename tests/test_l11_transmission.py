import json
import unittest
from alei_language.transmission import encoder_packet, decoder_packet, TRANSMISSION_IDS
from alei_language.bench import load_cases, score
from alei_language.lexicon import ROOT
from alei_language.corpus_review import read_reviewed_examples


class TransmissionTests(unittest.TestCase):
    def test_encoder_has_no_alei_or_gold(self):
        p=encoder_packet()
        self.assertEqual(len(p["tasks"]),17)
        self.assertTrue(all(set(t)=={"id","profile","source_tr"} for t in p["tasks"]))

    def test_decoder_has_only_supplied_text_and_schema(self):
        p=decoder_packet([{"id":"B01","alei":"Mei da liren sain."},{"id":"B02","alei":None}])
        self.assertEqual(p["encoder_case_count"],17)
        self.assertEqual(p["encoder_submitted"],2)
        self.assertEqual(p["encoder_abstained_or_missing"],16)
        self.assertEqual(len(p["tasks"]),1)
        self.assertEqual(set(p["tasks"][0]),{"id","profile","alei","requested_fields"})
        self.assertFalse(p["independent_evaluation"])

    def test_reject_leaky_and_unknown_fields(self):
        for rows in ([{"id":"B01","alei":"test","source_tr":"leak"}],
                     [{"id":"B13","alei":"test"}],
                     [{"id":"B01","alei":""}],
                     [{"id":"B01","alei":1}],
                     [{"id":"B01","alei":None},{"id":"B01","alei":None}]):
            with self.assertRaises(ValueError):
                decoder_packet(rows)

    def test_score_uses_only_transmission_cohort(self):
        rows=[{"id":r["id"],"fields":r["gold"]} for r in load_cases() if r["id"] in TRANSMISSION_IDS]
        result=score(rows,case_ids=TRANSMISSION_IDS)
        self.assertEqual(result["totals"]["cases"],17)
        self.assertEqual(result["totals"]["exact_case_rate"],1)
        self.assertEqual(score([],case_ids=TRANSMISSION_IDS)["totals"]["exact_case_rate"],0)
        with self.assertRaises(ValueError):
            score([{"id":"B13","fields":{}}],case_ids=TRANSMISSION_IDS)

    def test_dialogue_provenance_and_status(self):
        source={r["number"]:r for r in read_reviewed_examples()}
        path=ROOT/"linguistics/corpus/l11-dialogues.jsonl"
        dialogs=[json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
        self.assertEqual({d["audience"] for d in dialogs},{"human","agent"})
        for d in dialogs:
            self.assertEqual(len(d["turns"]),12)
            self.assertFalse(d["independent_review"])
            self.assertFalse(d["owner_adopted"])
            self.assertEqual(d["partition"],"open_development")
            for i,t in enumerate(d["turns"],1):
                self.assertEqual(t["turn"],i)
                self.assertEqual(t["speaker"],"A" if i%2 else "B")
                n=t["source_example_number"]
                if n:
                    self.assertEqual(t["alei"],source[n]["text"])
                    self.assertEqual(t["intent_tr"],source[n]["source_gloss_tr"])
                else:
                    self.assertNotEqual(t["status"],"source_attested")


if __name__ == "__main__":
    unittest.main()
