"""Exact mathematics research notation over existing Alei numerals.

ASCII arithmetic symbols are notation, not adopted spoken morphemes.
Only a single binary expression is supported. Values use exact fractions;
no eval, floating point, inferred units, or implicit conversion.
"""
from fractions import Fraction
from .lexicon import normalize
from .numerals import decode_number, encode_number

UNITS={"sülav":"time","fimar":"time","rülam":"time","üravi":"calendar_time","lüman":"calendar_time"}
OPERATORS={"+","-","*","/","=","<",">"}


def operand(text):
    words=text.split()
    if not words: raise ValueError("Missing operand.")
    unit=words.pop() if words[-1] in UNITS else None
    sign=-1 if words and words[0]=="-" else 1
    if sign==-1: words.pop(0)
    decimal=decode_number(" ".join(words))
    # Keep spelling and scale even though arithmetic uses an exact rational.
    return {"decimal_exact":("-" if sign==-1 else "")+decimal,"unit":unit}


def value(item):
    return Fraction(item["decimal_exact"])


def render_operand(item):
    d=item["decimal_exact"]
    return ("- " if d.startswith("-") else "")+encode_number(d.lstrip("-"))+(" "+item["unit"] if item["unit"] else "")


def report(text):
    if not isinstance(text,str) or not 1<=len(text)<=2048:
        raise ValueError("Expected bounded expression.")
    words=normalize(text).split()
    # A leading minus on either operand is a sign; the first other operator
    # is the binary boundary. Operand decoding rejects additional operators.
    indices=[i for i,w in enumerate(words) if w in OPERATORS and i!=0]
    if not indices: raise ValueError("Expected one binary operator.")
    i=indices[0]; op=words[i]
    left,right=operand(" ".join(words[:i])),operand(" ".join(words[i+1:]))
    a,b=value(left),value(right)
    u,v=left["unit"],right["unit"]
    result_unit=None
    if op in {"+","-","=","<",">"}:
        if u!=v: raise ValueError("Additive/comparison operands require identical explicit units.")
        result_unit=u
    elif op=="*":
        if u and v: raise ValueError("Compound units unsupported.")
        result_unit=u or v
    elif op=="/":
        if b==0: raise ValueError("Division by zero.")
        if v and u!=v: raise ValueError("Inverse or mixed units unsupported.")
        result_unit=None if v else u
    if op in {"=","<",">"}:
        exact={"boolean":{"=":a==b,"<":a<b,">":a>b}[op]}
    else:
        q={"+":lambda:a+b,"-":lambda:a-b,"*":lambda:a*b,"/":lambda:a/b}[op]()
        exact={"numerator":str(q.numerator),"denominator":str(q.denominator),"unit":result_unit}
    return {"profile":"alei-l13-math-dev-1","notation":"experimental_symbolic",
            "normalized_expression":render_operand(left)+" "+op+" "+render_operand(right),
            "left":left,"right":right,"operator":op,"result":exact,
            "owner_adopted":False,"implicit_unit_conversion":False,
            "measurement_verified":False}
