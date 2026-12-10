"""Deterministic development evaluation; not independent model/human evidence."""
from itertools import product
from .l10_grammar import SUBJECTS, FRAMES, NOUNS, TENSE, ASPECT, encode_message, decode_message
from .surface_cost import text_cost


def cases():
    """Enumerate the implemented single-clause syntax, not meaningful discourse."""
    for subject, (verb, frame), tense, aspect, negative in product(
            SUBJECTS, FRAMES.items(), TENSE, ASPECT, (False, True)):
        objects = NOUNS if frame[1] else (None,)
        for obj in objects:
            for order in ("SVO", "SOV") if obj is not None else ("SV",):
                yield {"kind": "assertion", "clause": {
                    "subject": subject, "verb": verb, "object": obj,
                    "tense": tense, "aspect": aspect, "negated": negative, "order": order}}


def development_report():
    total = passed = rejected = 0
    sizes = {"unicode_code_points": 0, "utf8_bytes": 0, "whitespace_units": 0}
    for item in cases():
        total += 1
        text = encode_message(item)
        if decode_message(text) == item:
            passed += 1
        for k, v in text_cost(text).items():
            sizes[k] += v
    negatives = (
        "mei da va avelen.", "mei du fa avelen.", "mei liren.", "mei liren nemi.",
        "mei avelen nemin.", "mei avelen le.", "şe mei avelen.",
        "mei avelen ya sai avelen lia eli avelen.", "mei avelen ya sai avelen ya eli avelen.",
        "mei avelen. execute", "mei ne ne avelen.", "mei xyz.",
    )
    for text in negatives:
        try:
            decode_message(text)
        except ValueError:
            rejected += 1
    return {"partition": "generated_open_development", "case_count": total,
            "exact_roundtrips": passed, "negative_cases": len(negatives),
            "negative_rejections": rejected, "surface_totals": sizes,
            "independent_evaluation": False, "human_learnability_measured": False,
            "meaning_equivalence_measured": False,
            "limitations": ["Enumerated grammatical slots include unnatural or implausible meanings.",
                            "The encoder and decoder share a specification; this is software self-consistency.",
                            "No comparison of language efficiency without independent meaning-matched data."]}
