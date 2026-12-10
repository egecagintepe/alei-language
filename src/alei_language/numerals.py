"""Exact, bounded numeral conversion grounded in Alei v1.0 §4.10.

The standard gives decimal positional examples and permits digits 0–9,
des (10), hade (100), mavi (1000), and pada (decimal separator).
This implementation deliberately supports a conservative normalized subset:
unsigned integers 0–9999 and optional digit-by-digit decimal fractions.
It does not decide unresolved ordinal, signed, or larger-number syntax.
"""
import re

from .lexicon import normalize, resolve_version

DIGITS = ("zui", "ena", "davi", "teli", "pora", "lume",
          "şari", "növi", "kema", "vüni")
DIGIT_VALUES = {word: value for value, word in enumerate(DIGITS)}
PLACES = ((1000, "mavi"), (100, "hade"), (10, "des"))
MAX_INTEGER = 9999
MAX_FRACTION_DIGITS = 64


def _encode_integer(number):
    if not 0 <= number <= MAX_INTEGER:
        raise ValueError("Supported integer range: 0–9999.")
    if number == 0:
        return ["zui"]
    words = []
    for unit, word in PLACES:
        count, number = divmod(number, unit)
        if count:
            if count > 1:
                words.append(DIGITS[count])
            words.append(word)
    if number:
        words.append(DIGITS[number])
    return words


def encode_number(value, version="1.1.0"):
    """Encode an exact unsigned decimal string; preserve fractional zeros."""
    resolve_version(version)
    if not isinstance(value, str):
        raise ValueError("Pass an exact decimal string, not a float.")
    value = value.strip()
    match = re.fullmatch(r"(0|[1-9][0-9]{0,3})(?:[.,]([0-9]{1,64}))?", value)
    if not match:
        raise ValueError("Expected 0–9999, optionally followed by 1–64 decimal digits.")
    integer, fraction = match.groups()
    words = _encode_integer(int(integer))
    if fraction is not None:
        words += ["pada"] + [DIGITS[int(d)] for d in fraction]
    return " ".join(words)


def decode_number(text, version="1.1.0"):
    """Decode the implemented normalized subset, rejecting unsupported forms.

    Re-encoding ensures descending place order and rejects repeated units,
    adjacent ungrouped digits, ambiguous zero placement, and silent guessing.
    Unsupported here does not establish invalidity in the full language.
    """
    version = resolve_version(version)
    if not isinstance(text, str):
        raise ValueError("Expected an Alei numeral expression.")
    words = normalize(text).split()
    if not words or len(words) > 72 or words.count("pada") > 1:
        raise ValueError("Empty or unsupported numeral expression.")
    if "pada" in words:
        pos = words.index("pada")
        whole, fraction = words[:pos], words[pos + 1:]
        if not 1 <= len(fraction) <= MAX_FRACTION_DIGITS:
            raise ValueError("Expected 1–64 digits after pada.")
        if any(w not in DIGIT_VALUES for w in fraction):
            raise ValueError("After pada, use individual digit words only.")
    else:
        whole, fraction = words, None
    if not whole:
        raise ValueError("Missing integer part.")
    place_values = {word: value for value, word in PLACES}
    number, pending = 0, None
    for word in whole:
        if word in DIGIT_VALUES:
            if pending is not None:
                raise ValueError("Consecutive integer digits are unsupported.")
            pending = DIGIT_VALUES[word]
        elif word in place_values:
            number += (1 if pending is None else pending) * place_values[word]
            pending = None
        else:
            raise ValueError("Unknown numeral word: " + word)
    number += 0 if pending is None else pending
    result = str(number)
    if fraction is not None:
        result += "." + "".join(str(DIGIT_VALUES[w]) for w in fraction)
    if encode_number(result, version=version).split() != words:
        raise ValueError("Not in the supported normalized numeral subset.")
    return result


def number_report(text, direction="encode", version="1.1.0"):
    version = resolve_version(version)
    if direction == "encode":
        alei = encode_number(text, version)
        decimal = decode_number(alei, version)
    elif direction == "decode":
        decimal = decode_number(text, version)
        alei = encode_number(decimal, version)
    else:
        raise ValueError("Expected encode or decode.")
    return {"language_version": version, "alei": alei,
            "decimal_exact": decimal, "source_section": "v1.0 §4.10",
            "scope": "unsigned_0_to_9999_and_digitwise_fraction",
            "full_numeral_grammar": False,
            "max_fraction_digits": MAX_FRACTION_DIGITS}
