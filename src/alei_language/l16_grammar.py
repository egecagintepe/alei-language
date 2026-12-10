"""L16 productive lexical and clause grammar, explicit experimental syntax.

Nominal head inventory: all working-standard roots and nominal lexemes plus
the separately registered proposals. Predicate frames are explicitly selected.
No canonical update, world-state inference, or execution authorization.
"""
from collections import defaultdict
from functools import lru_cache
from contextvars import ContextVar
from contextlib import contextmanager
import json
import re

from .lexicon import normalize
from .morphology import plural, object_form
from .numerals import decode_number, encode_number
from .l10_grammar import TENSE, ASPECT, LINKS
from .l12_grammar import POST, VERBS as PREVIOUS
from .l14_expression import FRAMES as MODERN, HEADS as MODERN_HEADS
from .l14_quantity import QUANTIFIERS
from .l15_language import SOURCES, SOCIAL
from .l16_lexicon import catalog, inventories
from .transparent_semantics import parse as parse_description

PROFILE = "alei-l16-civilization-dev-1"
MAX_DEPTH = 6
MAX_TOKENS = 240
PRONOUNS = {"mei","sai","eli","meina","saina","elina","elar","elarna"}
WH_HEADS = {"miva","keli","vena"}
WH_ADVERBS = {"orai","vela","hiva"}
MODAL = {"naelen","yelen","ünaren"}
REPORTING = {"vesen","leraven","revalen"}
COMPLEMENT = MODAL | REPORTING | {"aremen","feyalen","jevalen","sevaren","lüminen"}
MARKER_WORDS = {"ne"} | set(TENSE.values()) | set(ASPECT.values()) - {""}
NUM_MARKERS = set("zui ena davi teli pora lume şari növi kema vüni des hade mavi".split())
FRAMES = {
    **PREVIOUS, **MODERN,
    "saelen":("Experiencer","Stimulus"), "senien":("Experiencer","Stimulus"),
    "şavalen":("Experiencer","TrustedEntity"), "müselen":("Agent","RespectedEntity"),
    "feyaren":("Experiencer","Goal"), "feyalen":("Experiencer","Goal"),
    "jevalen":("Experiencer","Stimulus"), "vürelen":("Experiencer","Stimulus"),
    "aremen":("Experiencer","Proposition"), "eralen":("Experiencer","Memory"),
    "lüminen":("Experiencer","Proposition"), "sevimen":("Agent","Proposition"),
    "vesen":("Agent","Message"), "leraven":("Agent","Message"),
    "revalen":("Agent","Message"), "sarelen":("Agent","Question"),
    "davelen":("Agent","Patient"), "avaren":("Agent","Patient"),
    "mehaven":("Holder","Possessed"), "rümalen":("Agent","Patient"),
    "palen":("Agent","Food"), "tumen":("Agent","Drink"),
    "tamaren":("Agent",None), "javen":("Agent","Product"),
    "belemen":("Agent","Patient"), "nivaren":("Experiencer","Content"),
    "havaren":("Agent","Content"), "püsenen":("Agent","Content"),
    "revimen":("Agent","Text"), "vesimen":("Agent","Content"),
    "yelimen":("Agent","Product"), "neraven":("Agent","ModelTarget"),
    "müraven":("Agent","Patient"), "tüsimen":("Agent","Patient"),
    "süvanen":("Agent","ExperimentTarget"), "rüvenen":("Agent","Method"),
    "hüvanen":("Agent","Patient"), "lümalen":("Agent","Patient"),
    "nesalen":("Experiencer","Patient"), "zeramen":("Agent","SelectedEntity"),
    "püvelen":("Agent","Patient"), "feraven":("Agent","Patient"),
    "nüselen":("Agent","Patient"), "tenaren":("Experiencer","Stimulus"),
    "müvaren":("Experiencer","Stimulus"), "zelen":("Experiencer","Stimulus"),
    "lüfaren":("Agent",None), "tilamen":("Agent",None), "süremen":("Agent",None),
    "pavimen":("Agent",None), "şürelen":("Agent",None), "rüselen":("Experiencer",None),
    "şamaren":("Experiencer",None), "müvalen":("Experiencer",None),
    "norelen":("Experiencer",None), "alisen":("Experiencer",None),
    "oramen":("Experiencer",None), "hokaren":("Experiencer",None),
    "soramen":("Experiencer",None), "haren":("Agent",None),
    "lavien":("Experiencer",None), "menalen":("Agent",None),
    "tevaren":("Agent",None), "faren":("Theme",None), "ümalen":("Theme",None),
    "yümalen":("Theme",None), "firenen":("Agent",None),
    "jöduren":("Agent","Data"), "tajeren":("Agent","Patient"),
    "beymoren":("Agent","Commitment"), "peyramen":("Agent","Boundary"),
}
# The inventory, not the spelling of an invented frame, is authoritative.
NOUNS, QUALITIES, ATTESTED_VERBS, EXPERIMENTS = catalog()
FRAMES = {v:f for v,f in FRAMES.items() if v in ATTESTED_VERBS}
# Ability has no independent marked nominal object in this profile.
FRAMES["yelen"]=("Agent",None)
FRAMES["şevrimen"]=("Agent","MeasuredQuantity")
RESTRICTED={k:set(v) for k,v in MODERN_HEADS.items()}
for row in inventories()[3]:
    if row["concept"] in {"science.charge","science.entropy","science.uncertainty_measure"}:
        RESTRICTED["şevrimen"].add(normalize(row["form"]))


# Explicit, task-local lexical extension. Defaults and older profiles are
# unchanged; no global mutation or canonical registry changes.
_ACTIVE_LEXICON=ContextVar("alei_active_lexicon",default=None)

@contextmanager
def lexical_extension(nouns,qualities,frames,experiments):
    token=_ACTIVE_LEXICON.set((frozenset(NOUNS)|frozenset(nouns),
                               frozenset(QUALITIES)|frozenset(qualities),
                               {**FRAMES,**frames},
                               frozenset(EXPERIMENTS)|frozenset(experiments)))
    try:
        yield
    finally:
        _ACTIVE_LEXICON.reset(token)

def active_nouns():
    state=_ACTIVE_LEXICON.get()
    return frozenset(NOUNS) if state is None else state[0]

def active_qualities():
    state=_ACTIVE_LEXICON.get()
    return QUALITIES if state is None else state[1]

def active_frames():
    state=_ACTIVE_LEXICON.get()
    return FRAMES if state is None else state[2]

def active_experiments():
    state=_ACTIVE_LEXICON.get()
    return EXPERIMENTS if state is None else state[3]


def bounded(depth):
    if depth > MAX_DEPTH:
        raise ValueError("Nesting limit exceeded.")


def tokenize(text):
    raw=re.findall(r"\[|\]|,|[^\s\[\],]+",text)
    if len(raw)>MAX_TOKENS:
        raise ValueError("Token limit exceeded.")
    stack=[[]]
    for word in raw:
        if word=="[":
            if len(stack)>MAX_DEPTH: raise ValueError("Bracket nesting limit exceeded.")
            group=[]; stack[-1].append(group); stack.append(group)
        elif word=="]":
            if len(stack)==1 or not stack[-1]: raise ValueError("Unmatched or empty brackets.")
            stack.pop()
        else:
            stack[-1].append(word)
    if len(stack)!=1: raise ValueError("Unclosed brackets.")
    return stack[0]


def head_forms():
    return _head_forms(active_nouns())

@lru_cache(maxsize=4)
def _head_forms(nouns):
    maps={"plain":defaultdict(list),"object":defaultdict(list)}
    for head in sorted(set(nouns)|WH_HEADS):
        for many in (False,True):
            if many and head in PRONOUNS|WH_HEADS: continue
            surface=plural(head) if many else head
            for case,form in (("plain",surface),("object",object_form(surface))):
                if head=="vena" and case=="object": continue
                maps[case][form].append((head,many))
    return maps


def description_heads(surface,case):
    """A transparent description is never promoted to a known identity."""
    if "-" not in surface:
        return []
    stems=[surface] if case=="plain" else [
        s for s in (surface[:-1],surface[:-2]) if s and object_form(s)==surface
    ]
    results=[]
    for stem in stems:
        variants=[(stem,False)]
        if stem.endswith("na"): variants.append((stem[:-2],True))
        for head,many in variants:
            try:
                semantic=parse_description(head)
            except ValueError:
                continue
            results.append((head,many,semantic))
    return results


def np(tokens,case="plain",depth=0,gap=False):
    bounded(depth)
    if not tokens: raise ValueError("Empty noun phrase.")
    tokens=list(tokens)
    if tokens in (["ñi"],["ñin"]):
        if not gap or tokens[0]!=("ñi" if case=="plain" else "ñin"):
            raise ValueError("Relative gap has the wrong case or no binder.")
        return {"kind":"gap","case":case}
    relative=None
    if len(tokens)>=3 and tokens[-2]=="rö" and isinstance(tokens[-1],list):
        relative=expr(tokens[-1],depth+1,allow_missing=False,gap=True)
        if gaps(relative)!=1: raise ValueError("Relative clause requires exactly one bound gap.")
        tokens=tokens[:-2]
    if not tokens or any(not isinstance(t,str) for t in tokens):
        raise ValueError("Unexpected group in noun phrase.")
    # The rightmost ri binds a nested possessor to its following head.
    owner=None
    if "ri" in tokens:
        i=len(tokens)-1-tokens[::-1].index("ri")
        owner=np(tokens[:i],"plain",depth+1,gap=False)
        tokens=tokens[i+1:]
    if not tokens: raise ValueError("Missing noun head.")
    candidates=[(h,m,None) for h,m in head_forms()[case].get(tokens[-1],[])]
    candidates+=description_heads(tokens[-1],case)
    if len(candidates)!=1:
        raise ValueError("Unknown or ambiguous nominal surface.")
    head,many,description=candidates[0]
    prefix=tokens[:-1]
    quantity=None
    selector=False
    if prefix and prefix[0]=="vera":
        selector=True; prefix=prefix[1:]
    reverse={v:k for k,v in QUANTIFIERS.items()}
    quant=reverse.get(prefix[0]) if prefix else None
    if quant: prefix=prefix[1:]
    number=[]
    while prefix and prefix[0] in NUM_MARKERS:
        number.append(prefix.pop(0))
    if number:
        count=decode_number(" ".join(number))
        if "." in count or encode_number(count)!=" ".join(number):
            raise ValueError("Cardinal must use normalized integer notation.")
        if quant=="ordinal" and count=="0": raise ValueError("Ordinal zero unsupported.")
        quantity={"kind":quant or "cardinal","count":count}
    elif quant:
        raise ValueError("Missing explicit count.")
    if len(prefix)>3 or any(q not in active_qualities() for q in prefix):
        raise ValueError("Unsupported noun modifiers.")
    if selector and quantity is not None:
        raise ValueError("Which and explicit count cannot share a phrase in this profile.")
    if head in PRONOUNS|WH_HEADS and (owner or quantity or prefix or relative or selector):
        raise ValueError("Modified pronoun/interrogative unsupported.")
    return {"kind":"np","head":head,"case":case,"plural":many,
            "possessor":owner,"qualities":prefix,"quantity":quantity,"which":selector,
            "relative":relative, "description":description}


def gaps(tree):
    """Count gaps of the current relative binder; nested NP binders are opaque."""
    if isinstance(tree,list): return sum(gaps(x) for x in tree)
    if not isinstance(tree,dict): return 0
    if tree.get("kind")=="gap": return 1
    if tree.get("kind")=="np": return 0
    return sum(gaps(v) for v in tree.values())


def wh(tree):
    if isinstance(tree,list): return any(wh(x) for x in tree)
    if not isinstance(tree,dict): return False
    if tree.get("kind")=="location_question" or tree.get("head") in WH_HEADS or tree.get("which") or tree.get("interrogative"):
        return True
    return any(wh(v) for v in tree.values())


def markers(words):
    words=list(words)
    negative=bool(words and words[0]=="ne")
    if negative: words.pop(0)
    tense=aspect="unmarked"
    for k,v in TENSE.items():
        if v and words and words[0]==v: tense=k; words.pop(0); break
    for k,v in ASPECT.items():
        if v and words and words[0]==v: aspect=k; words.pop(0); break
    if words: raise ValueError("Conflicting or disordered grammatical markers.")
    return negative,tense,aspect


def peel(prefix):
    prefix=list(prefix); suffix=[]
    while prefix and isinstance(prefix[-1],str) and prefix[-1] in MARKER_WORDS:
        suffix.insert(0,prefix.pop())
    return prefix,markers(suffix)


def adjuncts(tokens,depth):
    if not tokens: return []
    out=[]; start=0
    for i,t in enumerate(tokens):
        if isinstance(t,str) and t in POST:
            item=np(tokens[start:i],"plain",depth+1)
            if item["head"]=="vena" and t not in {"lo","ta","fi"}:
                raise ValueError("Location question requires a spatial relation.")
            out.append({"relation":t,"np":item}); start=i+1
    if start!=len(tokens) or len(out)>3:
        raise ValueError("Malformed or too many adjuncts.")
    return out


def suffix_options(tokens,depth,gap):
    """Enumerate direct object / adjunct boundaries without selecting by guess."""
    out=[]
    for cut in range(len(tokens)+1):
        try:
            obj=np(tokens[:cut],"object",depth+1,gap) if cut else None
            adj=adjuncts(tokens[cut:],depth)
            out.append((obj,adj))
        except ValueError:
            continue
    return out


def leaf(tokens,depth,allow_missing,gap):
    bounded(depth)
    matches=[]
    # A standalone clause interrogative is separate from any nominal question.
    interrogative=None
    if tokens and isinstance(tokens[-1],str) and tokens[-1] in WH_ADVERBS:
        interrogative=tokens[-1]; tokens=tokens[:-1]
    for index,pred in enumerate(tokens):
        if not isinstance(pred,str) or pred not in active_frames(): continue
        try:
            prefix,(negative,tense,aspect)=peel(tokens[:index])
        except ValueError:
            continue
        subject_role,object_role=active_frames()[pred]
        tail=tokens[index+1:]
        comp=None; options=[]
        if tail and tail[0]=="ke":
            if pred not in COMPLEMENT: continue
            try:
                inner=tail[1:]
                if len(inner)==1 and isinstance(inner[0],list): inner=inner[0]
                comp=expr(inner,depth+1,True,gap)
            except ValueError:
                continue
            options=[(None,[])]
        else:
            if pred=="yelen": continue
            options=suffix_options(tail,depth,gap)
        for split in range(len(prefix)+1):
            try:
                subject=np(prefix[:split],"plain",depth+1,gap) if split else None
                if subject is None and not allow_missing: continue
                if subject is not None and subject.get("head")=="vena": continue
                front=np(prefix[split:],"object",depth+1,gap) if split<len(prefix) else None
            except ValueError:
                continue
            for back,adj in options:
                if front is not None and back is not None: continue
                obj=front if front is not None else back
                if comp is not None and obj is not None: continue
                if obj is not None and object_role is None: continue
                if pred in RESTRICTED and (obj is None or obj.get("kind")!="gap" and obj.get("head") not in RESTRICTED[pred]): continue
                matches.append({"kind":"verb","subject":subject,"predicate":pred,
                                "subject_role":subject_role,"object_role":object_role,
                                "negated":negative,"tense":tense,"aspect":aspect,"object":obj,
                                "order":"SOV" if front is not None else "SVO" if back is not None else "SV",
                                "adjuncts":adj,"complement":comp,"interrogative":interrogative})
    # Zero-copula nominal, quality and spatial predicates, explicit subject.
    # Do not treat a surface carrying an object suffix as an unmarked predicate.
    if interrogative is None:
        for split in range(1,len(tokens)):
            try:
                subject=np(tokens[:split],"plain",depth+1,gap)
                if subject.get("head")=="vena": continue
                tail=list(tokens[split:]); group=[]
                while tail and isinstance(tail[0],str) and tail[0] in MARKER_WORDS: group.append(tail.pop(0))
                negative,tense,aspect=markers(group)
                if aspect!="unmarked" or not tail: continue
                if len(tail)==1 and isinstance(tail[0],str) and tail[0] in active_qualities():
                    predicate={"kind":"quality","word":tail[0]}
                elif tail==["vena"]:
                    predicate={"kind":"location_question"}
                elif isinstance(tail[-1],str) and tail[-1] in {"lo","ta","fi"}:
                    predicate={"kind":"location","relation":tail[-1],"np":np(tail[:-1],"plain",depth+1)}
                else:
                    predicate=np(tail,"plain",depth+1)
                    if predicate.get("head") in PRONOUNS|WH_HEADS: continue
                matches.append({"kind":"state","subject":subject,"predicate":predicate,
                                "negated":negative,"tense":tense})
            except ValueError:
                continue
    unique=[]
    for x in matches:
        if x not in unique: unique.append(x)
    if len(unique)!=1:
        raise ValueError("Unsupported or ambiguous clause ("+str(len(unique))+" parses).")
    return unique[0]


def expr(tokens,depth=0,allow_missing=False,gap=False):
    bounded(depth)
    if not tokens: raise ValueError("Empty expression.")
    if len(tokens)==1 and isinstance(tokens[0],list):
        return expr(tokens[0],depth,allow_missing,gap)
    if tokens[0]=="şe":
        tail=tokens[1:]
        if len(tail)==2 and all(isinstance(x,list) for x in tail):
            left,right=tail
        else:
            cuts=[i for i,t in enumerate(tail) if t==","]
            if len(cuts)!=1: raise ValueError("Conditional requires one comma or two bracketed clauses.")
            i=cuts[0]; left,right=tail[:i],tail[i+1:]
        return {"kind":"conditional","antecedent":expr(left,depth+1,allow_missing,gap),
                "consequent":expr(right,depth+1,allow_missing,gap)}
    reverse={v:k for k,v in LINKS.items()}
    cuts=[(i,t) for i,t in enumerate(tokens) if isinstance(t,str) and t in reverse]
    if len(cuts)>1: raise ValueError("Bracket nested coordination to disambiguate scope.")
    if cuts:
        i,t=cuts[0]
        return {"kind":reverse[t],"left":expr(tokens[:i],depth+1,allow_missing,gap),
                "right":expr(tokens[i+1:],depth+1,allow_missing,gap)}
    return leaf(tokens,depth,allow_missing,gap)


def render_np(n):
    if n["kind"]=="gap": return "ñin" if n["case"]=="object" else "ñi"
    pieces=[]
    if n["possessor"]: pieces.extend((render_np(n["possessor"]),"ri"))
    if n["which"]: pieces.append("vera")
    if n["quantity"]:
        q=n["quantity"]
        if q["kind"]!="cardinal": pieces.append(QUANTIFIERS[q["kind"]])
        pieces.append(encode_number(q["count"]))
    pieces.extend(n["qualities"])
    head=plural(n["head"]) if n["plural"] else n["head"]
    pieces.append(object_form(head) if n["case"]=="object" else head)
    if n["relative"]: pieces.extend(("rö","[ "+render(n["relative"])+" ]"))
    return " ".join(pieces)


def render(x):
    kind=x["kind"]
    if kind=="group": return "[ "+render(x["child"])+" ]"
    if kind=="conditional": return "şe [ "+render(x["antecedent"])+" ] [ "+render(x["consequent"])+" ]"
    if kind in LINKS:
        return "[ "+render(x["left"])+" ] "+LINKS[kind]+" [ "+render(x["right"])+" ]"
    pieces=[]
    if x["subject"] is not None: pieces.append(render_np(x["subject"]))
    if kind=="verb" and x["order"]=="SOV": pieces.append(render_np(x["object"]))
    if x["negated"]: pieces.append("ne")
    if TENSE[x["tense"]]: pieces.append(TENSE[x["tense"]])
    if kind=="state":
        p=x["predicate"]
        pieces.append(p["word"] if p["kind"]=="quality" else "vena" if p["kind"]=="location_question"
                      else render_np(p["np"])+" "+p["relation"] if p["kind"]=="location" else render_np(p))
    else:
        if ASPECT[x["aspect"]]: pieces.append(ASPECT[x["aspect"]])
        pieces.append(x["predicate"])
        if x["order"]=="SVO": pieces.append(render_np(x["object"]))
        for a in x["adjuncts"]: pieces.extend((render_np(a["np"]),a["relation"]))
        if x["complement"] is not None: pieces.extend(("ke","[ "+render(x["complement"])+" ]"))
        if x["interrogative"]: pieces.append(x["interrogative"])
    return " ".join(pieces)


def _tree_summary(tree):
    used=set(); missing=[]; roles={}
    def walk(node,path):
        if isinstance(node,list):
            for i,v in enumerate(node): walk(v,path+"."+str(i))
            return
        if not isinstance(node,dict): return
        kind=node.get("kind")
        if kind=="np":
            used.add(node["head"]); used.update(node["qualities"])
        elif kind=="quality": used.add(node["word"])
        elif kind=="verb":
            used.add(node["predicate"])
            if node["subject"] is None: missing.append(path+".subject")
            else: roles[path+"."+node["subject_role"]]=node["subject"]
            if node["object"] is not None: roles[path+"."+node["object_role"]]=node["object"]
            elif node["object_role"] and node["complement"] is None: missing.append(path+".object")
            if node["complement"] is not None: roles[path+".Content"]=node["complement"]
        elif kind=="state": roles[path+".StateHolder"]=node["subject"]
        for key,v in node.items(): walk(v,path+"."+key)
    walk(tree,"clause")
    return {"experimental_words":sorted(used&active_experiments()),"unexpressed_arguments":missing,"explicit_roles":roles}


def report(text):
    if not isinstance(text,str) or not 1<=len(text)<=4096:
        raise ValueError("Expected bounded text.")
    raw=text.strip()
    # Quoted contents are opaque and retain their exact case and characters.
    direct=re.fullmatch(r'(.+?):\s*("(?:\\.|[^"\\])*")',raw,flags=re.S)
    if direct:
        matrix=expr(tokenize(normalize(direct[1]).strip()))
        if matrix["kind"]!="verb" or matrix["predicate"] not in REPORTING or matrix["object"] is not None or matrix["complement"] is not None:
            raise ValueError("Direct quote requires an explicit reporting clause.")
        literal=json.loads(direct[2])
        if len(literal)>2048: raise ValueError("Quote too long.")
        tree={"kind":"quotation","matrix":matrix,"literal":literal}
        canonical=render(matrix)+": "+json.dumps(literal,ensure_ascii=False)
        act="quotation"
        annotation=None
    else:
        normalized=" ".join(normalize(raw).split())
        if normalized in SOCIAL or normalized in {"ei!","nai!","ei","nai"}:
            tree={"kind":"social","act":SOCIAL.get(normalized,"affirmation" if normalized.startswith("ei") else "negation")}
            canonical=normalized; act="social"; annotation=None
        else:
            annotation=None
            if ": " in normalized:
                label,normalized=normalized.split(": ",1)
                if label in SOURCES: annotation={"source":SOURCES[label],"surface":label}
                elif label.startswith("veyrim "):
                    from decimal import Decimal
                    value=decode_number(label[7:])
                    if not Decimal(0)<=Decimal(value)<=Decimal(1): raise ValueError("Probability out of range.")
                    annotation={"probability":value,"surface":"veyrim "+encode_number(value)}
                else: raise ValueError("Unknown information annotation.")
            polite=normalized.startswith("şira, ")
            if polite: normalized=normalized[len("şira, "):]
            if normalized.endswith(" le?"):
                act="polar_question"; body=normalized[:-4]
            elif normalized.endswith("?"):
                act="content_question"; body=normalized[:-1]
            elif normalized.endswith("!") or (polite and normalized.endswith(".")):
                act="imperative"; body=normalized[:-1]
            elif normalized.endswith("."):
                act="assertion"; body=normalized[:-1]
            else: raise ValueError("Explicit sentence ending required.")
            tree=expr(tokenize(body),allow_missing=act=="imperative")
            has_wh=wh(tree) or tree.get("kind")=="state" and tree["predicate"]["kind"]=="location_question"
            if (act=="content_question")!=bool(has_wh):
                raise ValueError("Question form and interrogative scope disagree.")
            if act=="imperative":
                if tree["kind"]!="verb" or tree["subject"] is not None and tree["subject"].get("head") not in {"sai","saina"}:
                    raise ValueError("Imperative requires one second-person or subjectless verb clause.")
            if polite and act!="imperative": raise ValueError("Rica marker requires imperative.")
            if annotation and act!="assertion": raise ValueError("Information annotation requires an assertion.")
            ending={"polar_question":" le?","content_question":"?","imperative":"!","assertion":"."}[act]
            canonical=("şira, " if polite else "")+render(tree)+ending
            if annotation: canonical=annotation["surface"]+": "+canonical
    return {"profile":PROFILE,"speech_act":act,"tree":tree,"normalized_alei":canonical,
            "information_annotation":annotation,**_tree_summary(tree),
            "owner_adopted":False,"truth_verified":False,"referents_resolved":False,
            "source_verified":False,"execution_authorized":False,"consent_verified":False,
            "independent_semantic_validation":False}


def inventory_report():
    return {"profile":PROFILE,"nominal_heads":len(NOUNS),"qualities":len(QUALITIES),
            "framed_predicates":len(FRAMES),"registered_verbs":len(ATTESTED_VERBS),
            "predicate_frames":{k:{"subject":v[0],"object":v[1],"complement":k in COMPLEMENT}
                                for k,v in sorted(FRAMES.items())},
            "unframed_verbs":sorted(set(ATTESTED_VERBS)-set(FRAMES)),
            "owner_adopted":False,"independent_semantic_validation":False}
