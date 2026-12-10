"""Experimental, reversible L9 message profile, not general Alei grammar.

Only explicitly enumerated constructions are interpreted. No action is
authorized or executed by this module. Referents are not resolved by the codec.
"""
import re
from decimal import Decimal

from .lexicon import normalize
from .numerals import DIGITS, DIGIT_VALUES, encode_number, decode_number

PROFILE = "alei-l9-dev-1"
SUBJECTS = {"mei", "sai", "eli", "meina", "saina", "elina"}
TENSES = {"unmarked": "", "past": "da ", "future": "va "}
STATES = {"open": "fali", "closed": "dumi"}
OUTCOMES = {"success": "vimelen", "failure": "zeyraken"}


def _fields(message, expected):
    if not isinstance(message, dict) or set(message) != set(expected):
        raise ValueError("Unexpected or missing message fields.")


def _choice(value, choices):
    if not isinstance(value, str) or value not in choices:
        raise ValueError("Unsupported profile value: " + str(value))
    return value


def _identifier(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{1,32}", value):
        raise ValueError("Identifier must contain 1–32 ASCII digits; leading zeros retained.")
    return " ".join(DIGITS[int(x)] for x in value)


def _decode_identifier(value):
    words = value.split()
    if not 1 <= len(words) <= 32 or any(w not in DIGIT_VALUES for w in words):
        raise ValueError("Invalid digitwise identifier.")
    return "".join(str(DIGIT_VALUES[w]) for w in words)


def _number(value, integer=False, probability=False):
    words = encode_number(value)
    exact = decode_number(words)
    if exact != value:
        raise ValueError("Use a normalized decimal string with a dot separator.")
    if integer and "." in exact:
        raise ValueError("Execution count must be an unsigned integer.")
    if probability and not Decimal("0") <= Decimal(exact) <= Decimal("1"):
        raise ValueError("Probability must be in [0, 1].")
    return words


def encode_message(message):
    if not isinstance(message, dict):
        raise ValueError("Expected a message object.")
    kind = message.get("kind")
    if kind == "see_star":
        _fields(message, ("kind", "subject", "tense"))
        s = _choice(message["subject"], SUBJECTS)
        t = TENSES[_choice(message["tense"], TENSES)]
        return s + " " + t + "liren şevanan."
    if kind == "door_state":
        _fields(message, ("kind", "state", "tense"))
        return "lüra " + TENSES[_choice(message["tense"], TENSES)] + STATES[_choice(message["state"], STATES)] + "."
    if kind == "wish_earlier_arrival":
        _fields(message, ("kind", "subject", "arriver"))
        return _choice(message["subject"], SUBJECTS) + " eşramen ke " + _choice(message["arriver"], SUBJECTS) + " da pürelen peli şayrami."
    if kind == "execution_limit":
        _fields(message, ("kind", "max_runs"))
        return "ne tavreken leriman peli " + _number(message["max_runs"], integer=True) + "!"
    if kind == "file_not_found":
        _fields(message, ("kind", "error_id"))
        return "ardım ne da yenililen. deyruk ri işar " + _identifier(message["error_id"]) + "."
    if kind == "probability":
        _fields(message, ("kind", "value"))
        return "veyrim " + _number(message["value"], probability=True) + "."
    if kind == "outcome":
        _fields(message, ("kind", "subject", "outcome"))
        return _choice(message["subject"], SUBJECTS) + " da " + OUTCOMES[_choice(message["outcome"], OUTCOMES)] + "."
    if kind == "acoustic_state":
        _fields(message, ("kind", "location", "tense"))
        return _choice(message["location"], {"lem", "lemir", "nasel"}) + " " + TENSES[_choice(message["tense"], TENSES)] + "şeylumi."
    raise ValueError("Unknown or unsupported message kind.")


def decode_message(text):
    if not isinstance(text, str) or len(text) > 4096:
        raise ValueError("Expected a bounded text message.")
    text = " ".join(normalize(text).split())
    # Exact construction delimiters are preserved; there is no fuzzy fallback.
    tenses = {v.strip(): k for k, v in TENSES.items()}
    match = re.fullmatch(r"(mei|sai|eli|meina|saina|elina) (?:(da|va) )?liren şevanan\.", text)
    if match:
        return {"kind": "see_star", "subject": match[1], "tense": tenses[match[2] or ""]}
    match = re.fullmatch(r"lüra (?:(da|va) )?(fali|dumi)\.", text)
    if match:
        return {"kind": "door_state", "state": {v: k for k,v in STATES.items()}[match[2]], "tense": tenses[match[1] or ""]}
    match = re.fullmatch(r"(mei|sai|eli|meina|saina|elina) eşramen ke (mei|sai|eli|meina|saina|elina) da pürelen peli şayrami\.", text)
    if match:
        return {"kind": "wish_earlier_arrival", "subject": match[1], "arriver": match[2]}
    match = re.fullmatch(r"ne tavreken leriman peli (.+)!", text)
    if match:
        value = decode_number(match[1])
        _number(value, integer=True)
        return {"kind": "execution_limit", "max_runs": value}
    match = re.fullmatch(r"ardım ne da yenililen\. deyruk ri işar (.+)\.", text)
    if match:
        return {"kind": "file_not_found", "error_id": _decode_identifier(match[1])}
    match = re.fullmatch(r"veyrim (.+)\.", text)
    if match:
        value = decode_number(match[1])
        _number(value, probability=True)
        return {"kind": "probability", "value": value}
    match = re.fullmatch(r"(mei|sai|eli|meina|saina|elina) da (vimelen|zeyraken)\.", text)
    if match:
        return {"kind": "outcome", "subject": match[1], "outcome": {v: k for k,v in OUTCOMES.items()}[match[2]]}
    match = re.fullmatch(r"(lem|lemir|nasel) (?:(da|va) )?şeylumi\.", text)
    if match:
        return {"kind": "acoustic_state", "location": match[1], "tense": tenses[match[2] or ""]}
    raise ValueError("Outside the supported experimental L9 profile.")


def profile_report(text):
    message = decode_message(text)
    # These are interpretation limitations, not hidden default parameters.
    unresolved = {
        "see_star": ["identity_of_star"],
        "door_state": ["identity_of_door"],
        "wish_earlier_arrival": ["reference_arrival_time"],
        "execution_limit": ["task_identity", "execution_count_window", "authorization"],
        "file_not_found": ["file_identity", "search_actor", "error_namespace"],
        "probability": ["proposition_or_event"],
        "outcome": ["goal_identity"],
        "acoustic_state": ["location_identity", "audibility_threshold"],
    }
    return {"profile": PROFILE, "status": "recognized_experimental_template",
            "message": message, "normalized_alei": encode_message(message),
            "unresolved_context": unresolved[message["kind"]],
            "owner_adopted": False, "execution_authorized": False,
            "semantic_equivalence_independently_verified": False}
