"""Proposal registry audit and written-form confusability screening.

The weighted edit cost is a design heuristic, not phonetic or listening data.
"""
from .lexicon import normalize, records
from .orthography import validate,VOWELS
from .l9_lexicon import candidate_rows,proposed_forms,distance
from .l12_lexicon import rows as l12_rows
from .l14_lexicon import read
from .l14_quantity import QUANTIFIERS,OPERATORS

# Pairs share some articulatory features; no acoustic distances are implied.
NEAR={frozenset(p) for p in ("bp","dt","gk","fv","sz","şj","mn","nñ","nŋ",
                            "ıi","oö","uü","ou","öü","ae","ei","aı")}

def weighted(a,b):
    a,b=normalize(a),normalize(b)
    previous=[2*i for i in range(len(b)+1)]
    for i,x in enumerate(a,1):
        current=[2*i]
        for j,y in enumerate(b,1):
            cost=0 if x==y else 1 if frozenset((x,y)) in NEAR else 2
            current.append(min(current[-1]+2,previous[j]+2,previous[j-1]+cost))
        previous=current
    return previous[-1]

def audit():
    previous=candidate_rows()+l12_rows()+read("l14-candidates.jsonl")
    new=read("l15-candidates.jsonl")
    canonical=list(records("1.1.0",include_compatibility=True))
    exact={normalize(x["canonical_spelling"]) for x in canonical}
    markers=set(QUANTIFIERS.values())|set(OPERATORS.values())
    older={normalize(x["candidate_spelling"]) for x in read("proposed-lexemes.jsonl")}
    reserved=exact|markers|older|{f for x in previous for f in proposed_forms(x).values()}
    for x in canonical:
        s=normalize(x["canonical_spelling"])
        ops=["object","plural","plural_object"]
        if x["part_of_speech"]=="root": ops+=["verb"]+([] if s[-1] in VOWELS else ["quality"])
        reserved.update(proposed_forms({"form":s,"licensed_operations":ops}).values())
    all_rows=previous+new
    roots={normalize(x["form"]) for x in all_rows}
    registered=exact|older|markers
    issues=[]; seen=set()
    if len({x["concept"] for x in all_rows})!=len(all_rows) or len({x["id"] for x in all_rows})!=len(all_rows):
        issues.append("Duplicate concept or ID.")
    for x in new:
        s=normalize(x["form"])
        if x["owner_adopted"] is not False or x["status"]!="experimental_candidate" or x["base_version"]!="1.1.0":
            issues.append("Authority metadata: "+s)
        if any(normalize(c) not in registered|roots for c in x["contrast"]):
            issues.append("Unresolved contrast: "+s)
        if min(distance(s,w) for w in (registered|roots)-{s})<2:
            issues.append("Close new root: "+s)
        for f in proposed_forms(x).values():
            if f in reserved|seen: issues.append("Collision: "+f)
            if validate(f): issues.append("Orthography: "+f)
            seen.add(f)
    # Compare all proposed root forms and function markers with each other
    # and with registered spellings; flag even one-feature substitutions.
    targets=roots|markers
    pairs=[]
    for a in sorted(targets):
        for b in sorted((registered|targets)-{a}):
            if b in targets and a>b: continue
            if abs(len(a)-len(b))>1: continue
            d=weighted(a,b)
            if d<=2:
                pairs.append({"left":a,"right":b,"weighted_cost":d})
    pairs.sort(key=lambda x:(x["weighted_cost"],x["left"],x["right"]))
    return {"new_candidates":len(new),"total_candidates":len(all_rows),
            "screened_markers":len(markers),"issues":issues,
            "new_entries":new,"review_pairs":pairs,"review_pair_count":len(pairs),
            "owner_adopted":False,"phonetic_validation":False,
            "limitations":["Written feature-cost heuristic; no recordings or speaker trials.",
                           "No guarantee of distinguishability or semantic novelty."]}
