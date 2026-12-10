"""L18 living dictionary and explicit lexical extension.
English source anchors are search labels, not independently verified translations.
"""
from collections import Counter
from functools import lru_cache
import re,unicodedata
from .lexicon import normalize,records
from .l16_lexicon import inventories, ALL_MARKERS
from .l17_scope import ALL_OPERATORS,report as scoped
from .l17_science import UNITS
from .l14_lexicon import read
from .l9_lexicon import proposed_forms,distance
from .orthography import validate,VOWELS,syllables,stress_index
from . import l16_grammar as grammar

PROFILE="alei-l18-living-dev-1"
@lru_cache(maxsize=1)
def candidates():
    return read("l18-candidates.jsonl")

ACTION_FRAMES={
    "action.buy":("Buyer","Goods"),"action.sell":("Seller","Goods"),
    "action.cook":("Cook","Food"),"action.wash":("Agent","Patient"),
    "action.forget":("Experiencer","Memory"),"action.listen":("Experiencer","Stimulus"),
    "action.return_item":("Agent","ReturnedItem"),"action.borrow":("Borrower","BorrowedItem"),
}

@lru_cache(maxsize=1)
def extension():
    nouns=set(); verbs={}; used=set()
    for r in candidates():
        f=proposed_forms(r); nouns.add(f["root"]); used.add(f["root"])
        if "verb" in f:
            verbs[f["verb"]]=ACTION_FRAMES[r["concept"]]; used.add(f["verb"])
    return frozenset(nouns),frozenset(),verbs,frozenset(used)

def message(text):
    with grammar.lexical_extension(*extension()):
        r=scoped(text)
        return {**r,"profile":PROFILE}

def fold(s):
    s=normalize(s).replace("ı","i")
    s=unicodedata.normalize("NFKD",s)
    return " ".join("".join(c for c in s if not unicodedata.combining(c)).replace("_"," ").split())

@lru_cache(maxsize=1)
def entries():
    canon,compat,prior,new=inventories()
    out=[]
    for r in compat:
        out.append({"id":r["id"],"alei":r["canonical_spelling"],"tr":r["gloss_tr"],
                    "en":r.get("semantic_anchor_en","").replace("_"," "),
                    "english_status":"source_semantic_anchor","part_of_speech":r["part_of_speech"],
                    "status":r["status"],"authority":"working_standard" if r["status"] not in {"legacy_alias","historical_v1_pending"} else "compatibility",
                    "provenance":r.get("provenance")})
    for r in prior+new+candidates():
        for op,s in proposed_forms(r).items():
            # Inflection surfaces are available in the entry, not counted as
            # distinct lexical senses.
            if op not in {"root","verb","quality"}: continue
            out.append({"id":r["id"]+":"+op,"alei":r["form"] if op=="root" else s,
                        "tr":r["gloss_tr"],"en":r["gloss_en"],
                        "english_status":"project_ai_gloss","part_of_speech":op,
                        "status":"experimental_candidate","authority":"proposal",
                        "domain":r["domain"],"definition_tr":r["definition_tr"],
                        "derivation":op,"forms":proposed_forms(r),"provenance":{"candidate_id":r["id"]}})
    return out

def search(query,language="all",include_proposals=True,limit=30):
    if not isinstance(query,str) or not query.strip() or len(query)>256 or language not in {"all","alei","tr","en"} or type(limit) is not int or not 1<=limit<=100:
        raise ValueError("Expected bounded search, language and limit.")
    q=fold(query); exact_alei=normalize(query.strip()); found=[]
    for e in entries():
        if not include_proposals and e["authority"]=="proposal": continue
        fields=["alei","tr","en"] if language=="all" else [language]
        scores=[]
        for k in fields:
            a=fold(e[k])
            if k=="alei" and normalize(e[k])==exact_alei: scores.append(0)
            elif a==q: scores.append(1)
            elif a.startswith(q+" "): scores.append(2)
            elif re.search(r"(?<!\w)"+re.escape(q)+r"(?!\w)",a): scores.append(3)
            elif len(q)>=3 and q in a: scores.append(4)
        if scores: found.append((min(scores),e))
    found.sort(key=lambda x:(x[0],x[1]["authority"]=="proposal",normalize(x[1]["alei"]),x[1]["id"]))
    return {"query":query,"language":language,"count":len(found),"results":[e for _,e in found[:limit]],
            "independent_semantic_validation":False,"not_a_translator":True}

def pronunciation(word):
    from .phonology import phonology_profile
    p=phonology_profile(word)
    hits=[e for e in entries() if normalize(e["alei"])==normalize(word.strip())]
    return {**p,"dictionary_entries":[{"id":e["id"],"authority":e["authority"]} for e in hits],
            "experimental_candidate":any(e["authority"]=="proposal" for e in hits),
            "audio_generated":False,"full_ipa":False}

def audit():
    canon,compat,prior,new=inventories()
    earlier=prior+new; added=candidates()
    exact={normalize(x["canonical_spelling"]) for x in compat}
    older={normalize(x["candidate_spelling"]) for x in read("proposed-lexemes.jsonl")}
    markers=ALL_MARKERS|ALL_OPERATORS|{w for name,_,_,_ in UNITS.values() for w in name.split()}
    reserved=exact|older|markers|{f for x in earlier for f in proposed_forms(x).values()}
    roots=[normalize(x["canonical_spelling"]) for x in canon if x["part_of_speech"]=="root"]
    reserved|={a+b for a in roots for b in roots}
    for x in compat:
        s=normalize(x["canonical_spelling"]); ops=["object","plural","plural_object"]
        if x["part_of_speech"]=="root": ops+=["verb"]+([] if s[-1] in VOWELS else ["quality"])
        reserved.update(proposed_forms({"form":s,"licensed_operations":ops}).values())
    universe=exact|older|markers|{normalize(x["form"]) for x in earlier+added}
    issues=[]; seen=set()
    if len({x["id"] for x in earlier+added})!=len(earlier+added) or len({x["concept"] for x in earlier+added})!=len(earlier+added): issues.append("Duplicate proposal ID/concept.")
    for x in added:
        s=normalize(x["form"])
        if x["owner_adopted"] is not False or x["status"]!="experimental_candidate" or x["base_version"]!="1.1.0": issues.append("Authority: "+s)
        if any(normalize(w) not in universe for w in x["contrast"]): issues.append("Contrast: "+s)
        if min(distance(s,w) for w in universe-{s})<2: issues.append("Near form: "+s)
        for f in proposed_forms(x).values():
            if f in reserved|seen: issues.append("Collision: "+f)
            if validate(f): issues.append("Orthography: "+f)
            seen.add(f)
    return {"profile":PROFILE,"official_roots":len(roots),"previous_proposals":len(earlier),
            "new_proposals":len(added),"total_root_inventory":len(roots)+len(earlier)+len(added),
            "domains":dict(Counter(x["domain"] for x in added)),
            "candidate_form_origins":dict(Counter(x["form_origin"] for x in added)),
            "dictionary_entries":len(entries()),"new_action_frames":len(extension()[2]),
            "issues":issues,"owner_adopted":False,"independent_review":False,
            "limitations":["Written screening only; no acoustic or independent semantic review.",
                           "English source anchors are not a complete English translation.",
                           "Generated alternatives are individually proposed, not adopted."]}
