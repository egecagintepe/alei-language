"""Bounded compositional Alei research grammar.

Unlike L9 fixed messages, independent grammatical slots can be recombined.
This is not the normative parser, a general translator, or an action executor.
"""
import re
from .lexicon import normalize
from .morphology import object_form

PROFILE = "alei-l10-dev-1"
SUBJECTS = ("mei", "sai", "eli", "meina", "saina", "elina")
NOUNS = ("tüvan", "misel", "nemi", "peral", "lem", "lüra", "belemlen",
         "lerim", "arim", "şevan", "ardım", "deyruk", "mei", "sai", "eli",
         "meina", "saina", "elina")
# These are deliberately narrow research frames, not exhaustive valency.
FRAMES = {
    "sileven": ("Agent", "Patient"), "yelaren": ("Agent", "Patient"),
    "liren": ("Experiencer", "Stimulus"), "miraven": ("Agent", "Beneficiary"),
    "naelen": ("Experiencer", "Goal"), "ünaren": ("Experiencer", "Goal"),
    "falen": ("Agent", "Patient"), "dumen": ("Agent", "Patient"),
    "yenilen": ("Agent", "Patient"), "tavreken": ("Agent", "Patient"),
    "avelen": ("Agent", None), "nelaren": ("Agent", None),
    "pürelen": ("Agent", None), "vimelen": ("Agent", None),
    "zeyraken": ("Agent", None), "nürelen": ("Agent", None),
}
TENSE = {"unmarked": "", "past": "da", "future": "va"}
ASPECT = {"unmarked": "", "progressive": "du", "completed": "fa", "habitual": "su"}
LINKS = {"and": "ya", "but": "lia", "because": "sira"}
EXPERIMENTAL = {"şevan", "ardım", "deyruk", "tavreken", "zeyraken"}
OBJECTS = {object_form(n): n for n in NOUNS}
CLAUSE_KEYS = {"subject", "verb", "object", "tense", "aspect", "negated", "order"}


def _require_fields(value, keys):
    if not isinstance(value, dict) or set(value) != set(keys):
        raise ValueError("Missing or unexpected fields.")


def _member(value, choices):
    if not isinstance(value, str) or value not in choices:
        raise ValueError("Unsupported grammatical value.")
    return value


def encode_clause(clause):
    _require_fields(clause, CLAUSE_KEYS)
    subj = _member(clause["subject"], SUBJECTS)
    verb = _member(clause["verb"], FRAMES)
    tense = TENSE[_member(clause["tense"], TENSE)]
    aspect = ASPECT[_member(clause["aspect"], ASPECT)]
    order = _member(clause["order"], ("SVO", "SOV", "SV"))
    if type(clause["negated"]) is not bool:
        raise ValueError("Negation must be boolean.")
    obj = clause["object"]
    if FRAMES[verb][1] is None:
        if obj is not None or order != "SV":
            raise ValueError("This profile's intransitive frame requires SV.")
    else:
        _member(obj, NOUNS)
        if order == "SV":
            raise ValueError("Explicit object required by this profile.")
    group = [x for x in ("ne" if clause["negated"] else "", tense, aspect, verb) if x]
    if obj is None:
        words = [subj] + group
    elif order == "SVO":
        words = [subj] + group + [object_form(obj)]
    else:
        words = [subj, object_form(obj)] + group
    return " ".join(words)


def decode_clause(text):
    if not isinstance(text, str):
        raise ValueError("Expected clause text.")
    words = normalize(text).split()
    if len(words) < 2 or words[0] not in SUBJECTS:
        raise ValueError("Explicit supported subject required.")
    subject, tail = words[0], words[1:]
    obj, order = None, "SV"
    if tail[0] in OBJECTS:
        obj, order = OBJECTS[tail[0]], "SOV"
        tail = tail[1:]
    elif tail[-1] in OBJECTS:
        obj, order = OBJECTS[tail[-1]], "SVO"
        tail = tail[:-1]
    negated = bool(tail and tail[0] == "ne")
    if negated:
        tail = tail[1:]
    t, a = "unmarked", "unmarked"
    for slot, names in (("tense", TENSE), ("aspect", ASPECT)):
        reverse = {v: k for k, v in names.items() if v}
        if tail and tail[0] in reverse:
            if slot == "tense":
                t = reverse[tail[0]]
            else:
                a = reverse[tail[0]]
            tail = tail[1:]
    if len(tail) != 1 or tail[0] not in FRAMES:
        raise ValueError("Unrecognized predicate or marker order.")
    result = {"subject": subject, "verb": tail[0], "object": obj,
              "tense": t, "aspect": a, "negated": negated, "order": order}
    if encode_clause(result) != " ".join(words):
        raise ValueError("Clause is outside the normalized subset.")
    return result


def encode_message(message):
    if not isinstance(message, dict):
        raise ValueError("Expected message object.")
    kind = message.get("kind")
    if not isinstance(kind, str):
        raise ValueError("Expected a message kind.")
    if kind in ("assertion", "question"):
        _require_fields(message, ("kind", "clause"))
        return encode_clause(message["clause"]) + (" le?" if kind == "question" else ".")
    if kind == "conditional":
        _require_fields(message, ("kind", "antecedent", "consequent"))
        return "şe " + encode_clause(message["antecedent"]) + ", " + encode_clause(message["consequent"]) + "."
    if kind in LINKS:
        _require_fields(message, ("kind", "left", "right"))
        return encode_clause(message["left"]) + " " + LINKS[kind] + " " + encode_clause(message["right"]) + "."
    raise ValueError("Unsupported message kind.")


def decode_message(text):
    if not isinstance(text, str) or not 1 <= len(text) <= 2048:
        raise ValueError("Expected bounded text.")
    text = " ".join(normalize(text).split())
    if text.endswith(" le?"):
        result = {"kind": "question", "clause": decode_clause(text[:-4])}
    elif not text.endswith("."):
        raise ValueError("Expected explicit sentence ending.")
    elif text.startswith("şe "):
        parts = text[3:-1].split(", ")
        if len(parts) != 2:
            raise ValueError("Expected one conditional boundary.")
        result = {"kind": "conditional", "antecedent": decode_clause(parts[0]),
                  "consequent": decode_clause(parts[1])}
    else:
        links = [(k, v) for k, v in LINKS.items() if " " + v + " " in text]
        if len(links) > 1:
            raise ValueError("Mixed or nested coordination is unsupported.")
        if links:
            kind, marker = links[0]
            parts = text[:-1].split(" " + marker + " ")
            if len(parts) != 2:
                raise ValueError("Expected exactly two clauses.")
            result = {"kind": kind, "left": decode_clause(parts[0]), "right": decode_clause(parts[1])}
        else:
            result = {"kind": "assertion", "clause": decode_clause(text[:-1])}
    if encode_message(result) != text:
        raise ValueError("Non-normalized or ambiguous construction.")
    return result


def report(text, bindings=None):
    message = decode_message(text)
    clauses = []
    for key, clause in message.items():
        if key == "kind":
            continue
        sr, objr = FRAMES[clause["verb"]]
        roles = {sr: clause["subject"]}
        if objr:
            roles[objr] = clause["object"]
        clauses.append({"slot": key, "roles": roles, "predicate": clause["verb"],
                        "negated": clause["negated"], "tense": clause["tense"],
                        "aspect": clause["aspect"], "word_order": clause["order"],
                        "experimental_vocabulary": sorted({clause["verb"], clause["object"]} & EXPERIMENTAL)})
    # External context labels are annotations, not facts inferred from Alei.
    slots = {f"{entry['slot']}.{role}" for entry in clauses for role in entry["roles"]}
    if bindings is None:
        bindings = {}
    if not isinstance(bindings, dict) or not set(bindings) <= slots:
        raise ValueError("Bindings must name existing clause/role slots.")
    for value in bindings.values():
        if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,127}", value):
            raise ValueError("Context identifiers must be bounded opaque ASCII labels.")
    return {"profile": PROFILE, "message": message, "normalized_alei": encode_message(message),
            "clauses": clauses, "owner_adopted": False, "execution_authorized": False,
            "external_reference_labels": dict(bindings),
            "unbound_role_slots": sorted(slots - set(bindings)),
            "referents_resolved": False, "truth_verified": False,
            "independent_semantic_validation": False}
