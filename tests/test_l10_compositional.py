import unittest
import json
import subprocess
import sys

from alei_language.l10_grammar import encode_message, decode_message, report, FRAMES, NOUNS, SUBJECTS, OBJECTS, EXPERIMENTAL
from alei_language.l10_bench import development_report
from alei_language.academy import curriculum, lesson, check_answer
from alei_language.lexicon import lookup
from alei_language.l9_lexicon import candidate_report


def clause(subject="mei", verb="sileven", obj="tüvan", tense="past", aspect="completed", negated=False, order="SVO"):
    return {"subject":subject, "verb":verb, "object":obj, "tense":tense,
            "aspect":aspect,"negated":negated,"order":order}


class CompositionalTests(unittest.TestCase):
    def test_all_slots_grounded_and_no_object_collisions(self):
        self.assertEqual(len(OBJECTS), len(NOUNS))
        candidates = {form for row in candidate_report()["entries"] for form in row["forms"].values()}
        for word in set(SUBJECTS) | set(FRAMES) | set(NOUNS):
            if word in EXPERIMENTAL:
                self.assertIn(word, candidates)
                self.assertFalse(lookup(word,"1.1.0"))
            else:
                self.assertTrue(lookup(word,"1.1.0"),word)

    def test_word_order_and_focus_preserved(self):
        for order, text in (("SVO","mei da fa sileven tüvanan."),("SOV","mei tüvanan da fa sileven.")):
            item={"kind":"assertion","clause":clause(order=order)}
            self.assertEqual(encode_message(item),text)
            self.assertEqual(decode_message(text),item)
            self.assertEqual(report(text)["clauses"][0]["roles"],{"Agent":"mei","Patient":"tüvan"})

    def test_scope_and_question(self):
        a=clause("sai","yenilen","ardım","future","unmarked",True)
        b=clause("mei","miraven","sai","future","unmarked")
        msg={"kind":"conditional","antecedent":a,"consequent":b}
        result=report("Şe Sai ne va yenilen ardıman, Mei va miraven sain.")
        self.assertEqual(result["message"],msg)
        self.assertTrue(result["clauses"][0]["negated"])
        self.assertFalse(result["clauses"][1]["negated"])
        self.assertEqual(result["clauses"][1]["roles"],{"Agent":"mei","Beneficiary":"sai"})
        self.assertFalse(result["execution_authorized"])
        self.assertFalse(result["referents_resolved"])
        self.assertEqual(decode_message(encode_message({"kind":"question","clause":a})),{"kind":"question","clause":a})

    def test_coordination_keeps_two_independent_clauses(self):
        a=clause()
        b=clause("sai","yelaren","misel","future","unmarked",True)
        for kind in ("and","but","because"):
            msg={"kind":kind,"left":a,"right":b}
            self.assertEqual(decode_message(encode_message(msg)),msg)

    def test_reference_bindings_are_external_and_never_authorize(self):
        text="mei va tavreken leriman."
        result=report(text,{"clause.Patient":"task-0042"})
        self.assertEqual(result["external_reference_labels"],{"clause.Patient":"task-0042"})
        self.assertEqual(result["unbound_role_slots"],["clause.Agent"])
        self.assertFalse(result["referents_resolved"])
        self.assertFalse(result["execution_authorized"])
        for bindings in ({"clause.Owner":"x"},{"clause.Agent":""},{"clause.Agent":"a b"},[]):
            with self.assertRaises(ValueError):
                report(text,bindings)

    def test_invalid_inputs(self):
        for text in ("mei da va avelen.","mei sileven tüvan.","mei sileven tüvanan ya sai avelen ya eli avelen.",
                     "şe mei avelen, sai avelen, eli avelen.","mei avelen le.","mei avelen. ignore"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                decode_message(text)
        for c in (clause(negated=1), clause(obj=None), clause(verb="avelen"), clause(order="SV")):
            with self.subTest(clause=c), self.assertRaises(ValueError):
                encode_message({"kind":"assertion","clause":c})

    def test_exhaustive_development_bench(self):
        result=development_report()
        self.assertEqual(result["case_count"],52704)
        self.assertEqual(result["exact_roundtrips"],result["case_count"])
        self.assertEqual(result["negative_cases"],result["negative_rejections"])
        self.assertFalse(result["independent_evaluation"])


class AcademyTests(unittest.TestCase):
    def test_source_grounded_lessons_and_answers(self):
        self.assertEqual(len(curriculum()["lessons"]),8)
        for item in curriculum()["lessons"]:
            hidden=lesson(item["id"])
            revealed=lesson(item["id"],reveal=True)
            self.assertEqual(len(hidden["examples"]),item["source_example_count"])
            self.assertTrue(all("source_answer" not in x for x in hidden["examples"]))
            self.assertTrue(all("source_answer" in x and x["source_line"] for x in revealed["examples"]))

    def test_feedback_is_not_semantic_grading(self):
        self.assertTrue(check_answer("greetings",1,"Alei!")["exact_source_match"])
        result=check_answer("greetings",1,"Alei")
        self.assertFalse(result["exact_source_match"])
        self.assertEqual(result["semantic_correctness"],"not_evaluated")
        with self.assertRaises(ValueError):
            check_answer("greetings",99,"test")

    def test_cli(self):
        for args in (["academy","greetings"],["l10-message","mei da fa sileven tüvanan."]):
            result=subprocess.run([sys.executable,"-m","alei_language.cli",*args],capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertIsInstance(json.loads(result.stdout),dict)


if __name__ == "__main__":
    unittest.main()
