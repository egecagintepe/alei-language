"""L12 research grammar: bounded noun phrases and recursive ke complements.

Uses source §§4.2–4.7, 4.10. Chosen combinations and limits are research
profile decisions, not a new normative grammar. No real referents inferred.
"""
from .lexicon import normalize
from .morphology import object_form, plural
from .numerals import DIGITS
from .l10_grammar import SUBJECTS, TENSE, ASPECT, FRAMES

NOUNS = set(("tüvan", "misel", "nemi", "peral", "lem", "lüra", "belemlen",
             "lerim", "arim", "samel", "lera", "meyar", "feral", "nasel",
             "yenar", "nüra", "sümei", "siril", "liman", "len", "pavel",
             "şevan", "ardım", "deyruk", "dovam", "teymur", "hegor",
             "döşem", "şevrim", "şevrak", "dovrel", "güdem", "beydor"))
QUALITIES = set(("süli","hori","noreli","reşi","lüveni","lavari","miri",
                 "neyi","pemari","nüveni","selimi","vaseli","şayveri","deyremi"))
EXPERIMENTAL = set(("şevan","ardım","deyruk","tavreken","zeyraken","dovam",
                    "teymur","hegor","döşem","şevrim","şevrak","dovrel","güdem",
                    "beydor","şayveri","deyremi","deyremen","şevrimen"))
MODALS = {"naelen","yelen","ünaren"}
VERBS = {**FRAMES, "saelen":("Experiencer","Stimulus"),
         "hüremen":("Experiencer","Stimulus"), "hüvaren":("Agent","Patient"),
         "sevaren":("Experiencer","Stimulus"), "tiren":("Experiencer","Stimulus"),
         "şevrimen":("Agent","Patient"),"deyremen":("Experiencer","Stimulus")}
POST = {"lo":"location","ta":"direction_or_recipient","fi":"origin","se":"instrument","ve":"accompaniment"}
MAX_DEPTH = 4
NP_KEYS = {"head","possessor","quality","count","plural"}


def fields(x, keys):
    if not isinstance(x,dict) or set(x)!=set(keys):
        raise ValueError("Unexpected or missing fields.")


def member(x, values):
    if not isinstance(x,str) or x not in values:
        raise ValueError("Unsupported lexical or grammatical value.")
    return x


def encode_np(np, case="plain"):
    fields(np, NP_KEYS)
    head=member(np["head"], NOUNS | set(SUBJECTS))
    owner, quality, count, many = (np[k] for k in ("possessor","quality","count","plural"))
    if type(many) is not bool:
        raise ValueError("Plural flag must be boolean.")
    if owner is not None: member(owner,SUBJECTS)
    if quality is not None: member(quality,QUALITIES)
    if count is not None and (type(count) is not int or not 0 <= count <= 9):
        raise ValueError("Profile supports single-digit cardinal counts.")
    if head in SUBJECTS and (owner is not None or quality is not None or count is not None or many):
        raise ValueError("Pronoun modifiers unsupported in this profile.")
    if case not in ("plain","object"):
        raise ValueError("Unknown case.")
    word=plural(head) if many else head
    if case=="object": word=object_form(word)
    return " ".join(([owner,"ri"] if owner else []) +
                    ([DIGITS[count]] if count is not None else []) +
                    ([quality] if quality else []) + [word])


def decode_np(text, case="plain"):
    if not isinstance(text,str):
        raise ValueError("Expected noun phrase.")
    words=normalize(text).split()
    if not words or len(words)>5:
        raise ValueError("Unsupported noun phrase length.")
    original=" ".join(words)
    owner=quality=count=None
    if len(words)>=2 and words[1]=="ri":
        owner=member(words[0],SUBJECTS); words=words[2:]
    if words and words[0] in DIGITS:
        count=DIGITS.index(words.pop(0))
    if words and words[0] in QUALITIES:
        quality=words.pop(0)
    if len(words)!=1:
        raise ValueError("Expected one marked or plain noun head.")
    matches=[]
    for head in sorted(NOUNS | set(SUBJECTS)):
        for many in (False,True):
            np={"head":head,"possessor":owner,"quality":quality,"count":count,"plural":many}
            try:
                if encode_np(np,case)==original:
                    matches.append(np)
            except ValueError:
                continue
    if len(matches)!=1:
        raise ValueError("Unknown or ambiguous noun phrase.")
    return matches[0]


CLAUSE_KEYS={"subject","verb","tense","aspect","negated","object","adjunct","complement"}


def encode_clause(c, depth=0):
    if depth>=MAX_DEPTH: raise ValueError("Complement nesting limit exceeded.")
    fields(c,CLAUSE_KEYS)
    subject=c["subject"]
    if subject is None and depth==0: raise ValueError("Root subject required.")
    if subject is not None: member(subject,SUBJECTS)
    verb=member(c["verb"],set(VERBS)|MODALS)
    tense=TENSE[member(c["tense"],TENSE)]
    aspect=ASPECT[member(c["aspect"],ASPECT)]
    if type(c["negated"]) is not bool: raise ValueError("Negation must be boolean.")
    obj,adj,comp=c["object"],c["adjunct"],c["complement"]
    group=[x for x in (subject,"ne" if c["negated"] else "",tense,aspect,verb) if x]
    if comp is not None:
        if verb not in MODALS or obj is not None or adj is not None:
            raise ValueError("Only selected modals accept ke without a matrix object or adjunct.")
        group+=["ke",encode_clause(comp,depth+1)]
    else:
        if verb=="yelen":
            raise ValueError("Yelen requires a ke complement in this profile.")
        frame=VERBS[verb]
        if obj is not None:
            if frame[1] is None: raise ValueError("Intransitive frame cannot take an object.")
            group.append(encode_np(obj,"object"))
        # Omitted objects remain unknown rather than reconstructed.
        if adj is not None:
            fields(adj,{"relation","np"})
            post=member(adj["relation"],POST)
            group.extend((encode_np(adj["np"]),post))
    return " ".join(group)


def decode_clause(text,depth=0):
    if depth>=MAX_DEPTH: raise ValueError("Complement nesting limit exceeded.")
    words=normalize(text).split()
    if not words: raise ValueError("Empty clause.")
    original=" ".join(words)
    subject=words.pop(0) if words[0] in SUBJECTS else None
    neg=bool(words and words[0]=="ne")
    if neg: words.pop(0)
    t,a="unmarked","unmarked"
    for val,marker in TENSE.items():
        if marker and words and words[0]==marker: t=val; words.pop(0); break
    for val,marker in ASPECT.items():
        if marker and words and words[0]==marker: a=val; words.pop(0); break
    if not words: raise ValueError("Missing predicate.")
    verb=member(words.pop(0),set(VERBS)|MODALS)
    obj=adj=comp=None
    if words and words[0]=="ke":
        comp=decode_clause(" ".join(words[1:]),depth+1)
    elif words and words[-1] in POST:
        post=words.pop()
        candidates=[]
        # Explicitly enumerate legal splits; reject instead of guessing.
        for i in range(len(words)):
            try:
                left=decode_np(" ".join(words[:i]),"object") if i else None
                right=decode_np(" ".join(words[i:]))
                candidates.append((left,right))
            except ValueError: continue
        if len(candidates)!=1: raise ValueError("Unknown or ambiguous object/adjunct boundary.")
        obj,right=candidates[0]; adj={"relation":post,"np":right}
    elif words:
        obj=decode_np(" ".join(words),"object")
    result={"subject":subject,"verb":verb,"tense":t,"aspect":a,"negated":neg,
            "object":obj,"adjunct":adj,"complement":comp}
    if encode_clause(result,depth)!=original: raise ValueError("Outside normalized profile.")
    return result


def encode(message):
    fields(message,{"kind","clause"})
    kind=member(message["kind"],("assertion","question"))
    return encode_clause(message["clause"])+(" le?" if kind=="question" else ".")


def decode(text):
    if not isinstance(text,str) or not 1<=len(text)<=2048:
        raise ValueError("Expected bounded text.")
    text=" ".join(normalize(text).split())
    if text.endswith(" le?"): kind,body="question",text[:-4]
    elif text.endswith("."): kind,body="assertion",text[:-1]
    else: raise ValueError("Unsupported sentence ending.")
    result={"kind":kind,"clause":decode_clause(body)}
    if encode(result)!=text: raise ValueError("Non-normalized sentence.")
    return result


def report(text):
    message=decode(text)
    unresolved=[]; experimental=set()
    def walk(c,path):
        if c["subject"] is None:
            unresolved.append(path+".subject")
        if c["verb"] in EXPERIMENTAL: experimental.add(c["verb"])
        if c["complement"] is not None:
            walk(c["complement"],path+".complement")
        elif VERBS[c["verb"]][1] and c["object"] is None:
            unresolved.append(path+".object")
        for np in (c["object"],c["adjunct"]["np"] if c["adjunct"] else None):
            if np:
                experimental.update({np["head"],np["quality"]}&EXPERIMENTAL)
    walk(message["clause"],"clause")
    return {"profile":"alei-l12-dev-1","message":message,"normalized_alei":encode(message),
            "unexpressed_arguments":unresolved,"experimental_words":sorted(experimental),
            "owner_adopted":False,"referents_resolved":False,"execution_authorized":False,
            "independent_semantic_validation":False}
