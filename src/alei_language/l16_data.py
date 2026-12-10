"""Civilization corpus and complete provenance-preserving development export."""
from collections import Counter, defaultdict
import hashlib
import json
from .lexicon import ROOT, normalize
from .l13_data import dataset as earlier_dataset
from .l16_grammar import report, PROFILE
from .l16_lexicon import inventories

CORPUS=ROOT/"linguistics/corpus"

def read(name):
    return [json.loads(line) for line in (CORPUS/name).read_text(encoding="utf-8").splitlines() if line.strip()]

def compositions():
    rows=read("l16-civilization.jsonl")
    targets={r["id"] for r in inventories()[3]}
    seen=set()
    for row in rows:
        if row["id"] in seen or row["profile"]!=PROFILE or row["partition"]!="open_development":
            raise ValueError("Invalid or duplicate L16 composition.")
        if row["independent_review"] is not False or row["owner_adopted"] is not False or row["author"]!="project_ai":
            raise ValueError("Invalid composition provenance.")
        seen.add(row["id"])
        if row.get("lexical_target") and row["lexical_target"] not in targets:
            raise ValueError("Missing lexical target.")
    if {r.get("lexical_target") for r in rows if r.get("lexical_target")}!=targets:
        raise ValueError("Incomplete new lexical coverage.")
    return rows

def check_corpus():
    rows=compositions(); failures=[]; normalized=set()
    for row in rows:
        try:
            parsed=report(row["alei"])
            again=report(parsed["normalized_alei"])
            if parsed["tree"]!=again["tree"] or parsed["normalized_alei"]!=again["normalized_alei"]:
                raise ValueError("Normalized AST changed on reparse.")
            normalized.add(parsed["normalized_alei"])
        except ValueError as exc:
            failures.append({"id":row["id"],"alei":row["alei"],"reason":str(exc)})
    return {"count":len(rows),"structurally_recognized":len(rows)-len(failures),
            "lexical_contexts":sum(bool(r.get("lexical_target")) for r in rows),
            "feature_counts":dict(Counter(r["feature"] for r in rows)),
            "domain_counts":dict(Counter(r["domain"] for r in rows)),
            "distinct_normalized_surfaces":len(normalized),"failures":failures,
            "independent_semantic_validation":False,"human_participant_data":False}

def _record(row, group, profile, ident=None, source_file=None, extra=None):
    return {"id":ident or row["id"],"group":group,"alei":row["alei"],"translation_tr":row["intent_tr"],
            "profile":profile,"provenance":"project_ai_composition",
            "partition":"open_development","independent_review":False,"blind_evaluation_eligible":False,
            "owner_adopted":False,"source_file":source_file,
            "source_metadata":extra if extra is not None else {k:v for k,v in row.items() if k not in {"alei","intent_tr"}}}

def dataset():
    records=list(earlier_dataset()["records"])
    excluded=[]
    for fname,profile in (
        ("l8-human-agent-scenarios.jsonl","l8-source-research"),
        ("l9-expressive-scenarios.jsonl","alei-l9-development"),
        ("l14-modern-expressions.jsonl","alei-l14-expression-dev-1"),
        ("l15-renaissance-expressions.jsonl","alei-l15-dev-1"),
        ("l16-civilization.jsonl",PROFILE),
    ):
        group=fname.removesuffix(".jsonl")
        for row in read(fname):
            if row["partition"]!="open_development" or row["independent_review"] is not False:
                raise ValueError("Unexpected corpus provenance.")
            if not row.get("alei") or row.get("status")=="unresolved":
                excluded.append({"source_file":fname,"id":row["id"],"reason":"unresolved_intention"})
                continue
            records.append(_record(row,row.get("group",group),row.get("profile",profile),
                                   ident=group+":"+row["id"],source_file=fname))
    for dialogue in read("l11-dialogues.jsonl"):
        if dialogue["partition"]!="open_development" or dialogue["independent_review"] is not False:
            raise ValueError("Unexpected dialogue provenance.")
        for turn in dialogue["turns"]:
            records.append(_record(turn,dialogue["id"],"l11-scripted-dialogue",
                                   ident="l11:"+dialogue["id"]+":"+str(turn["turn"]),
                                   source_file="l11-dialogues.jsonl",
                                   extra={"dialogue_id":dialogue["id"],"title_tr":dialogue["title_tr"],
                                          "speaker":turn["speaker"],"source_example_number":turn["source_example_number"],
                                          "status":turn["status"],"scripted":True}))
    if len({r["id"] for r in records})!=len(records):
        raise ValueError("Duplicate data ID.")
    grouped=defaultdict(list)
    for row in records:
        grouped[" ".join(normalize(row["alei"]).split())].append(row["id"])
    payload="".join(json.dumps(r,ensure_ascii=False,sort_keys=True)+"\n" for r in records)
    return {"schema":"alei-l16-open-dev-1","count":len(records),
            "distinct_surface_keys":len(grouped),"excluded_intentions":excluded,
            "profile_counts":dict(Counter(r["profile"] for r in records)),
            "duplicate_surface_groups":[{"surface":s,"record_ids":ids} for s,ids in sorted(grouped.items()) if len(ids)>1],
            "jsonl_sha256":hashlib.sha256(payload.encode("utf-8")).hexdigest(),
            "records":records,"training_ready":False,"independent_evaluation":False,
            "limitations":["All records are public development material; not a held-out benchmark.",
                           "Surface grouping is not semantic deduplication and case-folds quoted text for grouping only.",
                           "Earlier compositions retain their original provenance, not L16 validation.",
                           "Benchmark answer keys are deliberately not included."]}
