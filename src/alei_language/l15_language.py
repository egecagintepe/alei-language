"""L15 integration laboratory: bounded grammar, quantity scope and pragmatic labels.

This composes existing profiles without mutating their lexicons. Prefix labels
are experimental written annotations, not adopted spoken evidential particles.
"""
from decimal import Decimal
from .lexicon import normalize
from . import l13_grammar as core, l14_expression as modern
from .l14_quantity import QUANTIFIERS, quantity
from .numerals import decode_number, encode_number
from .morphology import object_form

SOURCES={"liren":"claimed_observation","tiren":"claimed_hearing",
         "lüminen":"claimed_inference","neyrek":"expressed_doubt"}
SOCIAL={"alei!":"greeting","elai!":"thanks","lanei!":"acknowledgment",
        "varei!":"farewell","sürai!":"apology","ei.":"affirmation","nai.":"negation"}
PROFILE="alei-l15-dev-1"


def _check_modern_frame(c):
    if c["verb"] in modern.FRAMES:
        obj=c["object"]
        if obj is None or obj["head"] not in modern.HEADS[c["verb"]]:
            raise ValueError("Object outside selected modern semantic frame.")
    if c["complement"] is not None:
        _check_modern_frame(c["complement"])


def _base(text):
    """Choose a bounded branch. Never silently treat a failed typed frame as valid."""
    if text in SOCIAL:
        return {"kind":"social","speech_act":SOCIAL[text],"normalized_alei":text}
    polite=text.startswith("şira, ")
    body=text[len("şira, "):] if polite else text
    if body.endswith("!") or (polite and body.endswith(".")):
        words=body[:-1].split()
        clause=core.decode_clause(" ".join(words),depth=1)
        if clause["subject"] not in (None,"sai","saina"):
            raise ValueError("Imperative requires omitted or second-person subject.")
        if clause["complement"] is not None:
            raise ValueError("Nested imperative complements not yet supported.")
        _check_modern_frame(clause)
        return {"kind":"imperative","polite":polite,"clause":clause,
                "addressee":"unspecified" if clause["subject"] is None else clause["subject"],
                "normalized_alei":text}
    if polite:
        raise ValueError("Rica prefix requires imperative syntax.")
    try:
        parsed=modern.report(text)
    except ValueError:
        parsed=None
    if parsed is not None:
        return {"kind":"modern_expression","analysis":parsed,"normalized_alei":text}
    parsed=core.report(text)
    # Measurement has a deliberately stricter typed L14 interpretation.
    for key,c in parsed["message"].items():
        if key!="kind": _check_modern_frame(c)
    return {"kind":"compositional","analysis":parsed,"normalized_alei":text}


def _with_quantity(text):
    # One explicit quantified direct-object phrase. No inference from bare
    # cardinals; scope is retained at a specific AST path.
    words=text.split()
    indices=[i for i,w in enumerate(words) if w in QUANTIFIERS.values()]
    if not indices: return _base(text)
    if len(indices)!=1: raise ValueError("Only one explicit quantity per sentence is supported.")
    i=indices[0]
    matches=[]
    for end in range(i+3,min(len(words),i+10)+1):
        last=words[end-1]
        punctuation=last[-1:] if last[-1:] in {".",",","!","?"} else ""
        phrase=" ".join(words[i:end-1]+[last[:-1] if punctuation else last])
        try:
            q=quantity(phrase)
            if q["case"]!="object": continue
            bare=object_form(q["head"])
            stripped=" ".join(words[:i]+[bare+punctuation]+words[end:])
            analysis=core.report(stripped)
            paths=[]
            def walk(c,path):
                obj=c["object"]
                if obj is not None and obj["head"]==q["head"] and all(obj[k] is None for k in ("possessor","quality","count")) and not obj["plural"]:
                    paths.append(path+".object")
                if c["complement"] is not None:
                    walk(c["complement"],path+".complement")
            for key,c in analysis["message"].items():
                if key!="kind": walk(c,key)
            if len(paths)!=1: continue
            # Verify that the bare marked object occurs only once in the
            # stripped text; otherwise scope might be attached to the wrong one.
            if sum(w.rstrip(".,!?")==bare for w in stripped.split())!=1: continue
            _base(stripped)
            matches.append({"kind":"quantified_message","analysis":analysis,
                            "quantity":q,"quantity_scope":paths[0],
                            "normalized_alei":text})
        except ValueError:
            continue
    if len(matches)!=1: raise ValueError("Unsupported or ambiguous quantity scope.")
    return matches[0]


def report(text):
    if not isinstance(text,str) or not 1<=len(text)<=2048:
        raise ValueError("Expected bounded message.")
    text=" ".join(normalize(text).split())
    source=None; probability=None; body=text
    if ": " in text:
        prefix,body=text.split(": ",1)
        if prefix in SOURCES:
            source=SOURCES[prefix]
        elif prefix.startswith("veyrim "):
            probability=decode_number(prefix[7:])
            if not Decimal("0")<=Decimal(probability)<=Decimal("1"):
                raise ValueError("Probability must be between zero and one.")
            if prefix!="veyrim "+encode_number(probability):
                raise ValueError("Non-normalized probability label.")
        else: raise ValueError("Unsupported information-source annotation.")
        if ":" in body: raise ValueError("Multiple information annotations unsupported.")
    parsed=_with_quantity(body)
    if (source is not None or probability is not None) and (parsed["kind"] in {"imperative","social"} or body.endswith("?")):
        raise ValueError("Information annotations attach only to propositions.")
    return {"profile":PROFILE,"normalized_alei":text,"analysis":parsed,
            "information_annotation":{"source":source,"probability":probability},
            "annotation_scope":"whole_proposition" if source is not None or probability is not None else None,
            "owner_adopted":False,"truth_verified":False,"source_verified":False,
            "referents_resolved":False,"execution_authorized":False,"consent_verified":False,
            "independent_semantic_validation":False}
