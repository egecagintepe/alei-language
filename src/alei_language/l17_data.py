"""L17 minimal-pair corpus and provenance-preserving combined development export."""
from collections import Counter,defaultdict
import json,hashlib
from .lexicon import ROOT,normalize
from .l16_data import dataset as earlier
from .l17_scope import report,PROFILE

PATH=ROOT/"linguistics/corpus/l17-standardization.jsonl"

def rows():
    data=[json.loads(line) for line in PATH.read_text(encoding="utf-8").splitlines() if line.strip()]
    if len({x["id"] for x in data})!=len(data): raise ValueError("Duplicate corpus ID.")
    for x in data:
        if x["profile"]!=PROFILE or x["partition"]!="open_development" or x["author"]!="project_ai" or x["owner_adopted"] is not False or x["independent_review"] is not False:
            raise ValueError("Invalid corpus provenance.")
    return data

def check():
    data=rows(); failures=[]
    for x in data:
        try:
            r=report(x["alei"])
            if r["tree"]["kind"]!=x["expected_kind"]: raise ValueError("Wrong construction.")
            for surface in (r["normalized_alei"],r["spoken_scope"]):
                if surface and report(surface)["tree"]!=r["tree"]:
                    raise ValueError("Round-trip AST changed.")
        except ValueError as e:
            failures.append({"id":x["id"],"reason":str(e)})
    return {"count":len(data),"structurally_recognized":len(data)-len(failures),
            "groups":dict(Counter(x["group"] for x in data)),"failures":failures,
            "independent_semantic_validation":False,"owner_adopted":False}

def dataset():
    prev=earlier(); records=list(prev["records"])
    for x in rows():
        records.append({"id":x["id"],"group":x["group"],"alei":x["alei"],"translation_tr":x["intent_tr"],
                        "profile":PROFILE,"provenance":"project_ai_composition","partition":"open_development",
                        "independent_review":False,"blind_evaluation_eligible":False,"owner_adopted":False,
                        "source_file":"linguistics/corpus/l17-standardization.jsonl","expected_kind":x["expected_kind"]})
    if len({x["id"] for x in records})!=len(records): raise ValueError("Duplicate dataset ID.")
    groups=defaultdict(list)
    for x in records:
        groups[" ".join(normalize(x["alei"]).split())].append(x["id"])
    payload="".join(json.dumps(x,ensure_ascii=False,sort_keys=True)+"\n" for x in records)
    return {"schema":"alei-l17-open-dev-1","count":len(records),"new_count":len(rows()),
            "distinct_surface_keys":len(groups),"duplicate_surface_groups":[{"surface":s,"record_ids":ids} for s,ids in sorted(groups.items()) if len(ids)>1],
            "excluded_intentions":prev["excluded_intentions"],"records":records,
            "jsonl_sha256":hashlib.sha256(payload.encode("utf-8")).hexdigest(),
            "training_ready":False,"independent_evaluation":False,"owner_adopted":False}
