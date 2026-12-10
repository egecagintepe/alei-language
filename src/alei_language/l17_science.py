"""Proposed spoken unit names, exact conversions and dimension-checked equations.

Names are international-style loans in an experimental registry, except the
source time words. They are not added to the official lexicon. Symbol case is
preserved. Temperature conversion distinguishes absolute from differences.
"""
from fractions import Fraction as F
from .lexicon import normalize
from .l17_numbers import encode, decode
from .orthography import validate
from .l16_lexicon import inventories, ALL_MARKERS
from .l9_lexicon import proposed_forms
from .l14_lexicon import read
from .l15_science import UNITS as OLD_UNITS, QUANTITIES as OLD_QUANTITIES

# Base symbol, proposed spoken base name, quantity, multiplier, additive offset.
BASES={
 "m":("metar","length",F(1),F(0)), "s":("sülav","time",F(1),F(0)),
 "min":("fimar","time",F(60),F(0)), "h":("saat","time",F(3600),F(0)),
 "g":("gram","mass",F(1,1000),F(0)), "A":("amper","electric_current",F(1),F(0)),
 "V":("volt","voltage",F(1),F(0)), "Ω":("om","resistance",F(1),F(0)),
 "W":("vat","power",F(1),F(0)), "J":("jul","energy",F(1),F(0)),
 "Hz":("herz","frequency",F(1),F(0)), "N":("nevton","force",F(1),F(0)),
 "K":("kelvin","thermodynamic_temperature",F(1),F(0)),
 "°C":("selsiyus","thermodynamic_temperature",F(1),F(27315,100)),
 "C":("kulon","electric_charge",F(1),F(0)),
}
PREFIX={"m":("mili",F(1,1000)),"c":("senti",F(1,100)),"k":("kilo",F(1000))}
UNITS=dict(BASES)
for prefix,base in (("m","m"),("c","m"),("k","m"),("k","g"),("m","g"),("m","A"),("m","V"),("k","Ω"),("m","W"),("k","J"),("k","Hz"),("m","C")):
    word,kind,factor,offset=BASES[base]; p,scale=PREFIX[prefix]
    UNITS[prefix+base]=(p+" "+word,kind,factor*scale,offset)
SPOKEN={v[0]:k for k,v in UNITS.items()}
QUANTITIES={**OLD_QUANTITIES,"şevüla":"electric_charge"}
# Explicit dimensional products, no arbitrary unit algebra or inferred formula.
EQUATIONS={
 "ohm":("voltage","electric_current","resistance"),
 "power":("power","voltage","electric_current"),
 "energy":("energy","power","time"),
 "charge":("electric_charge","electric_current","time"),
}

def exact(q): return {"numerator":str(q.numerator),"denominator":str(q.denominator)}

def parse(text):
    if not isinstance(text,str) or not 1<=len(text)<=1024: raise ValueError("Expected bounded quantity.")
    words=text.split()
    if len(words)<3: raise ValueError("Expected quantity, number and unit.")
    head=normalize(words[0])
    if head not in QUANTITIES: raise ValueError("Unknown quantity root.")
    if words[-1] in UNITS:
        unit=words[-1]; raw=words[1:-1]
    else:
        matches=[(u,k) for u,k in SPOKEN.items() if normalize(" ".join(words[1:])).endswith(" "+u)]
        if len(matches)!=1: # Prefer longest full suffix; a prefix is part of the unit.
            matches.sort(key=lambda x:len(x[0]),reverse=True)
            if not matches or len(matches)>1 and len(matches[0][0])==len(matches[1][0]): raise ValueError("Unknown or ambiguous spoken unit.")
        u,unit=matches[0]; raw=words[1:len(words)-len(u.split())]
    name,kind,scale,offset=UNITS[unit]
    if kind!=QUANTITIES[head]: raise ValueError("Quantity/unit mismatch.")
    if raw and raw[0]=="-": raw=["ne"]+raw[1:]
    value_kind,decimal=decode(" ".join(raw))
    if value_kind!="number": raise ValueError("Identifier is not a physical quantity.")
    value=F(decimal); si=value*scale+offset
    if kind=="thermodynamic_temperature" and si<0: raise ValueError("Below absolute zero.")
    return {"head":head,"kind":kind,"unit":unit,"decimal":decimal,"value":value,"si":si,
            "spoken":head+" "+encode(decimal)+" "+name}

def report(text,target=None):
    p=parse(text); converted=None
    if target is not None:
        if target not in UNITS: target=SPOKEN.get(normalize(target))
        if target not in UNITS or UNITS[target][1]!=p["kind"]: raise ValueError("Incompatible target unit.")
        _,_,scale,offset=UNITS[target]
        converted={**exact((p["si"]-offset)/scale),"unit":target}
    return {"profile":"alei-l17-science-dev-1","quantity":p["head"],"quantity_type":p["kind"],
            "value_exact":p["decimal"],"unit":p["unit"],"spoken_alei":p["spoken"],
            "conversion":converted,"owner_adopted":False,"measurement_verified":False,
            "unit_names_adopted":False}

def equation(name, left, right):
    if name not in EQUATIONS: raise ValueError("Unknown explicit equation.")
    output,a,b=EQUATIONS[name]; x,y=parse(left),parse(right)
    if (x["kind"],y["kind"])!=(a,b): raise ValueError("Equation operand types/order mismatch.")
    result=x["si"]*y["si"]
    unit={"voltage":"V","power":"W","energy":"J","electric_charge":"C"}[output]
    return {"profile":"alei-l17-science-dev-1","equation":name,
            "left":report(left),"right":report(right),"result":{**exact(result),"unit":unit},
            "measurement_verified":False,"owner_adopted":False}

def name_audit():
    _,compat,prior,new=inventories()
    reserved={normalize(x["canonical_spelling"]) for x in compat}|ALL_MARKERS
    reserved|={f for x in prior+new for f in proposed_forms(x).values()}
    reserved|={normalize(x["candidate_spelling"]) for x in read("proposed-lexemes.jsonl")}
    expected={"sülav","fimar"}
    words={w for name,_,_,_ in UNITS.values() for w in name.split()}
    return {"unit_count":len(UNITS),"unit_name_words":sorted(words),
            "source_time_words":sorted(expected),"unresolved_collisions":sorted((words&reserved)-expected),
            "orthographic_issues":{w:validate(w) for w in words if validate(w)},
            "owner_adopted":False}
