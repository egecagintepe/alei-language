"""Explicit discourse links for L17. No pronoun or missing object guessing."""
import re
from .l17_scope import report

def slots(tree):
    expressed={}; missing={}
    def walk(n,path):
        if isinstance(n,list):
            for i,x in enumerate(n): walk(x,path+"."+str(i))
        if not isinstance(n,dict): return
        k=n.get("kind")
        if k=="verb":
            for name,role in (("subject",n.get("subject_role")),("object",n.get("object_role"))):
                if role is None: continue
                value=n.get(name)
                if value is None:
                    if name!="object" or n.get("complement") is None:
                        missing[path+"."+name]=role
                elif value.get("kind")=="np":
                    expressed[path+"."+name]={"role":role,"np":value}
        elif k=="state":
            if n["subject"].get("kind")=="np": expressed[path+".subject"]={"role":"StateHolder","np":n["subject"]}
        elif k=="comparative":
            expressed[path+".subject"]={"role":"ComparedEntity","np":n["subject"]}
            expressed[path+".comparator"]={"role":"ComparisonStandard","np":n["comparator"]}
        elif k=="voice":
            expressed[path+".patient"]={"role":"Patient","np":n["patient"]}
            if n["agent"] is not None: expressed[path+".agent"]={"role":"Agent","np":n["agent"]}
            elif n["agent_unexpressed"]: missing[path+".agent"]="Agent"
        elif k=="causative":
            expressed[path+".causer"]={"role":"Causer","np":n["causer"]}
        for key,value in n.items():
            # Event metadata in a voice is not an active argument frame.
            if k=="voice" and key=="event": continue
            walk(value,path+"."+key)
    walk(tree,"clause")
    return expressed,missing

def inspect(turns):
    if not isinstance(turns,list) or not 1<=len(turns)<=100:
        raise ValueError("Expected 1–100 turns.")
    seen={}; out=[]
    for i,t in enumerate(turns,1):
        if not isinstance(t,dict) or set(t)!={"speaker","text","links"}:
            raise ValueError("Turn requires speaker, text and links.")
        if not isinstance(t["speaker"],str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,63}",t["speaker"]):
            raise ValueError("Invalid speaker identifier.")
        p=report(t["text"]); explicit,missing=slots(p["tree"])
        if not isinstance(t["links"],dict) or not set(t["links"])<=set(explicit)|set(missing):
            raise ValueError("Links must address actual argument slots.")
        links={}
        for slot,target in t["links"].items():
            if not isinstance(target,dict) or set(target)!={"turn","slot"} or type(target["turn"]) is not int or not isinstance(target["slot"],str):
                raise ValueError("Link requires an earlier turn and expressed slot.")
            key=(target["turn"],target["slot"])
            if key not in seen or not 1<=target["turn"]<i:
                raise ValueError("Link must target an earlier expressed nominal.")
            links[slot]={"target":target,"candidate_antecedent":seen[key],"asserted_by_caller":True}
        for key,value in explicit.items(): seen[(i,key)]=value
        out.append({"turn":i,"speaker":t["speaker"],"analysis":p,"expressed":explicit,
                    "missing":missing,"caller_links":links,"unlinked_omissions":sorted(set(missing)-set(links))})
    return {"profile":"alei-l17-discourse-dev-1","turns":out,"referents_resolved":False,
            "links_verified":False,"speaker_authenticated":False,"owner_adopted":False,
            "execution_authorized":False,"truth_verified":False}
