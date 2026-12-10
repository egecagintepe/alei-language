# Operation Standardization — L17
Date: 2026-12-10 · Development proposal, not normative adoption.

## Design principle

Preserve the human short-form language and explicit transparent semantic descriptions. Add precise mechanisms only where they carry distinctions that the existing rules cannot reliably express. The immutable source and current v1.1.0 stay unchanged. The L17 profile wraps L16 instead of modifying historical parsers.

## Consolidated grammar

The historical 18-gap [reconciliation](l17-gap-resolution.jsonl) distinguishes documented rules, partial support, experimental prototypes and open problems. In particular, teli means three, se is instrumental, and da/va are mutually exclusive tense particles in the working standard. Neither an old RFC nor a successful parse changes these meanings.

### Audible scope proposal
Hae and vau correspond to explicit written opening and closing brackets. They can be spoken as lexical boundary markers; no recordings, actual human listening or acoustic validation were performed. Choose either written brackets or audible markers in one input. A simple L16 sentence needs neither. Plain L16 questions and imperatives retain their original speech acts even when scope markers are used. Quoted literal strings are preserved unchanged; audible quoting conventions remain unimplemented.

### Operators
| Proposed form | Intended function | Boundary / compatibility |
| --- | --- | --- |
| sam hae DOMAIN vau hae CLAUSE vau | Universal quantification | Reuses L6 candidate sam; single bound subject/object ñi/ñin; context domain unresolved |
| jau hae DOMAIN vau hae CLAUSE vau | Existential quantification | At least one member of domain; one explicit bound gap |
| fau hae DOMAIN vau hae CLAUSE vau | Exclusive focus | Contextual alternatives, not numeric exactness; formal truth conditions remain open |
| ne hae CLAUSE vau | Whole-proposition negation | Distinct from attested pre-predicate ne |
| nau hae CLAUSE vau | Past experiential negation | Positive simple-past event under contextual interval; not automatically lifetime |
| şe / şe-el / şae with two groups | Conditional / concessive / counterfactual | No inference of actual antecedent truth or falsehood; şae avoids noncanonical da va stack |
| vo hae PATIENT EVENT vau | Middle/change event | Restricted to opening, closing, loss; no agent asserted |
| il hae PATIENT EVENT vau [optional agent group] | Passive | Restricted patient verbs; agent omitted or explicit; proposed analytic alternative to -il- |
| jor hae CAUSER vau hae EVENT vau | Causative | Explicit causer and event, no verified causality or separate causer tense |
| jü hae Meina EVENT vau | Hortative | Top-level first-person plural call, unmarked event tense |

Examples:

- Mei da falen lüran. — I opened the door.
- Vo hae lüra da falen vau. — The door opened (middle, agent not asserted).
- İl hae lüra da falen vau hae Mei vau. — The door was opened by me.
- Ne hae sam hae tüvan vau hae Mei da sileven ñin vau vau. — It is not the case that I read every book in the relevant domain.
- Jü hae Meina avelen lem ta vau. — Let's go home.

The lowercase passive particle il begins a sentence as İl, with dotted capital İ, not Il (which normalizes to ıl). The design keeps L6 suffix and older alternatives available for comparison; they are not silently mapped onto canonical meaning.

### Source-backed constructions restored
The profile supports selected simple constructions of v1.0 §4.9:
- Mei ri lem peli lavari Sai ri lem nera. — My house is bigger than yours.
- Mei el saelen sain. — I love you too (subject additive focus).
- Mei da sileven tüvanan el. — I also read the book (object additive focus).
- Mei naelen mi nemin. — I want some water (amount not numerical).

Comparative states support tense and polarity; nominal modifiers attach to a single unambiguous subject or object. These are bounded realizations of documented constructions, not proof that every possible focus/quantity use is implemented.

### Boundaries
Extended operator scopes compose with explicit groups and outer clause links. General nesting of new operators *inside* L16 ke complements or relatives is not implemented; ordinary L16 grouping is retained. New quantifier binders support one simple event gap, not general higher-order quantifier logic. No semantic evaluator assigns truth values to claims. Detailed reciprocal spatial vectors, precise surface relations, full temporal anchoring and automatic discourse resolution remain open. Earlier experimental L6/L9 profiles remain separately accessible.

## Numbers, units and equations
The L17 numeral profile keeps existing 0–9999 forms, and proposes dai for digitwise large decimals (up to 64 integer and 64 fractional digits), ne as a sign in typed numeric context, and joi for digit identifiers. Identifiers retain leading zeros and are never treated as numbers. Examples: joi zui zui zui pora davi is ID 00042; dai ena zui zui zui zui is the number 10000.

The science profile supports 27 explicit unit symbols and corresponding proposed spoken names. Existing sülav and fimar are retained for seconds and minutes. International-style loans and separate prefixes are experimental. Temperature conversion handles absolute Celsius and Kelvin exactly; temperature differences, arbitrary compound units and uncertainty propagation remain separate research problems. Four typed products are implemented: V=IR, P=VI, E=Pt and Q=It. The selected equation and operand types are explicit, and no measurement or empirical law applicability is inferred. Exact rational arithmetic avoids floating-point rounding.

## Reference across turns
The discourse tool accepts a list of speaker-labelled turns with explicit links from an expressed or omitted argument slot to an earlier expressed noun phrase. It rejects forward or absent targets. An omitted argument with no link remains unresolved. Even an explicit link is a caller assertion, not verified identity or consent. No utterance authorizes execution.

## Evidence and release gates
The [36 new compositions](../corpus/l17-standardization.jsonl) are controlled comparisons and human expressions with intended Turkish glosses. They are open development, not blind test items or independently verified translations. The combined export is 413 records, with historical provenance and duplicate surface grouping preserved. The regression suite checks the 143 previous L16 compositions plus these new examples and separate invalid inputs.

The [v1.2 working draft](../../governance/proposals/L17_V1_2_STANDARD_DRAFT.md) records choices and alternatives. The review command includes all 122 roots, all 18 historical gaps, written-feature-neighbor comparisons, marker and unit-name screening. No independent semantic or listener adjudication, owner adoption, specialist training or official version change has occurred.

## Reproduce
```bash
python -m alei_language.cli l17-message 'İl hae lüra da falen vau hae Mei vau.'
python -m alei_language.cli l17-number 00042 --direction encode --kind identifier
python -m alei_language.cli l17-science 'Feydur davi pada lume mili amper' --to A
python -m alei_language.cli l17-equation ohm 'Feydur davi A' 'Hedram teli Ω'
python -m alei_language.cli l17-discourse turns.json
python -m alei_language.cli l17-review
python -m alei_language.cli l17-corpus
python -m alei_language.cli l17-dataset
python -m unittest discover -s tests -v
```
