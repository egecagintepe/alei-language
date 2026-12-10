import json
import subprocess
import sys
import unittest

from alei_language.bench import load_cases, packet, score


class BenchTests(unittest.TestCase):
    def setUp(self):
        self.rows=load_cases()

    def test_packet_does_not_include_answers(self):
        p=packet()
        self.assertEqual(p["case_count"],24)
        self.assertFalse(p["independent_evaluation"])
        self.assertEqual(len(p["source_sha256"]),64)
        for task,row in zip(p["tasks"],self.rows):
            self.assertEqual(set(task),{"id","category","profile","alei","requested_fields"})
            self.assertEqual(task["requested_fields"],sorted(row["gold"]))
            self.assertNotIn("reference_tr",task)
            self.assertNotIn("gold",task)

    def test_reference_replay_scores_perfect_but_is_not_empirical(self):
        responses=[{"id":r["id"],"fields":r["gold"],"confidence":1} for r in self.rows]
        result=score(responses)
        for k in ("field_recall","field_precision","exact_case_rate","unknown_preservation_rate"):
            self.assertEqual(result["totals"][k],1)
        self.assertEqual(result["calibration"]["brier"],0)
        self.assertEqual(result["calibration"]["ece"],0)
        self.assertFalse(result["independent_evaluation"])

    def test_missing_answers_not_counted_as_correct(self):
        result=score([])
        self.assertEqual(result["totals"]["responses"],0)
        self.assertEqual(result["totals"]["field_recall"],0)
        self.assertIsNone(result["totals"]["field_precision"])
        self.assertIsNone(result["calibration"]["ece"])
        self.assertEqual(result["totals"]["missing_fields"],result["totals"]["expected_fields"])

    def test_wrong_omitted_and_extra_fields_are_separate(self):
        row=next(r for r in self.rows if r["id"]=="B13")
        fields=dict(row["gold"])
        fields["exact_identity"]="apple"
        del fields["typical_color"]
        fields["invented_fact"]="sweet"
        result=score([{"id":row["id"],"fields":fields,"confidence":1}])
        detail=next(c for c in result["cases"] if c["id"]==row["id"])
        self.assertEqual(detail["wrong"],["exact_identity"])
        self.assertEqual(detail["missing"],["typical_color"])
        self.assertEqual(detail["extra"],["invented_fact"])
        self.assertEqual(result["totals"]["false_specificity"],1)
        self.assertEqual(result["calibration"]["brier"],1)
        self.assertEqual(result["calibration"]["ece"],1)

    def test_identifier_leading_zeros_and_decimal_scale_are_preserved(self):
        for i,k,v in (("B20","decimal_exact","1.5"),("B23","error_id","404")):
            row=next(r for r in self.rows if r["id"]==i)
            fields=dict(row["gold"]); fields[k]=v
            result=score([{"id":i,"fields":fields}])
            self.assertIn(k,next(c for c in result["cases"] if c["id"]==i)["wrong"])

    def test_bad_input_is_rejected(self):
        row={"id":"B01","fields":{}}
        for response in ([row,row],[{"id":"bogus","fields":{}}],
                         [{"id":"B01","fields":{"actor":1}}],
                         [{"id":"B01","fields":{},"confidence":True}],
                         [{"id":"B01","fields":{},"confidence":float("nan")}],
                         [{"id":"B01","fields":{},"confidence":1.1}],
                         [{"id":"B01","fields":{},"extra":1}],{}):
            with self.subTest(response=response),self.assertRaises(ValueError):
                score(response)

    def test_category_counts_and_totals(self):
        result=score([])
        self.assertEqual(sum(c["cases"] for c in result["categories"].values()),24)
        self.assertEqual(sum(c["expected_fields"] for c in result["categories"].values()),result["totals"]["expected_fields"])

    def test_cli_packet(self):
        result=subprocess.run([sys.executable,"-m","alei_language.cli","bench-packet"],
                              capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertEqual(json.loads(result.stdout),packet())


if __name__ == "__main__":
    unittest.main()
