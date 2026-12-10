# L14 — Modern language maturation
2026-12-10. Experimental research package. No canonical vocabulary or rule is adopted.

## Design objectives
Alei should accommodate interpersonal communication, literature, daily life, scientific work and machine communication without requiring a separate language for each. Preserve the human short-form and transparent-semantic distinction. "Best" is an empirical multi-objective research question, not a claim: measure learnability, adequacy, acoustic distinction, ambiguity, cost and independently assessed meaning preservation.

## Vocabulary
The [20 new candidate roots](../lexicon/l14-candidates.jsonl) cover human relationships and health-adjacent daily needs, privacy and identity, and physical quantities. Each record includes a bounded definition, contrast references and licensed experimental derivations. Examples: mass is distinct from weight; power from energy; authentication from authorization; consent from a contract or silent acquiescence.

The [prior review](../lexicon/l14-prior-review.jsonl) covers all 26 L9/L12 candidates. Dispositions are advance (further review), compare (alternative or semantic/phonetic comparison needed), and defer. None means ratification. In particular, the v1.0 §4.10 reference to Beral for units and price conflicts with its narrow root gloss (price/cost); compare Şevrak and compositional alternatives before a normative decision.

The audit screens new root spelling and selected candidate derivatives against canonical records, historical candidates, prior experimental forms and conservatively generated standard morphology. Root edit distance is at least two against the screened root/registered-form neighborhood. No guarantee is made about speech perception, compound segmentation, all possible derivatives, or semantic novelty. The recurring spelling shapes in earlier and new candidates warrant actual auditory testing.

## Explicit quantity
The separate experimental quantity profile proposes a prefix particle, normalized cardinal expression, and noun head with optional object marking.

| Phrase | Intended reading |
| --- | --- |
| döy teli tüvan | exactly three books |
| bey teli tüvan | at least three books |
| hüy teli tüvan | at most three books |
| gö teli tüvan | third book |

These four particles are proposals, not entries in the official function-word registry. Counts use the existing bounded integer codec (0–9999); ordinal zero is excluded. This profile covers only noun-phrase quantity, not the scope of negation or quantification over full clauses, universal/existential quantification, or implicit identity.

## Spoken arithmetic
Proposed particles veş (addition), dör (subtraction), güy (multiplication), jüm (division), hös (equality) permit a single binary expression of unsigned dimensionless Alei numerals. Exact rational computation reuses L13. For example, ena jüm teli represents one divided by three, returning numerator 1 and denominator 3. Signed operands, physical units, compound equations and comparison syntax are not implemented in the spoken profile; the L13 symbolic profile remains separate. Test auditory discrimination before adoption.

## Human states and modern predicates
The bounded expression profile uses the source zero-copula rule (§4.4) for selected canonical and proposed qualities, with explicit pronoun subjects, optional tense and negation. Selected verbal frames cover consent, forgiveness, identity validation and measuring quantities. It supports assertions and polar questions, but not arbitrary noun phrases or nested clauses.

- Mei yövari. — I am tired.
- Mei teyşeni. — I feel lonely.
- Mei löşaren sain. — I forgive you.
- Mei ne aydemen rümalan. — I do not consent to sharing.
- Mei du şevrimen feyduran. — I am measuring electric current.

The [18 development expressions](../corpus/l14-modern-expressions.jsonl) are AI-authored and structurally checked. They are not independent translations or speaker data. A parsed consent or identity statement is not verified consent, identity, permission or truth. A grammar profile never authorizes an action.

## Commands
```bash
python -m alei_language.cli l14-lexicon
python -m alei_language.cli l14-quantity 'hüy teli tüvan'
python -m alei_language.cli l14-math 'ena jüm teli'
python -m alei_language.cli l14-expression 'Mei ne aydemen rümalan.'
```

## Remaining gates
L14 profiles are explicit opt-in laboratories, not yet integrated into L13's general compositional core; L6 and L9 special constructions also remain separate. Prior 26 candidates were reviewed by the project AI, not independent linguists. The new particles and 20 roots remain unadopted. No blind evaluation, human learning trial or specialist model training occurred. Prioritize an owner decision packet, independent sound/meaning review, broader discourse and quantifier scope, and actual cross-model experiments before any claim of superiority.
