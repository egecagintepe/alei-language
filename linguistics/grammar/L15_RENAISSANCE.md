# L15 — Renaissance: human, scientific and epistemic communication

2026-12-10. Open development, experimental. No canonical vocabulary or grammar is adopted.

## Vocabulary and sound review

Twelve [candidate roots](../lexicon/l15-candidates.jsonl) extend humor, irony, tenderness, law, tax, wages, internet, encryption, backup restoration, allergy, feedback and hypothesis. With L9/L12/L14 this is 58 proposed roots; prior historical alternatives remain separate. The forms and selected derivations are screened against registered and conservatively generated forms, earlier proposals and L14 particles. Semantic distinction and actual frequency still need independent review.

The weighted written-form similarity audit compares all 58 roots and nine proposed particles with registered spellings and each other. Insertions/deletions cost two, selected feature-near substitutions cost one, other substitutions cost two. Pairs costing at most two are review targets, not proven acoustic confusions. No human perception results, recordings, phonetic distance calibration or claims of universal ease are provided. Test vowel contrast, consonant voicing and similar endings in quiet/noisy conditions before adoption. Humor and irony require discourse and contextual interpretation: a root alone cannot recognize a joke or infer speaker intent.

## Bounded integration

L15 reuses the L13 compositional core and L14 expression profile. It adds standalone attested social expressions and a subset of second-person or subjectless imperatives with optional initial Şira, based on v1.0 §4.8. It also applies one explicit L14 quantity to a direct object in an L13 proposition, preserving the exact AST path (including within a ke complement or conditional). It rejects multiple quantities or repeated marked heads when the target cannot be uniquely established. This is a deliberately conservative integration rather than a complete grammar; arbitrary modern states embedded in complex clauses, full L6/L9 integration, quantifier-negation semantics, quoted speech and automatic reference resolution are still pending.

- Mei da sileven döy teli tüvanan. — I read exactly three books.
- Mei hüy davi tüvanan va sileven. — I will read at most two books (focused object).
- Mei naelen ke Sai sileven bey teli tüvanan. — I want you to read at least three books.
- Şira, miraven mein. — Please help me.

Quantity labels preserve grammatical scope, not actual counts or authorization. The 22 [new examples](../corpus/l15-renaissance-expressions.jsonl) are project-AI open-development material, structurally checked, not independently validated translations. Their social exchanges model needs, help, gratitude, boundaries and apology.

## Information source and uncertainty

Optional written prefix notation attaches to one entire assertion: Liren: (claimed observation), Tiren: (claimed hearing), Lüminen: (claimed inference), Neyrek: (expressed doubt) or Veyrim followed by an exact probability and colon. These reuse lexical forms in a new experimental annotation convention; they are not adopted evidential particles or guarantees of truthful testimony. Probability is bounded from zero to one, decimal scale retained. The source and probability labels cannot yet co-occur. Questions, commands and greetings reject these annotations. No actual evidence, truth, permission or consent is verified.

## Scientific quantities

The scientific notation uses a selected quantity root, signed or unsigned Alei numeral, and case-sensitive international unit symbol. For example, Feydur davi pada lume mA expresses 2.5 mA; explicit conversion to A returns exactly 1/400 A. The unit table covers 22 symbols across eleven quantity types (length, time, mass, current, voltage, resistance, power, energy, frequency, force and thermodynamic temperature). Units of different types are incompatible. Negative absolute Kelvin temperature is rejected; affine temperature scales, compound units, significant-figure interpretation, larger input numbers and general equations are not implemented. Symbols are international notation, not spoken Alei names; the measurement itself is not verified.

## Reproduction

```bash
python -m alei_language.cli l15-message 'Mei naelen ke Sai sileven bey teli tüvanan.'
python -m alei_language.cli l15-message 'Veyrim zui pada növi lume: Eli da avelen lem ta.'
python -m alei_language.cli l15-science 'Feydur davi pada lume mA' --to A
python -m alei_language.cli l15-lexicon
python -m unittest discover -s tests
```

## Next gates

Prepare an explicit owner decision packet for the best candidates; compare competing forms with independent speakers, expand natural discourse including indirect speech, contrast humor/irony contexts without inferring intent, integrate remaining profiles after semantic conflict analysis, and run actual independent cross-model and human evaluations. No specialist model has been trained. No evidence of superiority over natural languages is claimed.
