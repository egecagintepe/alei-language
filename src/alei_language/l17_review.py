"""Reproducible v1.2 proposal review, not normative adoption."""
from collections import Counter
from .lexicon import normalize,ROOT
from .orthography import syllables
from .l16_lexicon import inventories,review as earlier_review
from .l15_lexicon import weighted
from .l9_lexicon import proposed_forms
from .l14_lexicon import read
from .l17_scope import marker_audit
from .l17_science import name_audit
import json

def rows(path):
    return [json.loads(x) for x in (ROOT/path).read_text(encoding="utf-8").splitlines() if x.strip()]

def report():
    _,compat,prior,new=inventories()
    proposed=prior+new
    universe={normalize(x["canonical_spelling"]) for x in compat}|{normalize(x["candidate_spelling"]) for x in read("proposed-lexemes.jsonl")}|{normalize(x["form"]) for x in proposed}
    early={x["id"]:x for x in earlier_review()["records"]}
    entries=[]
    for x in proposed:
        s=normalize(x["form"]); close=[]
        for w in universe-{s}:
            if abs(len(s)-len(w))<=1 and weighted(s,w)<=2:
                close.append(w)
        close.sort()
        source=early.get(x["id"])
        disposition="defer" if source and source["recommendation"]=="defer" else "compare" if close or source and source["recommendation"]=="compare" else "prepare_owner_review"
        entries.append({"id":x["id"],"form":x["form"],"meaning_tr":x["gloss_tr"],"definition_tr":x["definition_tr"],
                        "contrast":x["contrast"],"forms":proposed_forms(x),"written_vowel_nuclei":len(syllables(s)),
                        "written_neighbors":close,"recommendation":disposition,"decision":None,
                        "independent_review":False,"owner_adopted":False})
    gaps=rows("linguistics/grammar/l17-gap-resolution.jsonl")
    original=rows("linguistics/grammar/grammar-gap-register.jsonl")
    if len(gaps)!=len(original) or {x["gap_id"] for x in gaps}!={x["gap_id"] for x in original}:
        raise ValueError("Incomplete historical gap reconciliation.")
    return {"profile":"alei-v1.2-proposal-review","root_count":len(entries),
            "root_recommendations":dict(Counter(x["recommendation"] for x in entries)),
            "roots":entries,"historical_gap_count":len(gaps),
            "gap_statuses":dict(Counter(x["status"] for x in gaps)),"gaps":gaps,
            "scope_markers":marker_audit(),"spoken_units":name_audit(),
            "owner_adopted":False,"release_ready":False,"independent_validation":False,
            "limitations":["Written vowel nuclei and weighted similarity are not acoustic data.",
                           "No new decision is adopted by recommendation.",
                           "Semantic review, listener study and explicit owner decisions remain necessary."]}
