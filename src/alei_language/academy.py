"""Source-backed beginner lessons plus explicit experimental laboratory.

A lesson is not a validated proficiency level. Answer checks compare source
strings only; different valid translations may exist.
"""
from .corpus_review import read_reviewed_examples
from .lexicon import normalize

LESSONS = {
    "greetings": ("Selamlaşma ve temel durum", [1, 4, 5, 6, 7, 8, 9]),
    "feelings": ("Duygular ve ilişkiler", [11, 12, 13, 14, 15, 17, 18, 19]),
    "time": ("Zaman ve görünüş", [16, 20, 21, 22, 23, 28, 50, 51, 52]),
    "needs": ("İhtiyaçlar ve istekler", [30, 31, 32, 33, 34, 35, 37, 38]),
    "place": ("Konum ve hareket", [24, 25, 26, 27, 29, 40, 41, 45, 47]),
    "messages": ("Mesajlar ve öğrenme", [53, 54, 56, 57, 58, 59, 79, 80, 82, 83]),
    "questions": ("Sorular ve koşullar", [85, 86, 87, 88, 89, 90, 91, 92, 93]),
    "numbers": ("Miktar ve karşılaştırma", [44, 94, 95, 96, 97, 99]),
}


def curriculum():
    return {"language_version": "1.0", "independently_validated": False,
            "lessons": [{"id": key, "title_tr": title, "source_example_count": len(numbers)}
                        for key, (title, numbers) in LESSONS.items()]}


def lesson(lesson_id, direction="tr-to-alei", reveal=False):
    if lesson_id not in LESSONS or direction not in ("tr-to-alei", "alei-to-tr"):
        raise ValueError("Unknown lesson or direction.")
    title, numbers = LESSONS[lesson_id]
    by_number = {row["number"]: row for row in read_reviewed_examples()}
    examples = []
    for n in numbers:
        row = by_number[n]
        alei, tr = row["text"], row["source_gloss_tr"]
        item = {"number": n, "source_id": row["source_id"], "source_line": row["source_line"],
                "review_status": row["linguistic_review_status"],
                "translation_review_status": row["translation_review_status"],
                "prompt": tr if direction == "tr-to-alei" else alei}
        if reveal:
            item["source_answer"] = alei if direction == "tr-to-alei" else tr
            item["assistant_review_note"] = row["assistant_review_note"]
        examples.append(item)
    return {"lesson": lesson_id, "title_tr": title, "language_version": "1.0",
            "direction": direction, "answers_revealed": reveal, "examples": examples,
            "independently_validated": False, "graded_or_certified": False}


def check_answer(lesson_id, number, answer, direction="tr-to-alei"):
    if not isinstance(answer, str):
        raise ValueError("Expected text answer.")
    data = lesson(lesson_id, direction, reveal=True)
    item = next((x for x in data["examples"] if x["number"] == number), None)
    if item is None:
        raise ValueError("Example does not belong to this lesson.")
    def clean(s):
        return " ".join(normalize(s).split())
    match = clean(answer) == clean(item["source_answer"])
    return {"exact_source_match": match, "source_answer": item["source_answer"],
            "source_id": item["source_id"], "semantic_correctness": "not_evaluated",
            "feedback_tr": "Kaynak biçimle eşleşti." if match else
            "Kaynak biçimden farklı; başka doğru çeviriler olabilir.",
            "graded_or_certified": False}
