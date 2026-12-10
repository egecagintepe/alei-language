# L8 — Reconcile before extending

Date: 2026-12-10. All new compositions and assessments in this pass are AI-authored open development material, not independently validated or owner-ratified language rules.

## 1. Historical gaps

The [reconciliation register](../../linguistics/grammar/l8-gap-reconciliation.jsonl) accounts for every one of the 18 records in the [historical register](../../linguistics/grammar/grammar-gap-register.jsonl). The original proposals remain intact.

- Four records concern rules already documented in the source, requiring tests rather than new grammatical machinery: coordination, negation scope, aspect/semantic-role separation, and numeral/nominal plurality.
- Two are partly documented: tensed state predicates and subjectless imperatives. Some lexical or hortative questions remain.
- Twelve remain open language-design investigations. These include voice, reference, lifetime negation, counterfactuals, concession, exclusivity, ordinals, participles, spatial precision, reciprocal direction and quotation.

The dispositions are preliminary source comparisons; they are not independent linguistic judgments. In particular, `teli` means three, `ve` means accompaniment, `se` is instrumental, and `fi` marks origin. Adding incompatible senses would require a deliberate proposal, not a parser shortcut.

## 2. Exact numbers for both audiences

The source standard §4.10 defines decimal digits, place names and `pada`. The new software supports a bounded normalized subset, not a complete numeral grammar:

```bash
alei number 321
alei number 1.50
alei number "ena pada lume zui" --direction decode
```

The integer range is 0–9999, with at most 64 fractional digits. Conversion preserves the decimal string's fractional zeros without floating-point rounding. An exhaustive regression round-trips each of the 10,000 supported integers; further tests cover exact fractions, malformed words and dotted/dotless I. The limits are software decisions. Larger values, signs, ordinals, alternative numeral spellings, numeric units and identifier-vs-quantity distinctions remain research questions. A rejected input is outside the supported subset, not necessarily an invalid Alei utterance.

## 3. Semantic roles and version correctness

The narrow clause parser now uses the chosen lexicon version. In the standard AST, subject and direct-object roles are derived from known lexical frames rather than always labeled Agent and Patient. An unregistered role stays unresolved. An imperative may leave an obligatory argument unexpressed; this is not evidence that valency is satisfied.

Examples:

- `Mei liren nüran.` — Experiencer=mei, Stimulus=nüra.
- `Mei miraven sain.` — Agent=mei, Beneficiary=sai (v1.1.0).
- `Mei naelen nemin.` — Experiencer=mei, Goal=nemi.
- `Mei ünaren nemin.` — need water, not know water; see lexemes:774 and attested example #30.

The `ünaren` frame previously mislabeled its source meaning as knowledge. The frame and L6 direct-object role mapping now reflect need. These repairs do not add official words. The AST and current valency inventory remain bounded; recognizing the surface structure does not prove semantic completeness or naturalness.

## 4. First paired communication scenarios

[The L8 scenario corpus](../../linguistics/corpus/l8-human-agent-scenarios.jsonl) includes eight human and eight agent communication intentions. It separates source-attested examples, novel candidate compositions, numeral-only payloads, and intentions whose wording remains unresolved.

Examples include past perception, future assistance, need and desire, returning home, completed reading, negated ability, questions and negative future action. Missing meanings are retained with null Alei output rather than silently invented. The corpus is public development data, not a held-out test or independent translation benchmark.

Next: review the candidate compositions individually; expand actual communication needs (time limits, task identity, numbers with units, error reporting, literary emotion); design competing realizations for the remaining high-impact grammar needs; and evaluate their cost, precision and learnability. A proposal is not adopted by writing it here.
