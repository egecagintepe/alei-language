"""Isolated L9 vocabulary research registry; never extends standard lookup."""
from collections import Counter
import json

from .lexicon import ROOT, normalize, records
from .morphology import object_form, plural
from .orthography import VOWELS, validate

OPERATIONS = {"object", "plural", "plural_object", "verb", "quality"}
PATH = ROOT / "linguistics/lexicon/l9-candidates.jsonl"


def distance(a, b):
    """Ordinary Unicode code-point Levenshtein distance, not phonetic distance."""
    a, b = normalize(a), normalize(b)
    previous = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        current = [i]
        for j, y in enumerate(b, 1):
            current.append(min(current[-1] + 1, previous[j] + 1,
                               previous[j - 1] + (x != y)))
        previous = current
    return previous[-1]


def proposed_forms(row):
    base = normalize(row["form"])
    result = {"root": base}
    for op in row["licensed_operations"]:
        if op == "object":
            result[op] = object_form(base)
        elif op == "plural":
            result[op] = plural(base)
        elif op == "plural_object":
            result[op] = object_form(plural(base))
        elif op == "verb":
            suffix = ("v" if len(base) > 1 and all(x in VOWELS for x in base[-2:]) else "") + "en"
            result[op] = base + suffix
        elif op == "quality":
            if base[-1] in VOWELS:
                raise ValueError("Quality derivation outside conservative subset.")
            result[op] = base + "i"
        else:
            raise ValueError("Unknown candidate operation: " + op)
    return result


def candidate_rows():
    return [json.loads(line) for line in PATH.read_text(encoding="utf-8").splitlines()
            if line.strip()]


def candidate_report():
    rows = candidate_rows()
    canonical = {normalize(r["canonical_spelling"]): r["id"]
                 for r in records("1.1.0", include_compatibility=True)}
    older = {normalize(r["candidate_spelling"]) for r in
             (json.loads(line) for line in
              (ROOT / "linguistics/lexicon/proposed-lexemes.jsonl").read_text(encoding="utf-8").splitlines()
              if line.strip())}
    issues, details, seen = [], [], {}
    for field in ("id", "concept"):
        if len({r[field] for r in rows}) != len(rows):
            issues.append("Duplicate " + field)
    for row in rows:
        base = normalize(row["form"])
        if (row["status"] != "experimental_candidate" or row["owner_adopted"] is not False
                or row["base_version"] != "1.1.0"):
            issues.append("Invalid authority metadata: " + row["id"])
        if not set(row["licensed_operations"]) <= OPERATIONS:
            issues.append("Unknown operation: " + row["id"])
        for contrast in row["contrast"]:
            if normalize(contrast) not in canonical and normalize(contrast) not in {
                normalize(r["form"]) for r in rows
            }:
                issues.append("Missing contrast reference: " + contrast)
        forms = proposed_forms(row)
        for op, form in forms.items():
            if validate(form):
                issues.append("Orthography: " + form)
            if form in canonical or form in older:
                issues.append("Exact registry collision: " + form)
            if form in seen:
                issues.append("Candidate-form collision: " + form)
            seen[form] = row["id"]
        neighbors = sorted((distance(base, w), w) for w in set(canonical) | older)
        peers = sorted((distance(base, normalize(other["form"])), other["form"])
                       for other in rows if other["id"] != row["id"])
        details.append({**row, "forms": forms, "nearest_registered": neighbors[:3],
                        "nearest_l9_candidates": peers[:2]})
    return {"count": len(rows), "domains": dict(Counter(r["domain"] for r in rows)),
            "candidate_form_count": len(seen), "issues": issues, "entries": details,
            "owner_adopted": False, "phonetic_validation": False,
            "semantic_validation": False,
            "limitations": ["Exact checks cover registered forms and selected candidate derivatives.",
                            "Edit distance is not auditory confusability or semantic novelty.",
                            "Other productive standard derivatives may still collide."]}


def inspect_candidate(form):
    report = candidate_report()
    target = normalize(form)
    matches = [r for r in report["entries"] if target in r["forms"].values()]
    return {"matches": matches, "experimental": True, "owner_adopted": False,
            "registry_issues": report["issues"]}
