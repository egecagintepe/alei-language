"""Versioned L16 civilization proposal registry; never mutates canonical data."""
from collections import Counter, defaultdict
from functools import lru_cache
from .lexicon import normalize, records
from .orthography import validate,VOWELS
from .l9_lexicon import candidate_rows, proposed_forms, distance
from .l12_lexicon import rows as l12_rows
from .l14_lexicon import read
from .l14_quantity import QUANTIFIERS,OPERATORS
from .l15_lexicon import weighted

MARKERS={"rö","ñi","ñin"}
ALL_MARKERS=MARKERS|set(QUANTIFIERS.values())|set(OPERATORS.values())

@lru_cache(maxsize=1)
def inventories():
    canonical=list(records("1.1.0"))
    compat=list(records("1.1.0",include_compatibility=True))
    prior=candidate_rows()+l12_rows()+read("l14-candidates.jsonl")+read("l15-candidates.jsonl")
    new=read("l16-candidates.jsonl")
    return canonical,compat,prior,new

@lru_cache(maxsize=1)
def catalog():
    """Nominal use of roots is an explicit research-profile convention."""
    canonical,_,prior,new=inventories()
    nouns={}; qualities={}; verbs={}; experiments=set()
    for row in canonical:
        s=normalize(row["canonical_spelling"])
        pos=row["part_of_speech"]
        dest=nouns if pos in {"root","compound","agent_noun","event_noun","pron"} else qualities if pos=="quality" else verbs if pos=="verb" else None
        if dest is not None:
            dest.setdefault(s,[]).append({"id":row["id"],"gloss_tr":row["gloss_tr"],"source":"working_standard"})
    for row in prior+new:
        forms=proposed_forms(row)
        for kind,dest in (("root",nouns),("quality",qualities),("verb",verbs)):
            if kind in forms:
                f=forms[kind]; experiments.add(f)
                dest.setdefault(f,[]).append({"id":row["id"],"gloss_tr":row["gloss_tr"],"source":"experimental_candidate","derivation":kind})
    return nouns,qualities,verbs,experiments

def inspect(form):
    form=normalize(form)
    nouns,qualities,verbs,_=catalog()
    return {"form":form,"nominal":nouns.get(form,[]),"quality":qualities.get(form,[]),
            "verb":verbs.get(form,[]),"owner_adopted":False,"profile":"alei-l16-dev-1"}

def audit():
    canonical,compat,prior,new=inventories()
    registered={normalize(x["canonical_spelling"]) for x in compat}
    old={normalize(x["candidate_spelling"]) for x in read("proposed-lexemes.jsonl")}
    reserved=registered|old|ALL_MARKERS
    reserved|={f for x in prior for f in proposed_forms(x).values()}
    roots=[normalize(x["canonical_spelling"]) for x in canonical if x["part_of_speech"]=="root"]
    compounds={a+b for a in roots for b in roots}
    reserved|=compounds
    for x in compat:
        s=normalize(x["canonical_spelling"])
        ops=["object","plural","plural_object"]
        if x["part_of_speech"]=="root":
            ops+=["verb"]+([] if s[-1] in VOWELS else ["quality"])
        reserved.update(proposed_forms({"form":s,"licensed_operations":ops}).values())
    all_rows=prior+new
    target_roots={normalize(x["form"]) for x in all_rows}
    base=registered|old|ALL_MARKERS|target_roots
    issues=[]; seen=set()
    if len({x["concept"] for x in all_rows})!=len(all_rows) or len({x["id"] for x in all_rows})!=len(all_rows):
        issues.append("Duplicate concept or ID.")
    if MARKERS & (registered|old|target_roots):
        issues.append("New marker collision.")
    for row in new:
        s=normalize(row["form"])
        if row["owner_adopted"] is not False or row["status"]!="experimental_candidate" or row["base_version"]!="1.1.0":
            issues.append("Authority metadata: "+s)
        if any(normalize(x) not in base for x in row["contrast"]):
            issues.append("Unresolved contrast: "+s)
        if min(distance(s,w) for w in base-{s})<2: issues.append("Close root: "+s)
        for f in proposed_forms(row).values():
            if f in reserved|seen: issues.append("Collision: "+f)
            if validate(f): issues.append("Orthography: "+f)
            seen.add(f)
    coverage=read("l16-concept-coverage.jsonl")
    expected={x["concept"]:x["form"] for x in new}
    if len(coverage)!=len({x["concept"] for x in coverage}) or {x["concept"]:x["form"] for x in coverage if x["status"]=="candidate"}!=expected:
        issues.append("Coverage mismatch.")
    return {"profile":"alei-l16-dev-1","new_candidates":len(new),"prior_candidates":len(prior),
            "total_candidates":len(all_rows),"target_concepts":len(coverage),
            "domains":dict(Counter(x["domain"] for x in new)),
            "new_derivative_surfaces":len(seen)-len(new),
            "canonical_pair_compounds_screened":len(compounds),
            "issues":issues,"owner_adopted":False,"phonetic_validation":False}

def review():
    """Evidence-ranked owner decision queue, not a decision or ratification."""
    _,compat,prior,new=inventories()
    registered={normalize(x["canonical_spelling"]) for x in compat}
    old={normalize(x["candidate_spelling"]):x["gloss_tr"] for x in read("proposed-lexemes.jsonl")}
    earlier={x["id"]:x for x in read("l14-prior-review.jsonl")}
    universe=registered|set(old)|ALL_MARKERS|{normalize(x["form"]) for x in prior+new}
    results=[]
    for x in prior:
        s=normalize(x["form"])
        near=[]
        for w in universe-{s}:
            if abs(len(s)-len(w))<=1:
                cost=weighted(s,w)
                if cost<=2: near.append({"form":w,"cost":cost})
        near.sort(key=lambda row:(row["cost"],row["form"]))
        previous=earlier.get(x["id"])
        reasons=[]
        if previous and previous["disposition"]!="advance":
            reasons.append("Earlier semantic comparison or deferral remains unresolved.")
        if near:
            reasons.append("Written-feature neighbors require listening discrimination.")
        if x["concept"] in {"evaluation.error","perception.silence"}:
            reasons.append("Historical lexical alternative requires comparison.")
        disposition="defer" if previous and previous["disposition"]=="defer" else "compare" if reasons else "prepare_owner_review"
        results.append({"id":x["id"],"form":x["form"],"concept":x["concept"],"gloss_tr":x["gloss_tr"],
                        "definition_tr":x["definition_tr"],"contrast":x["contrast"],"forms":proposed_forms(x),
                        "previous_review":previous,"near_neighbors":near,"recommendation":disposition,"reasons":reasons,
                        "decision":None,"owner_adopted":False,"independent_review":False})
    return {"schema":"alei-l16-owner-decision-packet-1","count":len(results),
            "recommendations":dict(Counter(x["recommendation"] for x in results)),
            "records":results,"proposed_next_language_version":"1.2.0",
            "release_ready":False,"owner_adopted":False,
            "limitations":["No human acoustic trials or independent semantic review.",
                           "The owner must explicitly decide each proposed change before a canonical release."]}
