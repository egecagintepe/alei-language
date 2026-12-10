"""Controlled surface robustness and bounded semantic-to-Alei construction."""
from collections import Counter
from .l19_bench import cases,interpret,score
from .l18_lexicon import extension,message
from . import l16_grammar as grammar
from .lexicon import normalize
from .morphology import object_form
from .l10_grammar import TENSE,ASPECT

def robustness(rows=None):
    rows=cases() if rows is None else rows
    selected=[r for r in rows if r["mode"]=="message" and '"' not in r["alei"]]
    results={}
    for name,transform,expect in (
        ("extra_whitespace",lambda s:"  "+"   ".join(s.split())+"  ","same"),
        ("alei_uppercase",lambda s:s.replace("i","İ").replace("ı","I").upper(),"same"),
        ("missing_sentence_ending",lambda s:s[:-1],"reject"),
        ("unknown_token_appended",lambda s:s[:-1]+" xqz"+s[-1],"reject"),
    ):
        total=Counter(); failures=[]
        for row in selected:
            mode=row["mode"]; fields=sorted(row["gold"])
            altered=transform(row["alei"])
            actual=interpret(altered,mode,fields)
            if expect=="same":
                ok=actual==interpret(row["alei"],mode,fields)
            else:ok=actual.get("status")=="rejected"
            total["cases"]+=1;total["expected_behavior"]+=ok
            if not ok:failures.append({"id":row["id"],"input":altered,"actual":actual})
        results[name]={"expectation":expect,**dict(total),"failures":failures}
    return {"method":"controlled_perturbations_of_public_messages","results":results,
            "semantic_robustness_verified":False,"independent_evaluation":False,
            "limitations":["Same projected fields are not full semantic equivalence.",
                           "Missing punctuation and unknown tokens are rejection tests, not a correction benchmark."]}

def construct(spec):
    """Construct a selected SVO/SOV verb clause; never guess unexpressed roles."""
    expected={"subject","predicate","object","tense","aspect","negated","order","speech_act"}
    if not isinstance(spec,dict) or set(spec)!=expected:raise ValueError("Explicit complete clause contract required.")
    s,p,o=spec["subject"],spec["predicate"],spec["object"]
    if any(not isinstance(x,str) or x!=normalize(x) or not x or any(c.isspace() for c in x) for x in (s,p)) or o is not None and (not isinstance(o,str) or o!=normalize(o) or not o or any(c.isspace() for c in o)):
        raise ValueError("Expected normalized lexical heads.")
    if spec["tense"] not in TENSE or spec["aspect"] not in ASPECT or type(spec["negated"]) is not bool or spec["order"] not in {"SVO","SOV","SV"} or spec["speech_act"] not in {"assertion","polar_question"}:
        raise ValueError("Unsupported clause features.")
    if (o is None)!=(spec["order"]=="SV"):raise ValueError("Object and order disagree.")
    with grammar.lexical_extension(*extension()):
        if s not in grammar.active_nouns() or s in grammar.WH_HEADS or o is not None and (o not in grammar.active_nouns() or o in grammar.WH_HEADS) or p not in grammar.active_frames():
            raise ValueError("Unknown or unframed lexical head.")
        markers=[x for x in ("ne" if spec["negated"] else "",TENSE[spec["tense"]],ASPECT[spec["aspect"]]) if x]
        words=[s]+([object_form(o)] if spec["order"]=="SOV" else [])+markers+[p]+([object_form(o)] if spec["order"]=="SVO" else [])
        text=" ".join(words)+(" le?" if spec["speech_act"]=="polar_question" else ".")
        result=message(text)
    t=result["tree"]
    actual={"subject":t["subject"]["head"],"predicate":t["predicate"],"object":t["object"]["head"] if t["object"] else None,
            "tense":t["tense"],"aspect":t["aspect"],"negated":t["negated"],"order":t["order"],"speech_act":result["speech_act"]}
    if actual!=spec:raise ValueError("Clause round trip did not preserve contract.")
    return {"alei":text,"contract":actual,"roundtrip_verified":True,"free_form_translation":False,
            "truth_verified":False,"execution_authorized":False,"owner_adopted":False}
