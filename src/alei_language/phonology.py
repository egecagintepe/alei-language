"""Conservative orthographic pronunciation aids for Alei.

This is NOT a speech synthesis engine, syllabifier or verified IPA generator.
It reports vowel nuclei and rule-based stress only, with ambiguity made explicit.
"""
from .lexicon import lookup, normalize, resolve_version
from .morphology import analyze
from .orthography import DIPHTHONGS, syllables, stress_index, validate


def phonology_profile(word: str, version: str = "1.1.0") -> dict:
    """Return source-grounded orthographic features for one *unhyphenated* word."""
    version = resolve_version(version)
    if not isinstance(word, str) or not word.strip():
        raise ValueError("Enter one nonempty Alei word.")
    spelling = word.strip()
    if any(c.isspace() for c in spelling):
        raise ValueError("This command accepts a single word, not a phrase or sentence.")
    norm = normalize(spelling)
    errors = validate(spelling)
    vowel_nuclei = syllables(spelling) if not errors else []
    index = stress_index(spelling) if not errors else None
    exact = lookup(spelling, version=version) if not errors else []
    source_ids = [item["id"] for item in exact]

    if exact:
        statuses = {item.get("status") for item in exact}
        lexical_status = ("legacy_alias" if statuses == {"legacy_alias"}
                          else "historical_pending" if statuses == {"historical_v1_pending"}
                          else "attested")
    elif errors:
        lexical_status = "invalid_orthography"
    else:
        morphological = analyze(spelling, version=version)
        lexical_status = "candidate_only" if morphological.get("candidates") else "unknown"

    warnings = [
        "Vowel nuclei are counted using the four permitted diphthongs; full consonant-aware syllable boundaries are not reconstructed.",
        "Stress is predicted by the general penultimate-nucleus rule; this is not a recorded speaker pronunciation.",
        "Attested lexical identity is checked separately from phonotactic validity."
    ]
    if "-" in spelling:
        warnings.append("Hyphenated open-semantic sequences require a separate rhythm analysis; they are not plain lexemes.")
    if norm == "alei":
        warnings.append(
            "Open owner review: README greeting transcription [aˈlei̯] disagrees "
            "with the v1.0 penultimate-stress prediction for a+ei (issue #11). "
            "No greeting exception has been adopted."
        )

    return {
        "word": spelling,
        "normalized": norm,
        "language_version": version,
        "orthography_valid": not errors,
        "orthography_errors": errors,
        "lexical_status": lexical_status,
        "source_record_ids": source_ids,
        "vowel_nuclei": vowel_nuclei,
        "diphthong_nuclei": [n for n in vowel_nuclei if n in DIPHTHONGS],
        "nucleus_count": len(vowel_nuclei),
        "predicted_stress_nucleus_index_zero_based": index,
        "prediction_only": True,
        "human_pronunciation_verified": False,
        "warnings": warnings
    }
