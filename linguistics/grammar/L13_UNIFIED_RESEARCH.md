# L13 — Combined grammar core, mathematics and discourse

2026-12-10. Experimental research software. No normative language rule is adopted.

## Combined grammar

The L13 core reuses L12 noun-phrase and leaf-clause handling while adding L10 SOV focus and outer clause links. It permits an assertion, polar question, one conditional, or two linked clauses (ya, lia, sira). Selected modal ke complements nest to four levels; both SVO and SOV are available in leaf clauses. A root subject is explicit. An unexpressed subordinate subject remains unknown.

Example: `Şe Sai ne yelen ke Mei ri tüvanan sileven, Mei va miraven sain.` Intended reading: if you cannot read my book, I will help you. The subordinate reading subject is omitted, not automatically resolved. The object precedes its verb and contains a possessor. Negation belongs to the modal predicate, not the reading predicate.

An initial pronoun followed by ri in a subordinate focused object must not be consumed as an overt subject. A regression test covers this boundary. All normalized encodings preserve selected word order; the decoder rejects unsupported or multiply parsed forms.

L6 and L9 special constructions remain separately available in their existing commands. They are **not** merged into the L13 core or used as silent fallbacks. Arbitrary nested coordination, general relative clauses, passive, exclusive quantification, quotation and semantic selection remain unresolved. This is a combined L10/L12 subset, not a complete Alei parser.

## Mathematics

The math laboratory combines the existing unsigned numeral codec with explicitly spaced ASCII notation for +, -, *, /, =, < and >. Signed operands are experimental notation, not new spoken morphemes. A single binary operation is supported. Exact rational arithmetic avoids floating point rounding; operand decimal scale is retained.

Recognized existing time-unit labels: sülav, fimar, rülam, üravi and lüman. Addition and comparison require identical units (or both dimensionless). Multiplication of two units and inverse/mixed-unit division are rejected. Equal-unit division yields a dimensionless ratio. There is no implicit conversion, no general dimensional algebra or claim that a physical measurement was verified. Calendar duration semantics remain context-dependent.

## Discourse

Each turn supplies speaker, Alei text, and an explicit map of role slots to opaque reference labels. The engine records where a label occurs across turns; an omitted label remains unbound. Repeated words, pronouns, role labels and external IDs do not prove actual referent identity, completion, permission or truth. No actions are performed or authorized.

## Vocabulary and corpus

The targeted 26-concept inventory includes ten existing registered forms, six already proposed L9/L12 roots, four transparent semantic descriptions, and six unresolved concepts. The four descriptions preserve unknown exact identity, and their grammatical parsing does not establish semantic equivalence. This is not the full vocabulary and does not add 26 roots. The existing 270 canonical roots and 26 experimental roots are unchanged.

A ten-line narrative and seven-turn scripted agent exchange supply 17 new AI-authored development compositions. The dataset tool combines the L12 123 records with these 17; repeated normalized surfaces are reported, not silently counted as distinct new utterances or removed. Different glosses of a repeated surface may depend on context. All records are open development data, not independent evaluation or training-ready material.

## Commands

```bash
python -m alei_language.cli l13-message 'Şe Sai ne yelen ke Mei ri tüvanan sileven, Mei va miraven sain.'
python -m alei_language.cli l13-math 'ena / teli'
python -m alei_language.cli l13-discourse turns.json
python -m alei_language.cli l13-coverage
python -m alei_language.cli l13-dataset
python -m unittest discover -s tests
```

Example turns.json (external labels only):

```json
[
  {"speaker":"A","text":"Mei va tavreken leriman.","bindings":{"clause.Patient":"task-42"}},
  {"speaker":"B","text":"Mei va tavreken leriman.","bindings":{"clause.Patient":"task-42"}}
]
```

Next: integrate the remaining reviewed grammar mechanisms only after conflict analysis; design quantifier and unit syntax; review candidate roots for an owner decision; run clean-session independent model experiments and human learning studies. No specialist model is trained.
