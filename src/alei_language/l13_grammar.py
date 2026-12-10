"""L13 compositional core: combine L10 clause links and L12 noun phrases.

The L12 parser is reused for leaf clauses. SOV is an explicit focus order.
Only one outer relation is supported; nested ke clauses have their own order.
No automatic fallback to an experimental rule is performed.
"""
from .lexicon import normalize
from . import l12_grammar as base
from .l10_grammar import LINKS

PROFILE = "alei-l13-dev-1"
KEYS = base.CLAUSE_KEYS | {"order"}
MAX_LENGTH = 2048


def encode_clause(c, depth=0):
    if depth >= base.MAX_DEPTH:
        raise ValueError("Complement nesting limit exceeded.")
    base.fields(c, KEYS)
    order = base.member(c["order"], ("SVO", "SOV", "SV"))
    comp = c["complement"]
    raw = {k:v for k,v in c.items() if k != "order"}
    if comp is not None:
        if order != "SV" or c["verb"] not in base.MODALS or c["object"] is not None or c["adjunct"] is not None:
            raise ValueError("Complement requires a modal SV matrix in this profile.")
        if depth == 0 and c["subject"] is None:
            raise ValueError("Root subject required.")
        if c["subject"] is not None:
            base.member(c["subject"],base.SUBJECTS)
        verb = base.member(c["verb"],base.MODALS)
        t = base.TENSE[base.member(c["tense"],base.TENSE)]
        a = base.ASPECT[base.member(c["aspect"],base.ASPECT)]
        if type(c["negated"]) is not bool:
            raise ValueError("Negation must be boolean.")
        words = [c["subject"],"ne" if c["negated"] else "",t,a,verb]
        return " ".join(x for x in words if x) + " ke " + encode_clause(comp,depth+1)
    text = base.encode_clause(raw,depth)
    obj = c["object"]
    if obj is None:
        if order != "SV": raise ValueError("Objectless clause requires SV.")
        return text
    if order == "SV": raise ValueError("Explicit object requires SVO or SOV.")
    if order == "SVO": return text
    subject = c["subject"]
    adj = c["adjunct"]
    group = [x for x in ("ne" if c["negated"] else "",base.TENSE[c["tense"]],
                         base.ASPECT[c["aspect"]],c["verb"]) if x]
    words = ([subject] if subject else []) + [base.encode_np(obj,"object")] + group
    if adj is not None:
        words += [base.encode_np(adj["np"]),adj["relation"]]
    return " ".join(words)


def decode_clause(text,depth=0):
    if depth >= base.MAX_DEPTH:
        raise ValueError("Complement nesting limit exceeded.")
    text = " ".join(normalize(text).split())
    if not text: raise ValueError("Empty clause.")
    if " ke " in text:
        prefix,tail=text.split(" ke ",1)
        words=prefix.split()
        subject=words.pop(0) if words and words[0] in base.SUBJECTS else None
        neg=bool(words and words[0]=="ne")
        if neg: words.pop(0)
        t,a="unmarked","unmarked"
        for val,marker in base.TENSE.items():
            if marker and words and words[0]==marker: t=val; words.pop(0); break
        for val,marker in base.ASPECT.items():
            if marker and words and words[0]==marker: a=val; words.pop(0); break
        if len(words)!=1 or words[0] not in base.MODALS:
            raise ValueError("Unknown complement matrix.")
        result=dict(subject=subject,verb=words[0],tense=t,aspect=a,negated=neg,
                    object=None,adjunct=None,complement=decode_clause(tail,depth+1),order="SV")
        if encode_clause(result,depth)!=text: raise ValueError("Non-normalized complement.")
        return result
    matches=[]
    try:
        c=base.decode_clause(text,depth)
        matches.append({**c,"order":"SVO" if c["object"] is not None else "SV"})
    except ValueError:
        pass
    words=text.split()
    # A subordinate SOV clause can start with a possessor, not a subject.
    start=1 if words[0] in base.SUBJECTS and not (depth>0 and len(words)>1 and words[1]=='ri') else 0
    # Move a possible focused object behind the finite verb, before the adjunct.
    # The base leaf parser still checks all lexical and structural restrictions.
    for end in range(start+1,min(start+5,len(words)-1)+1):
        try:
            obj=base.decode_np(" ".join(words[start:end]),"object")
        except ValueError:
            continue
        tail=words[end:]
        pred=0
        while pred<len(tail) and tail[pred] in {"ne","da","va","du","fa","su"}:
            pred+=1
        if pred>=len(tail): continue
        reordered=words[:start]+tail[:pred+1]+words[start:end]+tail[pred+1:]
        try:
            c=base.decode_clause(" ".join(reordered),depth)
            if c["object"]!=obj: continue
            candidate={**c,"order":"SOV"}
            if encode_clause(candidate,depth)==text and candidate not in matches:
                matches.append(candidate)
        except ValueError:
            continue
    if len(matches)!=1: raise ValueError("Unsupported or ambiguous clause.")
    return matches[0]


def encode(message):
    if not isinstance(message,dict): raise ValueError("Expected message.")
    kind=base.member(message.get("kind"),("assertion","question","conditional",*LINKS))
    if kind in ("assertion","question"):
        base.fields(message,{"kind","clause"})
        result=encode_clause(message["clause"])+(" le?" if kind=="question" else ".")
    elif kind=="conditional":
        base.fields(message,{"kind","antecedent","consequent"})
        result="şe "+encode_clause(message["antecedent"])+", "+encode_clause(message["consequent"])+"."
    else:
        base.fields(message,{"kind","left","right"})
        result=encode_clause(message["left"])+" "+LINKS[kind]+" "+encode_clause(message["right"])+"."
    if len(result)>MAX_LENGTH: raise ValueError("Message too long.")
    return result


def decode(text):
    if not isinstance(text,str) or not 1<=len(text)<=MAX_LENGTH: raise ValueError("Expected bounded message.")
    text=" ".join(normalize(text).split())
    if text.endswith(" le?"):
        result={"kind":"question","clause":decode_clause(text[:-4])}
    elif not text.endswith("."):
        raise ValueError("Missing sentence ending.")
    elif text.startswith("şe "):
        parts=text[3:-1].split(", ")
        if len(parts)!=2: raise ValueError("Expected one conditional boundary.")
        result={"kind":"conditional","antecedent":decode_clause(parts[0]),"consequent":decode_clause(parts[1])}
    else:
        links=[(k,v) for k,v in LINKS.items() if " "+v+" " in text]
        if len(links)>1: raise ValueError("Mixed outer links unsupported.")
        if links:
            kind,marker=links[0]
            parts=text[:-1].split(" "+marker+" ")
            if len(parts)!=2: raise ValueError("Expected two linked clauses.")
            result={"kind":kind,"left":decode_clause(parts[0]),"right":decode_clause(parts[1])}
        else:
            result={"kind":"assertion","clause":decode_clause(text[:-1])}
    if encode(result)!=text: raise ValueError("Outside normalized profile.")
    return result


def report(text):
    message=decode(text)
    slots={}; unexpressed=[]; experimental=set()
    def walk(c,path):
        frame=base.VERBS.get(c["verb"],("Experiencer",None))
        if c["verb"] in base.EXPERIMENTAL: experimental.add(c["verb"])
        if c["subject"] is None: unexpressed.append(path+".subject")
        else: slots[path+"."+frame[0]]=c["subject"]
        if c["complement"] is not None:
            walk(c["complement"],path+".complement")
        elif frame[1]:
            if c["object"] is None: unexpressed.append(path+".object")
            else: slots[path+"."+frame[1]]=c["object"]
        if c["adjunct"]:
            slots[path+".adjunct."+c["adjunct"]["relation"]]=c["adjunct"]["np"]
        for np in (c["object"],c["adjunct"]["np"] if c["adjunct"] else None):
            if np: experimental.update({np["head"],np["quality"]}&base.EXPERIMENTAL)
    for key,c in message.items():
        if key!="kind": walk(c,key)
    return {"profile":PROFILE,"message":message,"normalized_alei":encode(message),
            "explicit_role_slots":slots,"unexpressed_arguments":unexpressed,
            "experimental_words":sorted(experimental),"owner_adopted":False,
            "referents_resolved":False,"execution_authorized":False,
            "independent_semantic_validation":False}
