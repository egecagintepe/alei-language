# Alei Language Engineering — L7 Research and Learning Track

**Status:** software architecture and evaluation proposal; **not** a new adopted Alei language standard.
**Language authority:** pinned v1.0 and owner-ratified v1.1.0 decisions only.
**Primary audience:** humans learning, writing, speaking, and researching Alei; AI is an optional assistant.

## 1. What is implemented

| Capability | Entry point | Status | What it does NOT prove |
| --- | --- | --- | --- |
| Pinned 101 attested v1.0 source examples | `data/example-sentences.jsonl` | Source-derived | Independent grammar / translation certification |
| Conservative standard parser | `python -m alei_language.cli parse-ast "Mei da miraven sain." --version 1.1.0` | Available | Complete coverage of natural language |
| Open L6 grammar research | `python -m alei_language.cli parse-ast "..." --version 1.1.0 --mode l6` | **Experimental, not owner-approved** | That novel voice, relative, scope or conditional rules are canon |
| Seeded human learning practice | `python -m alei_language.cli practice --count 5 --seed 42` | Available, source-only | Human fluency or test certification |
| Read-only 101-source audit | `python -m alei_language.cli audit-examples --number 19` | Available | Independent human review |
| Provenance-labeled dataset export | `python scripts/export_alei_dataset.py --output /tmp/alei-examples.jsonl` | Available | Blind evaluation or a model-ready large corpus |
| Agent Skills | `.agents/skills/` | Existing procedural instructions | Fine-tuned weights or autonomous learning |

## 2. Human-first quality gates

Alei should work in **daily conversation, literature, and instruction**, not merely machine parsing.

1. **Normative source first:** language versions are chosen explicitly; the v1.0 archival standard is never mutated.
2. **Separate authority levels:** original attestation, owner-ratified overlay, candidate derivation, experimental RFC, model output. These are different claims, never interchangeable.
3. **Human authority:** only a dated owner decision adopts vocabulary, grammar or pronunciation; PRs, green CI, votes and AI suggestions cannot do so.
4. **Naturalness is empirical:** phonetic comfort, narrative tone, comprehension and actual learning require independent human participant studies. AI predictions are hypotheses.
5. **Unknown stays unknown:** no invented translation, no automatic real-world object identity, and no confidence claims unsupported by provenance.
6. **Source leakage is named:** the 101 source sentences and L6 open development corpus cannot be used to claim blind generalization.

## 3. Recommended engineering sequence

### L7-A — Grammar and evidence review

- Prepare a per-example checklist for all 101 sentences: morphology, syntax, semantics, Turkish gloss, provenance, disputed areas.
- Collect independent review separately; the current review notes are project-assistant annotations.
- Test adversarial invalid clauses, especially mixed-case connectors, nominal words ending with `-en`, relative gap roles, case marking and nonfinite complements.
- Capture false positives and false negatives; passing automated tests is necessary but not linguistic proof.

### L7-B — Learner tools

- Build a version-selectable dictionary, exercise generator and explainable sentence tutor that cite source lines and owner decisions.
- Make a beginner curriculum using *only* ratified grammar and attested examples.
- Include optional experimental-lab mode for L6; never show experimental examples as ordinary textbook canon.
- Pilot exercises with consenting actual learners; no self-reported automated CEFR or fluency certifications.

### L7-C — AI teaching and translation models (future research)

A local model around **4B parameters** may be explored as an Alei tutor and draft translator, but is **not yet a trained Alei specialist**. The deterministic lexicon/parser remains the authority.

Proposed independent components:
- **Alei-Dataset:** provenance, license, approval level, split history, contamination flags.
- **Alei-Validator:** versioned dictionary lookup, morphology, narrow grammar diagnostics, uncertainty.
- **Alei-Bench:** public development tasks plus independently controlled unseen tests with separate custodians.
- **Alei-Tutor:** feedback based on cited normative examples, not free-form model guesses.
- **Alei-4B/LoRA:** only after enough legally usable high-quality data and evaluation exist. Do not promise a fluent model from 101 examples.
- **AleiFlow:** remains separate from the primary human language.

Evaluate translation adequacy, grounded vocabulary, uncertainty, consistency, role agreement, and original writing quality separately. Models must not see held-out gold answers or source material from hidden evaluations.

### L7-D — Speaker and literary evidence

A consenting pilot should separately test consonant contrast (`ñ` vs `ŋ`), vowel contrasts (`ı` vs `i`), stress, memorability, comprehension, emotional tone and literary interpretation. Record participant protocol and anonymized metrics before public claims.

## 4. Governance and release conditions

The following L6 proposals remain **unratified**: morphological passive `-il-`, middle `vo`, quantifier `sam`, concessive `şe-el`, productive relative-clause `ke` conventions and unreviewed counterfactual interpretations. They may live in experimental software without modifying Alei v1.0/v1.1.0.

The previously adopted **Alei** name, greeting and **Mirav/Miraven** v1.1.0 preference are retained. The historic Mivav forms are handled by documented compatibility rules; **Miravar** has not been adopted. Social honorifics and fixed grammatical choices must follow the versioned source, not inferred agent preferences.

Software releases can be tested, committed and shipped independently of *language-standard ratification*. Any future proposal must include conflicts, source evidence, examples, migration impact and an explicit owner decision.

## 5. Reproduction

```bash
python -m pip install -e .
python scripts/derive_data.py --check
python scripts/derive_v11.py --check
python scripts/validate_skills.py
python -m unittest discover -s tests -v

# Inspect one of 101 pinned source examples; metadata includes review provenance:
python -m alei_language.cli audit-examples --number 19

# Inspect a known v1.1.0 form using the conservative parser:
python -m alei_language.cli parse-ast "Mei da miraven sain." --version 1.1.0

# Run a *noncanonical* generative grammar experiment:
python -m alei_language.cli parse-ast "Eli peli süli Mei nera." --version 1.1.0 --mode l6

# Export only open development material, never a blind benchmark:
python scripts/export_alei_dataset.py --output /tmp/alei-examples.jsonl
python scripts/export_alei_dataset.py --output /tmp/alei-examples.jsonl --check
```

This engineering document is a scoped research plan, not a claim that research milestones, independent trials or model training have already happened.
