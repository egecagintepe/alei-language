"""Human states and selected modern predicates: explicit L14 research profile.

Extends the documented zero-copula pattern (§4.4) to selected candidate
qualities and permits explicit objects for selected new verbal frames.
No inference of consent, identity verification, or real-world truth.
"""
from .lexicon import normalize
from .l10_grammar import SUBJECTS, TENSE, ASPECT
from .l12_grammar import QUALITIES, EXPERIMENTAL as L12_EXPERIMENTAL
from .l14_lexicon import read
from .l9_lexicon import proposed_forms
from .morphology import object_form

CANDIDATES={normalize(r["form"]):proposed_forms(r) for r in read("l14-candidates.jsonl")}
STATES=set(QUALITIES)|{"orami","saeli","melisi","füseni","alisi","feyali","vüreli","nerali","hüreli","müseli","şavali"}|{v["quality"] for v in CANDIDATES.values() if "quality" in v}
FRAMES={
    "aydemen":("Experiencer","ConsentTarget"),
    "dörvalen":("Agent","ClaimedIdentity"),
    "löşaren":("Experiencer","ForgivenPerson"),
    "şevrimen":("Agent","MeasuredQuantity"),
}
HEADS={
    "aydemen":{"lerim","rümal","venar"},
    "dörvalen":{"sima","işar"},
    "löşaren":set(SUBJECTS),
    "şevrimen":{"feydur","görvem","hedram","gördan","gevdur","gördur","döşem","dovam","hegor"},
}
EXPERIMENTAL=set(f for row in CANDIDATES.values() for f in row.values())|L12_EXPERIMENTAL|{"işar"}

def report(text):
    if not isinstance(text,str) or not 1<=len(text)<=1024:
        raise ValueError("Expected bounded expression.")
    text=" ".join(normalize(text).split())
    if text.endswith(" le?"): act,body="question",text[:-4]
    elif text.endswith("."): act,body="assertion",text[:-1]
    else: raise ValueError("Expected assertion or polar question.")
    words=body.split()
    if not words or words[0] not in SUBJECTS: raise ValueError("Explicit subject required.")
    subject=words.pop(0)
    negated=bool(words and words[0]=="ne")
    if negated: words.pop(0)
    tense=aspect="unmarked"
    for key,value in TENSE.items():
        if value and words and words[0]==value: tense=key; words.pop(0); break
    for key,value in ASPECT.items():
        if value and words and words[0]==value: aspect=key; words.pop(0); break
    if not words: raise ValueError("Missing predicate.")
    pred=words.pop(0)
    roles={}
    if pred in STATES:
        if words or aspect!="unmarked": raise ValueError("Unsupported state modifiers.")
        roles={"StateHolder":subject}
        kind="state"
        experimental={pred}&EXPERIMENTAL
    elif pred in FRAMES:
        if len(words)!=1: raise ValueError("Explicit selected direct object required.")
        matches=[x for x in HEADS[pred] if object_form(x)==words[0]]
        if len(matches)!=1: raise ValueError("Object outside selected semantic frame.")
        obj=matches[0]; sr,orr=FRAMES[pred]
        roles={sr:subject,orr:obj}
        kind="event_or_attitude"
        experimental={pred,obj}&EXPERIMENTAL
    else: raise ValueError("Unknown predicate in L14 expression profile.")
    return {"profile":"alei-l14-expression-dev-1","speech_act":act,"kind":kind,
            "predicate":pred,"roles":roles,"tense":tense,"aspect":aspect,
            "negated":negated,"experimental_words":sorted(experimental),
            "normalized_alei":text,"owner_adopted":False,"truth_verified":False,
            "referents_resolved":False,"execution_authorized":False,"consent_verified":False}
