# L16 — Operation Civilization
2026-12-10 · Experimental research profile, not a canonical language release.

## Purpose and scope

The project moves from small feature increments to consolidated operations. L16 combines vocabulary development, productive grammar, human literature and technical communication, provenance-preserving corpora, and explicit version preparation. Human expression and computational precision remain complementary goals; deterministic recognition is not proof of human naturalness.

## Vocabulary expansion

The [64 new candidates](../lexicon/l16-candidates.jsonl) cover eight concepts each in culture, psychology, philosophy, economy, government, education, technology and science. The initial screen left six concepts unresolved; a second pass with alternative forms and diversity heuristics supplied collision-screened candidates for all 64. Each record has a definition, semantic contrasts, alternatives and selected nominal derivations (object, plural and plural-object). The candidate audit compares registered forms, earlier proposals, selected productive morphology and ordered pairs of canonical roots. No claim of complete compound segmentation, independent semantic novelty or acoustic validation is made.

The catalog exposes 519 distinct nominal head strings, 74 quality strings and 105 registered verb strings from v1.1.0 and the L9/L12/L14/L15/L16 experimental registries. These are not 698 new canonical words. Root nominal use is a research-profile convention; not every root is countable. Verb frames are selected from the earlier profiles and manually specified semantic-role proposals; unframed predicates remain outside the parser's supported subset. The normative lookup is unchanged.

## Productive grammar

`alei-l16-civilization-dev-1` recognizes:

- SVO, SOV, explicit nominal/pronominal subjects, omitted embedded or imperative subjects, tense, aspect and polarity.
- Productive noun phrases with recursive possession, up to three quality modifiers, exact integer counts in the inherited 0–9999 codec, L14 quantity/ordinal particles and direct-object marking.
- Zero-copula nominal, quality and spatial predicates; up to three postpositional adjuncts.
- Polar and content questions with case-marked miva/keli, location vena, vera selection and orai/vela/hiva adjuncts.
- Scoped coordination and conditionals, and recursively embedded ke complements for selected modal, cognitive and reporting predicates.
- Direct quotation preserving the quoted string, indirect speech, and the L15 written source/probability labels. Neither an assertion nor a quotation establishes truth.
- Proposed relative construction `rö [ ... ]` with an explicit bound subject gap `ñi` or object gap `ñin`. Exactly one gap is required within the relative's binder; the head is marked before the relative. These are experimental function forms and explicit written brackets are a scope notation, not spoken-language adoption.
- Existing transparent semantic descriptions as nominal heads, using the conservative source AAK analyzer. Inflected descriptions preserve the underlying head/role/value expression, and exact identity remains unknown.

Examples:

| Alei (experimental) | Intended Turkish |
| --- | --- |
| Mei da sileven tüvanan rö [ Sai da yelaren ñin ]. | Senin yazdığın kitabı okudum. |
| Mei da liren leran rö [ ñi da yelaren tüvanan ]. | Kitabı yazan kişiyi gördüm. |
| Eli da vesen ke [ Mei ne aydemen rümalan ]. | Paylaşıma rıza göstermediğimi söyledi. |
| Mei da vesen: "İnsan × AI — Alei!" | “İnsan × AI — Alei!” dedim. |
| Mei naelen ke [ Sai sileven bey teli tüvanan ]. | En az üç kitap okumanı istiyorum. |
| Mei liren meyar-li-reş-ze-seliman. | Tipik kırmızı ve tatlı bir meyve görüyorum; kesin türü bilinmiyor. |

The parser bounds depth and input size and rejects ambiguous nominal surfaces or multiple successful clause parses. It reports unexpressed arguments and experimental words. The labels for selected semantic roles are hypotheses, not independently adjudicated valency. The profile does not implement complete discourse reference, arbitrary passive/voice, all L6/L9 special constructions, all quantifier/negation semantics, spoken relatives, or full scientific unit speech; earlier explicit commands remain available. No inferred consent, authorization, evidence, real identity or external state is provided.

## Corpus and learning evidence

The [L16 corpus](../corpus/l16-civilization.jsonl) contains 143 AI-authored sentences: 64 lexical contexts, a 19-line story, 22 human conversational lines, 22 scientific/agent lines and 16 civic/education lines. Every new root is used in at least one sentence. CI checks structural recognition and normalized AST reparse stability, not the correctness of the intended translations or their literary quality.

The unified export contains 377 records, including the previous 140-record export, 11 resolved L8 intentions, 19 resolved L9 intentions, 24 L11 dialogue turns, 18 L14 expressions, 22 L15 expressions and 143 L16 compositions. Unresolved intents are logged rather than invented. Original provenance is retained; duplicate normalized surfaces are reported and not represented as distinct meanings. This is public development data, not a held-out evaluation or certified training corpus. Benchmark answer keys are not added to the export.

## Version preparation

The [122-root decision register](../../governance/proposals/l16-v1.2-candidate-decisions.jsonl) and [v1.2 preparation plan](../../governance/proposals/L16_V1_2_RELEASE_PLAN.md) record all proposals, not approvals. The previous 58 candidates have been triaged by the project AI: 50 prepare for owner review, seven require further comparison and one is deferred. The 64 new candidates need independent review. No canonical file, default language version or owner decision has changed.

## Reproduction

```bash
python -m alei_language.cli l16-inventory
python -m alei_language.cli l16-lexicon
python -m alei_language.cli l16-review
python -m alei_language.cli l16-lookup arüva
python -m alei_language.cli l16-message 'Mei da sileven tüvanan rö [ Sai da yelaren ñin ].'
python -m alei_language.cli l16-corpus
python -m alei_language.cli l16-dataset
python -m unittest discover -s tests -v
```

Next operations are consolidated, not micro-releases: a standardization and independent review operation; an Academy, literature and everyday coverage operation; and an independent human/agent communication and evaluation operation. Results determine later language adoption or model-training decisions.
