"""Exact large-number and digit-identifier proposal.
Canonical numeral codec remains unchanged. dai introduces digitwise decimal
numbers; joi introduces opaque digit identifiers, never quantities.
"""
import re
from .lexicon import normalize
from .numerals import DIGITS,DIGIT_VALUES,encode_number,decode_number

LIMIT=64

def encode(value,kind="number"):
    if not isinstance(value,str): raise ValueError("Exact string required.")
    if kind=="identifier":
        if not re.fullmatch(r"[0-9]{1,64}",value): raise ValueError("Expected 1–64 identifier digits.")
        return "joi "+" ".join(DIGITS[int(d)] for d in value)
    if kind!="number" or not re.fullmatch(r"-?(?:0|[1-9][0-9]{0,63})(?:\.[0-9]{1,64})?",value):
        raise ValueError("Expected exact decimal string with bounded digits.")
    neg=value.startswith("-"); unsigned=value[1:] if neg else value
    integer,_,fraction=unsigned.partition(".")
    if len(integer)<=4:
        spoken=encode_number(unsigned)
    else:
        spoken="dai "+" ".join(DIGITS[int(d)] for d in integer)
        if fraction: spoken+=" pada "+" ".join(DIGITS[int(d)] for d in fraction)
    return ("ne " if neg else "")+spoken

def decode(text):
    if not isinstance(text,str) or not 1<=len(text)<=2048: raise ValueError("Expected bounded numeral.")
    words=normalize(text).split()
    if not words: raise ValueError("Missing numeral.")
    if words[0]=="joi":
        digits=words[1:]
        if not 1<=len(digits)<=LIMIT or any(d not in DIGIT_VALUES for d in digits):
            raise ValueError("Invalid identifier.")
        return "identifier","".join(str(DIGIT_VALUES[d]) for d in digits)
    neg=words[0]=="ne"
    if neg: words=words[1:]
    if not words: raise ValueError("Missing digits.")
    if words[0]=="dai":
        words=words[1:]
        if words.count("pada")>1: raise ValueError("Multiple decimal boundaries.")
        i=words.index("pada") if "pada" in words else len(words)
        a,b=words[:i],words[i+1:]
        if not 1<=len(a)<=LIMIT or i<len(words) and not 1<=len(b)<=LIMIT:
            raise ValueError("Digit bounds exceeded.")
        if any(d not in DIGIT_VALUES for d in a+b) or len(a)>1 and a[0]=="zui":
            raise ValueError("Noncanonical decimal digits.")
        v="".join(str(DIGIT_VALUES[d]) for d in a)
        if b: v+="."+"".join(str(DIGIT_VALUES[d]) for d in b)
    else: v=decode_number(" ".join(words))
    return "number",("-" if neg else "")+v

def report(text,direction="decode",kind="number"):
    if direction=="encode":
        spoken=encode(text,kind); kind,value=decode(spoken)
    elif direction=="decode":
        kind,value=decode(text); spoken=encode(value,kind)
    else: raise ValueError("Unknown direction.")
    return {"profile":"alei-l17-number-dev-1","kind":kind,"exact":value,"spoken_alei":spoken,
            "arithmetic_allowed":kind=="number","owner_adopted":False}
