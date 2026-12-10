"""L17 scope and voice proposal, built on (not substituted for) L16.

hae/vau are proposed audible scope boundaries. Operators are distinct from
canonical predicate negation, case, tense and postpositions. All are opt-in.
"""
import re
from . import l16_grammar as base
from .lexicon import normalize
from .orthography import validate
from .l16_lexicon import inventories, ALL_MARKERS
from .l14_lexicon import read
from .l9_lexicon import proposed_forms

PROFILE="alei-l17-standardization-dev-1"
OPEN,CLOSE="hae","vau"
QUANT={"sam":"universal","jau":"existential","fau":"exclusive_focus"}
BINARY={"şe":"conditional","şe-el":"concessive","şae":"counterfactual"}
UNARY={"ne":"proposition_negation","nau":"past_experiential_negation"}
PATIENT_VERBS={"falen","dumen","nesalen","sileven","yelaren","yenilen","lümalen","tüsimen","javen","püvelen","feraven","nüselen"}
MIDDLE={"falen","dumen","nesalen"}
NEW_MARKERS={OPEN,CLOSE,"jau","fau","şae","nau","il","jor","jü","dai","joi"}
ALL_OPERATORS=NEW_MARKERS|{"sam","vo","şe-el"}
LINKS=base.LINKS

def marker_audit():
    _,compat,prior,new=inventories()
    reserved={normalize(x["canonical_spelling"]) for x in compat}|ALL_MARKERS
    reserved|={normalize(x["candidate_spelling"]) for x in read("proposed-lexemes.jsonl")}
    reserved|={f for x in prior+new for f in proposed_forms(x).values()}
    return {"proposed":sorted(ALL_OPERATORS),"exact_collisions":sorted(ALL_OPERATORS&reserved),
            "orthographic_issues":{x:validate(x) for x in ALL_OPERATORS if x!="şe-el" and validate(x)},
            "independent_listening_test":False,"owner_adopted":False}

def _groups(tokens,n):
    if len(tokens)!=n or not all(isinstance(x,list) for x in tokens):
        raise ValueError("Explicit bounded groups required.")
    return tokens

def _np(tokens,depth):
    n=base.np(tokens,"plain",depth)
    if n["kind"]!="np" or base.wh(n):
        raise ValueError("Expected a non-interrogative noun phrase.")
    return n

def _ordinary(tokens,depth,gap=False):
    # New operators inside an ordinary leaf must not be accidentally treated
    # as lexical words. L16 brackets remain valid within ordinary leaves.
    node=base.expr(tokens,depth,False,gap)
    return node

def comparative(tokens,depth):
    if tokens.count("peli")!=1 or tokens[-1]!="nera":
        raise ValueError("Expected explicit comparison with nera.")
    i=tokens.index("peli")
    if i<1 or len(tokens)<i+4 or not isinstance(tokens[i+1],str) or tokens[i+1] not in base.active_qualities():
        raise ValueError("Comparison needs a subject, quality and comparator.")
    subject, (neg,tense,aspect)=base.peel(tokens[:i])
    if aspect!="unmarked": raise ValueError("Comparison is a state, not a progressive event.")
    return {"kind":"comparative","subject":_np(subject,depth+1),"quality":tokens[i+1],
            "comparator":_np(tokens[i+2:-1],depth+1),"negated":neg,"tense":tense}

def nominal_focus(tokens,depth,marker):
    if tokens.count(marker)!=1: raise ValueError("One nominal modifier per leaf.")
    i=tokens.index(marker); stripped=tokens[:i]+tokens[i+1:]
    clause=_ordinary(stripped,depth)
    if clause["kind"]!="verb" or clause["complement"] is not None:
        raise ValueError("Nominal focus/approximation requires a simple event.")
    matches=[]
    for slot in ("subject","object"):
        item=clause[slot]
        if not item or item["kind"]!="np": continue
        surface=base.tokenize(base.render_np(item))
        if marker=="el":
            ok=i>=len(surface) and tokens[i-len(surface):i]==surface
        else:
            ok=tokens[i+1:i+1+len(surface)]==surface and item["head"] not in base.PRONOUNS|base.WH_HEADS and item["quantity"] is None
        if ok: matches.append(slot)
    if len(matches)!=1: raise ValueError("Modifier has no unique nominal target.")
    return {"kind":"nominal_modifier","modifier":"additive" if marker=="el" else "approximate_amount",
            "slot":matches[0],"child":clause}

def parse(tokens,depth=0,gap=False):
    base.bounded(depth)
    if not tokens: raise ValueError("Empty scope.")
    if len(tokens)==1 and isinstance(tokens[0],list):
        return parse(tokens[0],depth,gap)
    head=tokens[0]
    if isinstance(head,str) and head in UNARY and len(tokens)>1 and isinstance(tokens[1],list):
        child,=_groups(tokens[1:],1)
        node=parse(child,depth+1,gap)
        if head=="nau":
            if node["kind"]!="verb" or node["tense"]!="past" or node["negated"] or node["aspect"]!="unmarked":
                raise ValueError("Past experiential negation requires a positive simple past event.")
        return {"kind":UNARY[head],"child":node}
    if isinstance(head,str) and head in BINARY and len(tokens)==3 and all(isinstance(x,list) for x in tokens[1:]):
        left,right=tokens[1:]
        return {"kind":BINARY[head],"antecedent":parse(left,depth+1,gap),"consequent":parse(right,depth+1,gap)}
    if isinstance(head,str) and head in QUANT:
        domain,body=_groups(tokens[1:],2)
        domain=_np(domain,depth+1)
        if domain["head"] in base.PRONOUNS or domain["quantity"] or domain["relative"]:
            raise ValueError("Binder domain must be a non-pronominal unquantified nominal.")
        # A single explicit subject/object placeholder, no implicit binding.
        clause=_ordinary(body,depth+1,True)
        if clause["kind"]!="verb" or base.gaps(clause)!=1 or clause["complement"] is not None:
            raise ValueError("Binder requires one gap in a simple event clause.")
        if not any(x is not None and x["kind"]=="gap" for x in (clause["subject"],clause["object"])):
            raise ValueError("Binder must target the subject or direct object.")
        return {"kind":"quantified","quantifier":QUANT[head],"domain":domain,"body":clause}
    if head in ("vo","il"):
        groups=tokens[1:]
        if len(groups) not in (1,2) or not all(isinstance(x,list) for x in groups):
            raise ValueError("Voice requires one event group and optional explicit passive agent group.")
        if head=="vo" and len(groups)!=1: raise ValueError("Middle has no expressed agent.")
        clause=_ordinary(groups[0],depth+1)
        allowed=MIDDLE if head=="vo" else PATIENT_VERBS
        if clause["kind"]!="verb" or clause["predicate"] not in allowed or clause["object"] is not None or clause["complement"] is not None or clause["subject"] is None:
            raise ValueError("Unsupported patient-subject voice frame.")
        # Keep grammatical shape distinct from semantic interpretation.
        patient=clause["subject"]
        agent=_np(groups[1],depth+1) if len(groups)==2 else None
        event={k:v for k,v in clause.items() if k not in ("subject","subject_role","object","object_role","order")}
        return {"kind":"voice","voice":"middle" if head=="vo" else "passive",
                "patient":patient,"agent":agent,"event":event,"agent_unexpressed":head=="il" and agent is None}
    if head=="jü":
        body,=_groups(tokens[1:],1)
        event=_ordinary(body,depth+1)
        if depth!=0 or event["kind"]!="verb" or event["subject"] is None or event["subject"].get("head")!="meina" or event["tense"]!="unmarked":
            raise ValueError("Hortative requires an explicit we-subject and unmarked tense.")
        return {"kind":"hortative","event":event}
    if head=="jor":
        causer,body=_groups(tokens[1:],2)
        event=_ordinary(body,depth+1)
        if event["kind"]!="verb": raise ValueError("Causative requires an explicit event.")
        return {"kind":"causative","causer":_np(causer,depth+1),"event":event}
    reverse={v:k for k,v in LINKS.items()}
    cuts=[(i,w) for i,w in enumerate(tokens) if isinstance(w,str) and w in reverse]
    if len(cuts)==1:
        i,w=cuts[0]
        return {"kind":reverse[w],"left":parse(tokens[:i],depth+1,gap),"right":parse(tokens[i+1:],depth+1,gap)}
    if "peli" in tokens or "nera" in tokens: return comparative(tokens,depth)
    if "el" in tokens and "mi" in tokens: raise ValueError("Combined nominal modifiers not yet supported.")
    if "el" in tokens: return nominal_focus(tokens,depth,"el")
    if "mi" in tokens: return nominal_focus(tokens,depth,"mi")
    # Standard comma conditional continues to work. A new operator with no
    # explicit group never silently acquires a different meaning.
    if any(isinstance(t,str) and t in ALL_OPERATORS for t in tokens):
        raise ValueError("Operator requires its explicit scoped construction.")
    return _ordinary(tokens,depth,gap)

def render(node):
    def group(x): return "[ "+render(x)+" ]"
    def noun(x): return "[ "+base.render_np(x)+" ]"
    k=node["kind"]
    if k in UNARY.values(): return next(a for a,b in UNARY.items() if b==k)+" "+group(node["child"])
    if k in BINARY.values(): return next(a for a,b in BINARY.items() if b==k)+" "+group(node["antecedent"])+" "+group(node["consequent"])
    if k=="quantified":
        return next(a for a,b in QUANT.items() if b==node["quantifier"])+" "+noun(node["domain"])+" "+group(node["body"])
    if k=="voice":
        c={**node["event"],"subject":node["patient"],"subject_role":"Patient","object":None,"object_role":None,"order":"SV"}
        return ("vo" if node["voice"]=="middle" else "il")+" "+group(c)+(" "+noun(node["agent"]) if node["agent"] else "")
    if k=="causative": return "jor "+noun(node["causer"])+" "+group(node["event"])
    if k=="hortative": return "jü "+group(node["event"])
    if k=="comparative": return " ".join(x for x in (base.render_np(node["subject"]),"ne" if node["negated"] else "",base.TENSE[node["tense"]],"peli",node["quality"],base.render_np(node["comparator"]),"nera") if x)
    if k=="nominal_modifier":
        c=node["child"]; surface=base.render_np(c[node["slot"]]); tokens=base.tokenize(base.render(c)); piece=base.tokenize(surface)
        matches=[i for i in range(len(tokens)-len(piece)+1) if tokens[i:i+len(piece)]==piece]
        if len(matches)!=1 or any(not isinstance(t,str) for t in tokens): raise ValueError("Cannot render ambiguous or grouped focus target.")
        pos=matches[0]+(len(piece) if node["modifier"]=="additive" else 0)
        tokens.insert(pos,"el" if node["modifier"]=="additive" else "mi")
        return " ".join(tokens)
    if k in LINKS: return group(node["left"])+" "+LINKS[k]+" "+group(node["right"])
    return base.render(node)

def _speech_to_written(text):
    pattern=r"(?<!\S)(hae|vau)(?=\s|[.?!,]|$)"
    if not re.search(pattern,text): return text
    if "[" in text or "]" in text: raise ValueError("Do not mix scope notations.")
    return re.sub(pattern,lambda m:"[" if m[0]==OPEN else "]",text)

def report(text):
    if not isinstance(text,str) or not 1<=len(text)<=4096:
        raise ValueError("Expected bounded message.")
    raw=text.strip()
    # The L16 literal-preserving path is retained; no speech transformation
    # within quoted content, and no execution or truth inference.
    if '"' in raw:
        ordinary=base.report(raw)
        if ordinary["speech_act"]!="quotation": raise ValueError("Malformed quotation.")
        return {**ordinary,"profile":PROFILE,"spoken_scope":None}
    normalized=" ".join(normalize(raw).split())
    # Existing everyday, polar/content and imperative grammar remains usable.
    # Extended operators are assertions only until question/command scope is designed.
    normalized=_speech_to_written(normalized)
    words=set(re.findall(r"[\wñŋş]+(?:-[\wñŋş]+)*",normalized))
    extended=bool(words&((ALL_OPERATORS-{OPEN,CLOSE})|{"el","mi","peli","nera"})) or bool(re.search(r"(?:^|\s)ne\s+\[",normalized))
    if not extended:
        ordinary=base.report(normalized)
        written=ordinary["normalized_alei"]
        return {**ordinary,"profile":PROFILE,"spoken_scope":written.replace("[",OPEN).replace("]",CLOSE)}
    if not normalized.endswith("."):
        raise ValueError("Extended scope currently requires an assertion.")
    body=normalized[:-1]
    tree=parse(base.tokenize(body))
    if base.wh(tree): raise ValueError("Interrogative scope outside assertion.")
    written=render(tree)+"."
    return {"profile":PROFILE,"speech_act":"hortative" if tree["kind"]=="hortative" else "assertion","tree":tree,"normalized_alei":written,
            "spoken_scope":written.replace("[",OPEN).replace("]",CLOSE),
            "owner_adopted":False,"truth_verified":False,"source_verified":False,
            "referents_resolved":False,"execution_authorized":False,"consent_verified":False,
            "independent_semantic_validation":False}
