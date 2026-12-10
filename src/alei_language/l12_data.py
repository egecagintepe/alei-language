"""Open-development corpus preparation, not a model-training release.

The source examples and AI-authored L12 compositions retain separate provenance.
No held-out examples are generated or imported by this module.
"""
import json
import hashlib
from .lexicon import ROOT
from .corpus_review import read_reviewed_examples
from .l12_grammar import report

PATH=ROOT/"linguistics/corpus/l12-expressive-texts.jsonl"


def texts():
    rows=[json.loads(line) for line in PATH.read_text(encoding="utf-8").splitlines() if line.strip()]
    seen=set()
    for row in rows:
        if row["id"] in seen or row["partition"]!="open_development" or row["independent_review"] is not False or row["owner_adopted"] is not False:
            raise ValueError("Duplicate or incorrectly labelled composition.")
        if row["profile"]!="alei-l12-dev-1" or row["author"]!="project_ai":
            raise ValueError("Unexpected composition provenance.")
        seen.add(row["id"])
        report(row["alei"])
    return rows


def development_dataset():
    records=[]
    for row in read_reviewed_examples():
        records.append({"id":row["source_id"],"group":"pinned-v1.0","alei":row["text"],
                        "translation_tr":row["source_gloss_tr"],"profile":"v1.0",
                        "provenance":"historical_source","source_line":row["source_line"],
                        "linguistic_review_status":row["linguistic_review_status"],
                        "translation_review_status":row["translation_review_status"],
                        "partition":"open_development","independent_review":False,
                        "blind_evaluation_eligible":False})
    for row in texts():
        records.append({"id":row["id"],"group":row["group"],"alei":row["alei"],
                        "translation_tr":row["intent_tr"],"profile":row["profile"],
                        "provenance":"project_ai_composition","domain":row["domain"],
                        "partition":"open_development","independent_review":False,
                        "blind_evaluation_eligible":False,"owner_adopted":False})
    if len({r["id"] for r in records})!=len(records):
        raise ValueError("Duplicate export IDs.")
    return records


def dataset_report():
    rows=development_dataset()
    payload="".join(json.dumps(r,ensure_ascii=False,sort_keys=True)+"\n" for r in rows)
    return {"schema":"alei-l12-open-dev-1","count":len(rows),
            "historical_source_count":sum(r["provenance"]=="historical_source" for r in rows),
            "ai_composition_count":sum(r["provenance"]=="project_ai_composition" for r in rows),
            "jsonl_sha256":hashlib.sha256(payload.encode("utf-8")).hexdigest(),
            "training_ready":False,"independent_evaluation":False,
            "limitations":["Public development records are not a hidden evaluation set.",
                           "Compositions have only bounded parser checks, not independent linguistic adjudication.",
                           "Dataset rights, deduplication by meaning, quality review and training split design remain required."],
            "records":rows}
