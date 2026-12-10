"""Multi-turn experimental discourse with caller-supplied reference labels."""
import re
from .l13_grammar import report

def inspect(turns):
    if not isinstance(turns,list) or not 1<=len(turns)<=100:
        raise ValueError("Expected 1–100 turns.")
    occurrences={}
    results=[]
    for index,turn in enumerate(turns,1):
        if not isinstance(turn,dict) or set(turn)!={"speaker","text","bindings"}:
            raise ValueError("Each turn requires speaker, text and bindings.")
        speaker=turn["speaker"]
        if not isinstance(speaker,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,63}",speaker):
            raise ValueError("Invalid speaker label.")
        parsed=report(turn["text"])
        bindings=turn["bindings"]
        slots=parsed["explicit_role_slots"]
        if not isinstance(bindings,dict) or not set(bindings)<=set(slots):
            raise ValueError("Bindings must target expressed role slots.")
        for key,label in bindings.items():
            if not isinstance(label,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,127}",label):
                raise ValueError("Invalid reference label.")
            occurrences.setdefault(label,[]).append({"turn":index,"slot":key,"surface":slots[key]})
        results.append({"turn":index,"speaker":speaker,"analysis":parsed,
                        "external_labels":dict(bindings),"unbound_slots":sorted(set(slots)-set(bindings))})
    return {"profile":"alei-l13-discourse-dev-1","turns":results,
            "reference_label_occurrences":occurrences,
            "labels_authenticated":False,"referents_resolved":False,
            "statements_verified":False,"execution_authorized":False,"owner_adopted":False}
