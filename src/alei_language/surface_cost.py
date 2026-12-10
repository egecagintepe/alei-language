"""Descriptive text size for the paired, open v1.0 source corpus.

Counts are not tokenizer tokens, meaning preservation, or a compression score.
The corpus is already public and cannot be used as a blind evaluation.
"""
from .corpus_review import read_reviewed_examples


def text_cost(text):
    if not isinstance(text, str):
        raise ValueError("Expected text.")
    return {
        "unicode_code_points": len(text),
        "utf8_bytes": len(text.encode("utf-8")),
        "whitespace_units": len(text.split()),
    }


def surface_cost_report():
    rows = read_reviewed_examples()
    measures = ("unicode_code_points", "utf8_bytes", "whitespace_units")
    totals = {language: dict.fromkeys(measures, 0) for language in ("alei", "turkish")}
    examples = []
    for row in rows:
        a, t = text_cost(row["text"]), text_cost(row["source_gloss_tr"])
        for key in measures:
            totals["alei"][key] += a[key]
            totals["turkish"][key] += t[key]
        examples.append({"source_id": row["source_id"], "number": row["number"],
                         "alei": a, "turkish": t})
    return {
        "language_version": "1.0",
        "partition": "open_development",
        "example_count": len(examples),
        "metric_definitions": {
            "unicode_code_points": "Python string length; includes punctuation and spaces",
            "utf8_bytes": "UTF-8 encoded text length",
            "whitespace_units": "Whitespace-separated strings; not linguistic words or LLM tokens",
        },
        "totals": totals,
        "alei_to_turkish_surface_ratios": {
            key: totals["alei"][key] / totals["turkish"][key]
            if totals["turkish"][key] else None for key in measures
        },
        "semantic_equivalence_verified": False,
        "independent_evaluation": False,
        "tokenizer_benchmark": False,
        "examples": examples,
        "limitations": [
            "Paired source glosses may contain explanatory notes or multiple interpretations.",
            "No adjustment for punctuation, gloss format, or meaning differences is performed.",
            "A shorter string does not establish greater information efficiency."
        ],
    }
