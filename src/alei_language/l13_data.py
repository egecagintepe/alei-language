"""L13 concept coverage and open corpus checks; not independent evaluation."""
from collections import Counter, defaultdict
import hashlib
import json
from .lexicon import ROOT, normalize, lookup
from .l9_lexicon import candidate_rows, proposed_forms
from .l12_lexicon import rows as l12_rows
from .l12_data import development_dataset
from .l13_grammar import report
from .transparent_semantics import parse


def read(path):
    return [json.loads(line) for line in (ROOT/path).read_text(encoding="utf-8").splitlines() if line.strip()]


def coverage():
    data=read("linguistics/lexicon/l13-concept-coverage.jsonl")
    forms={normalize(r["form"]) for r in candidate_rows()+l12_rows()}
    if len({r["concept"] for r in data})!=len(data):
        raise ValueError("Duplicate concept.")
    for r in data:
        status,form=r["status"],r["form"]
        if r["new_adoption"] is not False:
            raise ValueError("Unexpected adoption.")
        if status=="reuse":
            if not lookup(form,"1.1.0"): raise ValueError("Missing registered form.")
        elif status=="candidate":
            if form not in forms or lookup(form,"1.1.0"): raise ValueError("Invalid candidate.")
        elif status=="description":
            if parse(form)["exact_identity_known"]: raise ValueError("Unexpected identity.")
        elif status=="unresolved":
            if form is not None: raise ValueError("Unresolved concept has a form.")
        else: raise ValueError("Unknown coverage status.")
    return {"count":len(data),"statuses":dict(Counter(r["status"] for r in data)),
            "entries":data,"independent_review":False,"owner_adopted":False}


def dataset():
    records=development_dataset()
    new=read("linguistics/corpus/l13-texts.jsonl")
    for r in new:
        if r["partition"]!="open_development" or r["independent_review"] is not False or r["owner_adopted"] is not False or r["profile"]!="alei-l13-dev-1":
            raise ValueError("Incorrect provenance.")
        report(r["alei"])
        records.append({"id":r["id"],"group":r["group"],"alei":r["alei"],
                        "translation_tr":r["intent_tr"],"profile":r["profile"],
                        "provenance":"project_ai_composition","domain":r["domain"],
                        "partition":"open_development","independent_review":False,
                        "blind_evaluation_eligible":False,"owner_adopted":False})
    if len({r["id"] for r in records})!=len(records):
        raise ValueError("Duplicate ID.")
    # Detect repeat surfaces; do not collapse distinct provenance or assume
    # different glosses are contradictory without reviewing their context.
    groups=defaultdict(list)
    for row in records:
        groups[" ".join(normalize(row["alei"]).split())].append(row["id"])
    payload="".join(json.dumps(r,ensure_ascii=False,sort_keys=True)+"\n" for r in records)
    return {"schema":"alei-l13-open-dev-1","count":len(records),"new_compositions":len(new),
            "distinct_normalized_surfaces":len(groups),
            "repeated_surface_groups":[{"surface":s,"record_ids":ids} for s,ids in sorted(groups.items()) if len(ids)>1],
            "jsonl_sha256":hashlib.sha256(payload.encode("utf-8")).hexdigest(),
            "records":records,"training_ready":False,"independent_evaluation":False}
