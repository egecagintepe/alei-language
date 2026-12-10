"""Living Language corpus: distinguish authored text from mechanical exercises."""
from collections import Counter,defaultdict
import hashlib,json
from .lexicon import ROOT,normalize
from .l18_lexicon import message,candidates,PROFILE
from .l17_data import dataset as earlier
from .l9_lexicon import proposed_forms

PATH=ROOT/"linguistics/corpus"

def _rows(name):
    rows=[json.loads(l) for l in (PATH/name).read_text(encoding="utf-8").splitlines() if l.strip()]
    for r in rows:
        if r["profile"]!=PROFILE or r["partition"]!="open_development" or r["author"]!="project_ai" or r["independent_review"] is not False or r["owner_adopted"] is not False:
            raise ValueError("Invalid corpus authority.")
    return rows

def lexical_rows(): return _rows("l18-lexical-contexts.jsonl")
def text_rows(): return _rows("l18-living-texts.jsonl")

def practice_rows():
    out=[]
    for r in lexical_rows():
        for i,(prefix,ending,feature) in enumerate((("ne da",".","negated_past"),("da"," le?","polar_question"),("va",".","future"))):
            out.append({"id":r["id"]+"-"+feature,"group":"controlled_practice_"+r["domain"],
                        "domain":r["domain"],"lexical_target":r["lexical_target"],
                        "source_id":r["id"],"alei":"Mei "+prefix+" "+r["verb"]+" "+r["object"]+ending,
                        "intent_tr":r["contrast_tr"][i],"intent_en":r["contrast_en"][i],
                        "feature":feature,"profile":PROFILE,"partition":"open_development",
                        "author":"project_ai_template","independent_review":False,"owner_adopted":False})
    return out

def check():
    authored=lexical_rows()+text_rows(); practice=practice_rows(); rows=authored+practice
    if len({x["id"] for x in rows})!=len(rows): raise ValueError("Duplicate ID.")
    targets={x["id"]:set(proposed_forms(x).values()) for x in candidates()}
    if {x["lexical_target"] for x in lexical_rows()}!=set(targets):
        raise ValueError("Missing root context.")
    failures=[]; surfaces=set()
    for r in rows:
        try:
            p=message(r["alei"])
            if message(p["normalized_alei"])["tree"]!=p["tree"]:
                raise ValueError("Normalized tree changed.")
            if r.get("lexical_target") and not set(p.get("experimental_words",[]))&targets[r["lexical_target"]]:
                raise ValueError("Lexical target not found in recognized tree.")
            if r.get("feature"):
                t=p["tree"]
                if t["kind"]!="verb" or t["tense"]!=("future" if r["feature"]=="future" else "past") or t["negated"]!=(r["feature"]=="negated_past") or (p["speech_act"]=="polar_question")!=(r["feature"]=="polar_question"):
                    raise ValueError("Practice grammatical target changed.")
            surfaces.add(p["normalized_alei"])
        except (ValueError,KeyError,TypeError) as e:
            failures.append({"id":r["id"],"alei":r["alei"],"reason":str(e)})
    return {"profile":PROFILE,"authored_lexical_contexts":len(lexical_rows()),
            "authored_living_text_lines":len(text_rows()),"controlled_practice_variants":len(practice),
            "total_new":len(rows),"structurally_recognized":len(rows)-len(failures),
            "distinct_normalized_surfaces":len(surfaces),"failures":failures,
            "independent_semantic_validation":False,"owner_adopted":False}

def dataset():
    previous=earlier(); records=list(previous["records"])
    for r in lexical_rows()+text_rows()+practice_rows():
        generated=r["author"]=="project_ai_template"
        records.append({"id":r["id"],"group":r.get("group","lexical_"+r.get("domain","")),
                        "alei":r["alei"],"translation_tr":r["intent_tr"],"translation_en":r["intent_en"],
                        "profile":PROFILE,"provenance":"controlled_template" if generated else "project_ai_composition",
                        "partition":"open_development","independent_review":False,"blind_evaluation_eligible":False,
                        "owner_adopted":False,"source_metadata":{k:v for k,v in r.items() if k not in {"alei","intent_tr","intent_en","contrast_tr","contrast_en"}}})
    if len({r["id"] for r in records})!=len(records): raise ValueError("Duplicate dataset ID.")
    groups=defaultdict(list)
    for r in records: groups[" ".join(normalize(r["alei"]).split())].append(r["id"])
    payload="".join(json.dumps(r,ensure_ascii=False,sort_keys=True)+"\n" for r in records)
    return {"schema":"alei-l18-open-dev-1","count":len(records),
            "previous_count":previous["count"],"new_authored_count":len(lexical_rows())+len(text_rows()),
            "new_template_count":len(practice_rows()),"distinct_surface_keys":len(groups),
            "duplicate_surface_groups":[{"surface":s,"record_ids":ids} for s,ids in sorted(groups.items()) if len(ids)>1],
            "excluded_intentions":previous["excluded_intentions"],"records":records,
            "jsonl_sha256":hashlib.sha256(payload.encode("utf-8")).hexdigest(),
            "training_ready":False,"independent_evaluation":False,
            "limitations":["AI-authored glosses and mechanical contrasts are not independent parallel translations.",
                           "Duplicate surface grouping is not semantic deduplication.",
                           "Do not mix practice variants with held-out evaluation."]}
