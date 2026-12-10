"""L12 experimental vocabulary and its separate collision audit."""
import json
from .lexicon import ROOT, normalize, records
from .l9_lexicon import candidate_rows as l9_rows, proposed_forms, distance
from .orthography import validate

PATH = ROOT / "linguistics/lexicon/l12-candidates.jsonl"


def rows():
    return [json.loads(line) for line in PATH.read_text(encoding="utf-8").splitlines() if line.strip()]


def audit():
    items = rows()
    standard = {normalize(r["canonical_spelling"]) for r in records("1.1.0", include_compatibility=True)}
    prior = {form for r in l9_rows() for form in proposed_forms(r).values()}
    prior |= {normalize(json.loads(line)["candidate_spelling"])
              for line in (ROOT / "linguistics/lexicon/proposed-lexemes.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()}
    existing = standard | prior
    roots = {normalize(r["form"]) for r in items}
    seen, issues, output = set(), [], []
    for key in ("id", "concept", "form"):
        if len({r[key] for r in items}) != len(items):
            issues.append("Duplicate " + key)
    for row in items:
        base = normalize(row["form"])
        if row["owner_adopted"] is not False or row["status"] != "experimental_candidate" or row["base_version"] != "1.1.0":
            issues.append("Invalid authority metadata: " + row["id"])
        for ref in row["contrast"]:
            if normalize(ref) not in existing | roots:
                issues.append("Unknown contrast: " + ref)
        forms = proposed_forms(row)
        for form in forms.values():
            if form in existing or form in seen:
                issues.append("Collision: " + form)
            if validate(form):
                issues.append("Orthography: " + form)
            seen.add(form)
        neighbors = sorted((distance(base, w), w) for w in existing | (roots - {base}))
        output.append({**row, "forms": forms, "near_neighbors": neighbors[:3]})
    return {"count": len(items), "form_count": len(seen), "issues": issues,
            "entries": output, "owner_adopted": False, "independent_validation": False,
            "limitations": ["Registered and selected derived forms only; no semantic or acoustic validation."]}
