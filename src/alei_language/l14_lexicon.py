"""Modern vocabulary proposal audit. No automatic adoption."""
import json
from collections import Counter
from .lexicon import ROOT, normalize, records
from .orthography import validate, VOWELS
from .l9_lexicon import candidate_rows, proposed_forms, distance
from .l12_lexicon import rows as l12_rows

def read(name):
    return [json.loads(line) for line in (ROOT/"linguistics/lexicon"/name).read_text(encoding="utf-8").splitlines() if line.strip()]

def audit():
    previous=candidate_rows()+l12_rows()
    items=read("l14-candidates.jsonl")
    prior_review=read("l14-prior-review.jsonl")
    standard=list(records("1.1.0",include_compatibility=True))
    exact={normalize(r["canonical_spelling"]) for r in standard}
    # Conservative collision screen against productive morphology, not only
    # registered strings; these generated forms need not be licensed lexemes.
    reserved=set(exact)
    for r in standard:
        s=normalize(r["canonical_spelling"])
        ops=["object","plural","plural_object"]
        if r["part_of_speech"]=="root":
            ops+=["verb"]+([] if s[-1] in VOWELS else ["quality"])
        reserved.update(proposed_forms({"form":s,"licensed_operations":ops}).values())
    older={normalize(r["candidate_spelling"]) for r in read("proposed-lexemes.jsonl")}
    reserved.update(older)
    reserved.update(f for r in previous for f in proposed_forms(r).values())
    base=exact|older|{normalize(r["form"]) for r in previous}
    roots={normalize(r["form"]) for r in items}
    issues=[]; entries=[]; seen=set()
    if len({r["id"] for r in items})!=len(items) or len({r["concept"] for r in previous+items})!=len(previous+items):
        issues.append("Duplicate identifier or concept.")
    if len(prior_review)!=len(previous) or {r["id"] for r in prior_review}!={r["id"] for r in previous}:
        issues.append("Incomplete prior review.")
    if any(r["owner_adopted"] is not False or r["independent_review"] is not False or r["disposition"] not in {"advance","compare","defer"} for r in prior_review):
        issues.append("Invalid review metadata.")
    for row in items:
        s=normalize(row["form"])
        if row["owner_adopted"] is not False or row["status"]!="experimental_candidate":
            issues.append("Invalid authority: "+row["id"])
        for contrast in row["contrast"]:
            if normalize(contrast) not in base|roots:
                issues.append("Missing contrast: "+contrast)
        forms=proposed_forms(row)
        for form in forms.values():
            if form in reserved or form in seen: issues.append("Collision: "+form)
            if validate(form): issues.append("Orthography: "+form)
            seen.add(form)
        neighbors=sorted((distance(s,w),w) for w in base|(roots-{s}))
        if neighbors[0][0]<2: issues.append("Close root neighbor: "+s)
        entries.append({**row,"forms":forms,"near_neighbors":neighbors[:3]})
    return {"new_candidates":len(items),"total_candidates":len(previous)+len(items),
            "domains":dict(Counter(r["domain"] for r in items)),
            "prior_review_counts":dict(Counter(r["disposition"] for r in prior_review)),
            "prior_review":prior_review,"entries":entries,"issues":issues,
            "owner_adopted":False,"independent_validation":False,
            "limitations":["Edit distance is not auditory confusability.",
                           "Morphology screen is conservative; compound and semantic review remains incomplete.",
                           "Advance means prepare further review, not adopt."]}
