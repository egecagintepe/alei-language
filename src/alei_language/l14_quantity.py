"""Experimental spoken quantity and arithmetic constructions.

New particles are proposals only. They are not loaded into the standard
lexicon and are not inferred from ambiguous ordinary text.
"""
from .lexicon import normalize
from .numerals import encode_number, decode_number
from .l12_grammar import NOUNS
from .l13_math import report as math_report
from .l14_lexicon import read
from .morphology import object_form

QUANTIFIERS={"exact":"döy","minimum":"bey","maximum":"hüy","ordinal":"gö"}
OPERATORS={"add":"veş","subtract":"dör","multiply":"güy","divide":"jüm","equal":"hös"}
SYMBOLS={"add":"+","subtract":"-","multiply":"*","divide":"/","equal":"="}
HEADS=NOUNS|{normalize(r["form"]) for r in read("l14-candidates.jsonl") if "object" in r["licensed_operations"]}


def _count(value):
    if not isinstance(value,str):
        raise ValueError("Expected canonical integer string.")
    text=encode_number(value)
    if decode_number(text)!=value or "." in value:
        raise ValueError("Expected integer 0–9999.")
    return text


def encode_quantity(kind,count,head,case="plain"):
    if not isinstance(kind,str) or kind not in QUANTIFIERS:
        raise ValueError("Unknown quantity kind.")
    if not isinstance(head,str) or head not in HEADS or case not in ("plain","object"):
        raise ValueError("Unknown noun or case.")
    number=_count(count)
    if kind=="ordinal" and count=="0":
        raise ValueError("Ordinal rank starts at one in this profile.")
    return QUANTIFIERS[kind]+" "+number+" "+(object_form(head) if case=="object" else head)


def quantity(text):
    if not isinstance(text,str) or not 1<=len(text)<=2048:
        raise ValueError("Expected bounded quantity phrase.")
    words=normalize(text).split()
    inverse={v:k for k,v in QUANTIFIERS.items()}
    if len(words)<3 or words[0] not in inverse:
        raise ValueError("Explicit experimental quantity particle required.")
    kind=inverse[words[0]]
    count=decode_number(" ".join(words[1:-1]))
    matches=[(h,c) for h in HEADS for c in ("plain","object")
             if (object_form(h) if c=="object" else h)==words[-1]]
    if len(matches)!=1:
        raise ValueError("Unknown or ambiguous noun head.")
    head,case=matches[0]
    canonical=encode_quantity(kind,count,head,case)
    if canonical!=" ".join(words): raise ValueError("Non-normalized quantity.")
    return {"profile":"alei-l14-quantity-dev-1","kind":kind,"count":count,
            "head":head,"case":case,"normalized_alei":canonical,
            "owner_adopted":False,"referents_resolved":False,
            "scope":"noun_phrase_only"}


def spoken_math(text):
    if not isinstance(text,str) or not 1<=len(text)<=2048:
        raise ValueError("Expected bounded math expression.")
    words=normalize(text).split()
    inverse={v:k for k,v in OPERATORS.items()}
    indices=[i for i,w in enumerate(words) if w in inverse]
    if len(indices)!=1:
        raise ValueError("Expected one spoken operator.")
    i=indices[0]; kind=inverse[words[i]]
    left,right=" ".join(words[:i])," ".join(words[i+1:])
    # This profile deliberately accepts unsigned, dimensionless operands.
    a,b=decode_number(left),decode_number(right)
    result=math_report(encode_number(a)+" "+SYMBOLS[kind]+" "+encode_number(b))
    return {"profile":"alei-l14-spoken-math-dev-1","operator":kind,
            "normalized_alei":encode_number(a)+" "+OPERATORS[kind]+" "+encode_number(b),
            "left_exact":a,"right_exact":b,"result":result["result"],
            "owner_adopted":False,"unit_support":False}
