"""Read-only, provenance-preserving overview of Alei's 101 v1.0 examples.

This module reports *existing* assistant-authored annotations. It does not
certify linguistic validity, translations, or independent human evaluation.
It never writes to source files or adopts a proposal.
"""
from collections import Counter
from pathlib import Path
import json

from .lexicon import ROOT


def _read_nonempty(path: Path):
    return [line.strip() for line in path.read_text(encoding="utf-8-sig").splitlines()
            if line.strip()]


def read_reviewed_examples():
    """Return individual source-backed records with their original review labels.

    The TSV files are positional annotations of the pinned source snapshot.
    Fail closed if their counts or the source numbering no longer agree.
    """
    corpus = [json.loads(line) for line in _read_nonempty(ROOT / "data/example-sentences.jsonl")]
    reviews = _read_nonempty(ROOT / "audits/sentence-review.tsv")
    roles = _read_nonempty(ROOT / "audits/sentence-roles.tsv")
    if len(corpus) != 101 or len(reviews) != len(corpus) or len(roles) != len(corpus):
        raise ValueError("The pinned 101-example corpus and positional audits are out of sync.")
    if [r["number"] for r in corpus] != list(range(1, len(corpus) + 1)):
        raise ValueError("Source example numbering has changed; positional reviews cannot be trusted.")
    if len({r["id"] for r in corpus}) != len(corpus):
        raise ValueError("Duplicate source identifiers; review aborted.")

    result = []
    for item, review, role in zip(corpus, reviews, roles):
        labels = review.split("|", 2)
        if len(labels) != 3 or not all(labels[:2]):
            raise ValueError(f"Malformed review annotation for example {item['number']}.")
        result.append({
            "number": item["number"],
            "source_id": item["id"],
            "source_line": item["provenance"]["line"],
            "source_section": item["provenance"]["section"],
            "text": item["canonical_spelling"],
            "source_gloss_tr": item["gloss_tr"],
            "linguistic_review_status": labels[0],
            "translation_review_status": labels[1],
            "assistant_review_note": labels[2],
            "positional_role_annotation": role,
            "review_authority": "assistant_annotation_only",
            "independent_human_verified": False,
            "canonical_status": item["status"],
        })
    return result


def corpus_review_report(number=None):
    """Summarize recorded annotations, optionally selecting one source example."""
    cases = read_reviewed_examples()
    if number is not None:
        if not isinstance(number, int) or isinstance(number, bool) or not 1 <= number <= len(cases):
            raise ValueError(f"Example number must be between 1 and {len(cases)}.")
        cases = [cases[number - 1]]
    return {
        "method": "positional assistant annotations of pinned v1.0 corpus",
        "independent_evaluation": False,
        "grammar_certification": False,
        "total_examples": len(cases),
        "linguistic_review_counts": dict(sorted(Counter(
            c["linguistic_review_status"] for c in cases).items())),
        "translation_review_counts": dict(sorted(Counter(
            c["translation_review_status"] for c in cases).items())),
        "examples": cases,
    }
