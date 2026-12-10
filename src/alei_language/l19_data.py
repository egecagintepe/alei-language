"""Development-data readiness, conservative retrieval and group-disjoint splits.
No actual training, no independent test data, no free-form translation claim.
"""
import hashlib,re
from collections import Counter,defaultdict
from .lexicon import normalize
from .l18_data import dataset
from .l19_bench import cases,digest
from .l18_lexicon import message

LANG={"alei":"alei","tr":"translation_tr","en":"translation_en"}
def key(s):
    # Conservative grouping can overgroup literal quotation case; this is
    # a leakage-screening key, not a semantic equivalence assertion.
    return " ".join(normalize(s).split())

def text_keys(r):
    return [(lang,key(r[k])) for lang,k in LANG.items() if isinstance(r.get(k),str) and r[k].strip()]

def prepare(records=None,benchmark=None):
    records=dataset()["records"] if records is None else records
    benchmark=cases() if benchmark is None else benchmark
    ids={r["id"]:r for r in records}
    if len(ids)!=len(records): raise ValueError("Duplicate source IDs.")
    parents={i:i for i in ids}
    def find(i):
        while parents[i]!=i:
            parents[i]=parents[parents[i]];i=parents[i]
        return i
    def union(a,b):
        a,b=find(a),find(b)
        if a!=b:parents[max(a,b)]=min(a,b)
    seen={}
    for r in records:
        i=r["id"]
        if r.get("partition")!="open_development" or r.get("blind_evaluation_eligible") is not False:
            raise ValueError("Unexpected source provenance.")
        for k in text_keys(r):
            if k in seen:union(i,seen[k])
            else:seen[k]=i
        source=r.get("source_metadata",{}).get("source_id")
        if source in ids: union(i,source)
        # Keep connected L18 texts and L11 dialogue turns together. The
        # broad domain labels on lexical exercises are not dialogue IDs.
        if r["id"].startswith("L18-") and not r["id"].startswith("L18-LEX-") or r["id"].startswith("l11:"):
            g=("connected_text",r["group"])
            if g in seen:union(i,seen[g])
            else:seen[g]=i
    groups=defaultdict(list)
    for r in records:groups[find(r["id"])].append(r)
    bench_keys={(lang,key(r[lang])) for r in benchmark for lang in LANG if isinstance(r.get(lang),str)}
    quarantined={gid for gid,rs in groups.items() if any(k in bench_keys for r in rs for k in text_keys(r))}
    split={k:[] for k in ("development_train","development_validation","benchmark_overlap_quarantine","controlled_practice_only","historical_review_required")}
    group_assign={}
    for gid,rs in sorted(groups.items()):
        # Whole component is assigned one side. Templates remain out of
        # train even if their authored family is assigned train.
        dest="benchmark_overlap_quarantine" if gid in quarantined else "development_validation" if int(hashlib.sha256(gid.encode()).hexdigest(),16)%5==0 else "development_train"
        group_assign[gid]=dest
        for r in rs:
            if dest=="benchmark_overlap_quarantine": s=dest
            elif r.get("provenance")=="controlled_template":s="controlled_practice_only"
            elif r.get("provenance")=="historical_source":s="historical_review_required"
            else:s=dest
            split[s].append({"id":r["id"],"component":gid,"group":r["group"],"source_profile":r["profile"],
                             "source_provenance":r["provenance"],"alei":r["alei"],
                             "translation_tr":r.get("translation_tr"),"translation_en":r.get("translation_en"),
                             "independent_review":False,"training_ready":False})
    train=split["development_train"];valid=split["development_validation"]
    assert not {x["component"] for x in train}&{x["component"] for x in valid}
    assert not {k for r in train for k in text_keys(r)}&{k for r in valid for k in text_keys(r)}
    counts={k:len(v) for k,v in split.items()}
    return {"schema":"alei-l19-development-split-1","count":len(records),"component_count":len(groups),
            "counts":counts,"split_sha256":digest(split),"splits":split,
            "training_ready":False,"independent_validation":False,
            "gate":{"independent_semantic_review":False,"rights_review_complete":False,
                    "private_evaluation_available":False,"actual_training_performed":False},
            "limitations":["Exact surface and known provenance grouping only; semantic near-duplicate leakage remains possible.",
                           "Public development validation is not held-out independent evidence.",
                           "Benchmark overlap quarantines all known connected members; templates and historical examples are separately excluded."]}

def retrieve(text,source="tr",target="alei",records=None):
    if not isinstance(text,str) or not text.strip() or len(text)>4096 or source not in LANG or target not in LANG or source==target:
        raise ValueError("Expected text and distinct supported languages.")
    records=dataset()["records"] if records is None else records
    src,dst=LANG[source],LANG[target]
    # Exact NFC + outer whitespace only; do not erase case inside quotes.
    import unicodedata
    q=unicodedata.normalize("NFC",text).strip()
    matches=[r for r in records if isinstance(r.get(src),str) and unicodedata.normalize("NFC",r[src]).strip()==q and isinstance(r.get(dst),str) and r[dst].strip()]
    outputs=defaultdict(list)
    for r in matches:outputs[r[dst]].append(r["id"])
    status="unsupported" if not outputs else "ambiguous" if len(outputs)>1 else "reference_match"
    return {"status":status,"source":source,"target":target,"translation":next(iter(outputs)) if len(outputs)==1 else None,
            "references":[{"text":k,"source_ids":v} for k,v in outputs.items()],
            "semantic_equivalence_verified":False,"free_form_translation":False,"execution_authorized":False}

def retrieval_baseline(prepared=None):
    p=prepare() if prepared is None else prepared
    train=p["splits"]["development_train"]; validation=p["splits"]["development_validation"]
    # Exact source retrieval deliberately abstains for unseen surface forms.
    counts=Counter()
    for r in validation:
        if not r.get("translation_tr"): continue
        result=retrieve(r["translation_tr"],records=train)
        counts["cases"]+=1;counts[result["status"]]+=1
        counts["exact_reference_matches"]+=result["translation"]==r["alei"]
    return {"method":"exact_reference_retrieval_on_public_group_disjoint_validation",
            "counts":dict(counts),"independent_evaluation":False}

def custodian_overlap(external_rows,records=None):
    """Detect exact public overlap without revealing private text or references."""
    records=dataset()["records"] if records is None else records
    public=defaultdict(set)
    for r in records:
        for k in text_keys(r):public[k].add(r["id"])
    for r in cases():
        for lang in LANG:
            if isinstance(r.get(lang),str):public[(lang,key(r[lang]))].add(r["id"])
    hits=[]
    for row in external_rows:
        matches={lang:sorted(public.get((lang,key(row[lang])),set())) for lang in LANG if isinstance(row.get(lang),str)}
        matches={k:v for k,v in matches.items() if v}
        if matches:hits.append({"external_case_id":row["id"],"public_matches":matches})
    return {"method":"exact_normalized_surface_overlap_screen","external_cases":len(external_rows),
            "overlap_count":len(hits),"matches":hits,"private_text_included":False,
            "independence_verified":False,"semantic_overlap_excluded":False}
