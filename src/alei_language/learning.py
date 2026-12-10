"""Reproducible beginner practice from existing, attested Alei v1.0 examples.

This is a source-backed self-study aid, NOT a validated placement exam.
No model-generated vocabulary or unratified L6 grammar is inserted.
"""
from random import Random

from .corpus_review import read_reviewed_examples


def make_practice(count=5, seed=0, direction="alei-to-tr", reveal=False,
                  include_contextual=False):
    """Create source-cited practice questions; answers are opt-in."""
    if not isinstance(count, int) or isinstance(count, bool) or not 1 <= count <= 101:
        raise ValueError("Count must be an integer between 1 and 101.")
    if not isinstance(seed, int) or isinstance(seed, bool):
        raise ValueError("Seed must be an integer.")
    if direction not in ("alei-to-tr", "tr-to-alei"):
        raise ValueError("Direction must be alei-to-tr or tr-to-alei.")

    corpus = read_reviewed_examples()
    if not include_contextual:
        corpus = [row for row in corpus
                  if row["linguistic_review_status"] == "consistent"
                  and row["translation_review_status"] == "accurate"]
    if len(corpus) < count:
        raise ValueError(f"Only {len(corpus)} eligible source examples; requested {count}.")

    samples = Random(seed).sample(corpus, count)
    exercises = []
    for row in samples:
        question = row["text"] if direction == "alei-to-tr" else row["source_gloss_tr"]
        answer = row["source_gloss_tr"] if direction == "alei-to-tr" else row["text"]
        exercise = {
            "exercise_id": f"alei-v1-\u007brow['number']:03d\u007d",
            "source_id": row["source_id"],
            "source_line": row["source_line"],
            "direction": direction,
            "prompt": question,
            "review_label": row["translation_review_status"],
        }
        if reveal:
            exercise["source_answer"] = answer
            exercise["assistant_review_note"] = row["assistant_review_note"]
        exercises.append(exercise)

    return {
        "method": "seeded_source_examples",
        "language_version": "1.0",
        "independent_human_validated": False,
        "graded_or_certified": False,
        "caution": "Answers reflect pinned source glosses, not the only possible natural translation.",
        "seed": seed,
        "count": count,
        "direction": direction,
        "answers_revealed": reveal,
        "exercises": exercises,
    }
