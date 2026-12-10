# L12 — Language depth, scientific vocabulary and expressive texts

Date: 2026-12-10. Experimental research software and AI-authored compositions. No new normative Alei rule or root is adopted.

## Vocabulary

The [L12 candidate registry](../lexicon/l12-candidates.jsonl) adds twelve proposals distinct from the existing 270 roots and fourteen L9 candidates. The audit checks exact collisions with registered spellings, historical alternatives, and selected candidate derivatives, plus orthography and near-neighbor edit distance. It does not prove acoustic distinctness or semantic novelty.

| Candidate | Proposed meaning | Important contrast |
|---|---|---|
| Dovam | physical energy | Zürel: electrical energy |
| Teymur | matter | particular material or object |
| Hegor | physical force | Haur: willpower; Tükar: heaviness |
| Döşem | temperature | warmth, coldness, heat transfer |
| Şevrim | measurement | computation, experiment |
| Şevrak | measurement unit | number or measured quantity |
| Şayver | propositional truth | evidence or certainty |
| Deyrem | regret | sadness or unrealized wish |
| Beymor | promise | contract or authorization |
| Dovrel | clock device | time or unit of time |
| Güdem | interior region | proximity |
| Beydor | exterior region | distance |

These roots are proposed, not adopted. Units, dimensional compatibility, evidence, truth conditions and geometric relations remain underspecified. Some candidate words are only registry entries, not grammar vocabulary.

## Productive noun phrases

The L12 profile uses a conservative composition of the source's adjective-before-noun, cardinal-before-noun, possession and object-marking rules (§§4.2, 4.4, 4.5, 4.10). It chooses a single normalized order for combined modifiers: optional pronoun + ri, optional digit, optional quality, noun head with optional plural and object marking. This exact combined order is an experimental design choice, not a canonical amendment.

- `Sai ri leman`: your house, as a direct object.
- `davi neyi tüvanan`: two new books, as a direct object.
- `Mei ri davi tüvannan`: my two books, explicitly plural-marked as a direct object.

A single adjunct after the object may use lo, ta, fi, se or ve. The decoder enumerates possible boundaries and rejects non-unique analyses. The ta label deliberately remains direction-or-recipient. No real location, referent, unit or entity identity is inferred.

## Nested complements

Source §4.7 documents ke with desire, ability and need. This bounded recursive profile permits at most four clause levels, with independent tense, aspect, negation, and explicit or omitted subordinate subjects. The matrix subject must be explicit. Omitted subordinate subjects and objects are reported as unexpressed; the program does not infer control or coreference. The profile is SVO only, and is separate from L10 (which preserves SOV and two-clause links). It does not yet implement arbitrary coordination combined with embedding, recursive possession, imperatives, relative clauses or unlimited quantification.

`Mei naelen ke Sai yelen ke sileven davi neyi tüvanan.`

Intended: I want you to be able to read two new books. The subject of the innermost reading clause is not overtly expressed; its intended interpretation depends on context and must be independently reviewed.

`Mei ne yelen ke şevrimen döşeman.`

Intended: I cannot measure the temperature. Negation modifies the ability predicate, not the measurement clause.

## Expressive texts and data preparation

The [L12 expressive corpus](../corpus/l12-expressive-texts.jsonl) contains 22 AI-authored development lines: a six-line short narrative, four-line poetic sketch, six scientific messages and six agent messages. All lines are checked by the bounded L12 parser. This is structural recognition, not independent translation or literary quality validation.

The source-separated data exporter combines 101 historical examples and 22 L12 compositions into 123 records. Each retains provenance and review status where available, with a deterministic content digest. All are open development material and explicitly ineligible for blind evaluation. No training has been run; the data is not certified training-ready.

## Reproduce

```bash
python -m alei_language.cli l12-lexicon
python -m alei_language.cli l12-message 'Mei naelen ke Sai yelen ke sileven davi neyi tüvanan.'
python -m alei_language.cli l12-message 'Mei da liren şevanan nasel lo.'
python -m alei_language.cli l12-dataset
python -m unittest discover -s tests -v
```

Next: unify compatible L10/L12 structures, compare alternative semantic roles and quantifiers, review both candidate registries, design exact units and scope, and run actual independent model experiments and consenting human pilots. A small specialist model remains a later research stage, contingent on sufficient reviewed data and independent evaluation.
