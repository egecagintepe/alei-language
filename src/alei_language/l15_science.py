"""Exact scientific quantity notation; case-sensitive international unit symbols.

No claim about adopted spoken SI names. Conversion is explicit and limited to
same-quantity dimensions; affine temperatures and compound units are excluded.
"""
from fractions import Fraction
from .numerals import decode_number, encode_number
from .lexicon import normalize

UNITS={
    "m":("length",Fraction(1)), "cm":("length",Fraction(1,100)), "mm":("length",Fraction(1,1000)),
    "s":("time",Fraction(1)), "min":("time",Fraction(60)), "h":("time",Fraction(3600)),
    "kg":("mass",Fraction(1)), "g":("mass",Fraction(1,1000)),
    "A":("electric_current",Fraction(1)), "mA":("electric_current",Fraction(1,1000)),
    "V":("voltage",Fraction(1)), "mV":("voltage",Fraction(1,1000)),
    "Ω":("resistance",Fraction(1)), "kΩ":("resistance",Fraction(1000)),
    "W":("power",Fraction(1)), "mW":("power",Fraction(1,1000)),
    "J":("energy",Fraction(1)), "kJ":("energy",Fraction(1000)),
    "Hz":("frequency",Fraction(1)), "kHz":("frequency",Fraction(1000)),
    "N":("force",Fraction(1)), "K":("thermodynamic_temperature",Fraction(1)),
}
QUANTITIES={"feydur":"electric_current","görvem":"voltage","hedram":"resistance",
            "gördan":"mass","gevdur":"power","gördur":"frequency","dovam":"energy",
            "hegor":"force","döşem":"thermodynamic_temperature","tilav":"length","oren":"time"}

def exact(q):
    return {"numerator":str(q.numerator),"denominator":str(q.denominator)}

def report(text,target=None):
    if not isinstance(text,str) or not 1<=len(text)<=1024:
        raise ValueError("Expected bounded scientific quantity.")
    words=text.split()
    if len(words)<3 or words[-1] not in UNITS:
        raise ValueError("Explicit case-sensitive supported unit required.")
    head=normalize(words[0]); unit=words[-1]
    if head not in QUANTITIES or QUANTITIES[head]!=UNITS[unit][0]:
        raise ValueError("Quantity/unit mismatch.")
    raw=words[1:-1]
    negative=raw[0]=="-"
    if negative: raw=raw[1:]
    decimal=decode_number(" ".join(raw))
    signed=("-" if negative else "")+decimal
    value=Fraction(signed)
    if unit=="K" and value<0:
        raise ValueError("Absolute temperature cannot be negative.")
    if target is not None and (not isinstance(target,str) or target not in UNITS or UNITS[target][0]!=UNITS[unit][0]):
        raise ValueError("Explicit conversion requires matching quantity type.")
    converted=None
    if target is not None:
        converted={**exact(value*UNITS[unit][1]/UNITS[target][1]),"unit":target}
    return {"profile":"alei-l15-scientific-dev-1","quantity":head,"quantity_type":QUANTITIES[head],
            "value_exact":signed,"unit":unit,"conversion":converted,
            "normalized_alei":head+" "+("- " if negative else "")+encode_number(decimal)+" "+unit,
            "unit_notation":"international_symbols","owner_adopted":False,
            "measurement_verified":False,"experimental_vocabulary":head not in {"tilav","oren"}}
