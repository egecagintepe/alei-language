# Alei — Human Language & Engineering Roadmap

_Last verified: 2026-12-10. This is a **working execution plan**, not a language-standard amendment._

Alei has two coordinated development streams: **the human language** (pronunciation, grammar, vocabulary, usage and literary expression) and **the software/research infrastructure** (versioned corpus, parsers, learning tools, evaluations and future models). Implementing a feature, passing CI, or merging a PR **never adopts a linguistic rule**. Adoption requires an explicit dated owner decision under [Governance](GOVERNANCE.md).

## Research direction

[Alei dual-audience research charter](research/DUAL_AUDIENCE_RESEARCH_CHARTER.md) defines the central question: can AI iteratively develop an accessible, economical human language that also supports precise machine and agent communication under predetermined criteria?

The AI-led workflow does not require the owner to already speak Alei or personally perform every dialogue. Human participants are needed later for independent evidence of learnability and naturalness. The owner retains authority over changes to the official standard.

Current research work: [L8 lexical proposal triage](linguistics/lexicon/L8_LEXICAL_PROPOSAL_TRIAGE.md); descriptive source-corpus cost report: `python -m alei_language.cli surface-cost`. Cost counts are not tokenizer efficiency or evidence of equivalent meaning.

**L8 progress:** [grammar reconciliation and numeral/role tooling](docs/audits/L8_GRAMMAR_RECONCILIATION.md). All 18 historical grammar gaps have initial source comparisons (four existing-rule cases, two partial cases, twelve open investigations). The exact bounded numeral codec and semantic role fixes are software work, not new linguistic adoption. The first [human/agent scenario corpus](linguistics/corpus/l8-human-agent-scenarios.jsonl) supplies 16 development intentions, including unresolved entries.

**L9 progress:** [expressive expansion research packet](linguistics/grammar/L9_EXPRESSIVE_EXPANSION.md), [14-root candidate registry](linguistics/lexicon/l9-candidates.jsonl), and [24 human/agent scenarios](linguistics/corpus/l9-expressive-scenarios.jsonl). All five previously unresolved L8 scenario intentions now have explicit experimental prototypes. The isolated `l9-message` codec covers eight bounded construction families and reports unresolved context; `l9-lexicon` audits selected candidate forms without changing canonical lookup. No language-standard changes have been ratified. Independent reviews, naturalness and generalized grammar remain pending.

**L10 progress:** [compositional grammar and Academy](linguistics/grammar/L10_COMPOSITIONAL_ACADEMY.md). The experimental L10 profile combines grammatical slots, two-clause links, conditional scope and optional external reference labels. The open development benchmark enumerates 52,704 single-clause combinations; the Academy offers eight source-backed lessons. These are software consistency checks and learning aids, not independent linguistic validation.

**L11 progress:** [open-development Alei-Bench protocol](research/L11_BENCH_PROTOCOL.md) implements 24 schema-guided interpretation cases, typed field and uncertainty scoring, a 17-case cross-model transmission cohort, answer-separated exports and [two scripted 12-turn dialogues](linguistics/corpus/l11-dialogues.jsonl). No independent model/human evaluation has been run. The public cases are not hidden gold.

**L12 progress:** [language depth](linguistics/grammar/L12_LANGUAGE_DEPTH.md) adds twelve experimental root candidates (26 across L9/L12), productive bounded noun phrases, postpositions and recursive ke complements, 22 literary/scientific/agent compositions and a provenance-separated 123-record development dataset. It does not adopt new language rules, train a model, or establish independent semantic validity.

**L13 progress:** [combined research core](linguistics/grammar/L13_UNIFIED_RESEARCH.md) combines L10/L12 focus, noun phrases, complements and outer links; adds exact symbolic arithmetic, explicit cross-turn reference labels, 26-concept triage and 17 compositions in a 140-record development export with repeated-surface audit. L6/L9 special mechanisms remain separate, no new rules are adopted, and independent evaluation remains pending.

**L14 progress:** [modern language maturation](linguistics/grammar/L14_MODERN_LANGUAGE.md) reviews all 26 L9/L12 root candidates, proposes twenty further modern concepts (46 candidates total), introduces bounded experimental quantity, spoken arithmetic and human-state/modern-predicate profiles, and adds 18 open-development expressions. These profiles remain opt-in and separate from the L13 core. No linguistic ratification or independent evaluation is claimed.

**L15 progress:** [Renaissance](linguistics/grammar/L15_RENAISSANCE.md) adds twelve roots (58 total), weighted written-form review, bounded integration of L13 propositions with L14 expressions and quantified object scope, social imperatives, written information-source annotations, exact scientific unit conversions and 22 open-development examples. No normative adoption or independent evaluation.

**L16 progress — Operation Civilization:** [consolidated research profile](linguistics/grammar/L16_CIVILIZATION.md), 64 new roots across eight fields (122 proposals total), productive 519-head nominal catalog, relative/quotation/reported-speech grammar, nested scope and transparent-description noun phrases, 143 new expressions, 377 provenance-preserving development records, and [v1.2 decision preparation](governance/proposals/L16_V1_2_RELEASE_PLAN.md). No canonical adoption or independent validation.

**L17 progress — Operation Standardization:** [integrated scope and science profile](linguistics/grammar/L17_STANDARDIZATION.md), 122-root proposal review, 18-gap reconciliation, audible grouping, logical and voice operators, restored comparisons/focus, large exact numerals, spoken unit proposals, explicit discourse links, 36 controlled examples and 413 development records. [v1.2 working draft](governance/proposals/L17_V1_2_STANDARD_DRAFT.md) and [listening protocol](research/L17_LISTENING_PROTOCOL.md) are unratified; external review and owner decisions remain open.

**L18 progress — Operation Living Language:** [120 everyday candidates and living grammar](linguistics/grammar/L18_LIVING_LANGUAGE.md), 512 total roots across official and proposed inventories, 884 dictionary rows, 274 authored records plus 360 controlled variants, 1047 combined development records, [36-lesson Academy](docs/learners/L18_LIVING_LANGUAGE_GUIDE.md) and [offline web reader](docs/site/living.html). [120 new root proposals](governance/proposals/l18-vocabulary-addendum.jsonl) remain unratified. Independent learner/listening trials are not yet run.

**L19 progress — Operation Intelligence:** [measured research report](research/L19_INTELLIGENCE_REPORT.md), 62 typed cases, 386/386 fields recognized by deterministic profile, 148 controlled perturbations, real cl100k/o200k cost measurements, equal-budget byte-BPE pilot, provenance-aware splits and quarantines, [external experiment protocol](research/L19_EXTERNAL_PROTOCOL.md). No independent model or human results, no specialist model training, no canonical adoption.

## Consolidated operations ahead

1. **Operation Standardization (development delivered):** L17 prototypes and v1.2 draft prepared. Remaining independent sound/meaning adjudication, finer spatial/temporal syntax, full embedding and explicit adoption gates are carried into the next operation; no release without owner decisions.
2. **Operation Living Language (development delivered):** daily-life coverage, literature, Academy, trilingual dictionary, offline reader and provenance-separated corpus delivered. Actual independent human comprehension/listening pilot remains pending.
3. **Operation Intelligence (development and measured pilot delivered):** reproducible deterministic and tokenizer measurements, comparable model packets, private custodian support and data-quality gates. External model/human experiments and independent validation remain pending.
4. **Operation Validation:** independent adjudication of the candidate lexicon and corpus, fresh private scenarios, actual external model transmissions and human study; prepare a bounded owner-reviewed v1.2 adoption set. Train a specialist only after the documented quality and rights gates pass.

## Verified baseline

| Area | Verified state | What remains |
| --- | --- | --- |
| Official language standard | Immutable v1.0 standard; owner-ratified v1.1.0 name **Alei**, preferred **Mirav/Miraven** (AD-2026-001/002) | No owner-ratified L6 language version |
| Roots and examples | 270 pinned v1.0 roots, 101 source-attested example sentences | Source data is not independent human validation |
| Concept inventory | 100 prioritized concepts: 61 officially represented, 21 proposed compounds, 10 proposed roots, **8 unresolved gaps** | Review proposals, collisions, intended meanings and usage before adoption |
| Grammar gap register | 18 candidate gaps: **4 critical**, 9 high, 5 medium | Triage each against the actual standard; the register includes outdated or conflicting proposals |
| Working code | Bounded standard parser, experimental opt-in L6 parser, read-only 101-example audit, reproducible open-development dataset export, learner practice, word-level phonology profile | Better diagnostics, evidence provenance, human validation, independent evaluation |
| Automation | 267 deterministic tests passed in last verified L18 `main` CI | CI is software evidence, not proof of spoken Alei |
| Specialist model | Research architecture for a future small (e.g. 4B) model | No trained Alei-specialist model, no justified training dataset or published model benchmark |

Evidence: [v1.1 owner decisions](governance/decisions/README.md), [concept inventory](linguistics/lexicon/concept-priority.jsonl), [grammar gaps](linguistics/grammar/grammar-gap-register.jsonl), [L7 engineering plan](docs/ALEI_LANGUAGE_ENGINEERING_L7.md), [research roadmap](research/roadmap.md), [101-example source](data/example-sentences.jsonl). Counts here refer to records in those files, not to independently validated human vocabulary coverage.

## Operating model: two tracks, one source of truth

**Track H — Human language:** We converse in real Alei, write everyday and literary material, try translations, identify communication failures, weigh alternatives, and refine the *proposed* grammar and lexicon. A named human owner makes the final normative decision, recorded by version.

**Track E — Engineering:** Maintain tools and tests, inspect corpus evidence, detect contradictions, keep proposed structures isolated, build learning materials from ratified material, and prepare reproducible research. Engineering can proceed without waiting for owner decisions, as long as it does not change canon.

All new Alei writing must clearly state whether each novel expression is attested, candidate-derived, experimental, or unresolved. An AI's confidence, a passing parse or a successful translation is not adoption evidence.

## Execution gates

### Gate 0 — Freeze trustworthy baseline (immediate)

**Owner conversation:** Decide the spoken stress of **Alei**: regular penultimate /ˈa.lei̯/ vs a specific greeting exception /aˈlei̯/ ([issue #11](https://github.com/egecagintepe/alei-language/issues/11)). The existing text contains conflicting evidence; do not silently decide.

**Engineering tasks:** Review source-to-grammar inconsistencies, label experimental examples clearly, verify normative versus proposal status, and inspect the 101 example annotations. The 101-example source and assistant-authored reviews must not be presented as an independent linguistic trial.

**Exit evidence:** Source-backed discrepancy register; no unintended standard edits; reproducible tests and audit report.

### Gate 1 — Establish practical conversation (highest language priority)

**Owner conversation:** Use a constrained dialogue in Alei (greeting, meeting, needs, help, location, plans, feelings). Mark the exact points where meaning cannot be expressed, where wording sounds unnatural, or where multiple interpretations collide.

**Engineering tasks:** Make a prioritized gap inventory from actual dialogue attempts; build source-cited learning aids and diagnostics. Preserve the original sentences alongside user-suggested alternatives. Reuse existing [concept inventory](linguistics/lexicon/concept-priority.jsonl).

**Initial lexical targets:** Eight unresolved concepts in the 100-entry inventory include crossing, star, epistemic doubt, affective clash, politeness register, middle/getting lost, counterfactual would, and poetic vocative. These are **needs**, not adopted words. The 10 proposed roots and 21 proposed compounds are **not** canonical merely because they appear in a dataset.

**Exit evidence:** A small independently reviewed dialogue set with explicit gaps and revision history; no fabricated “fluent” speaker claims.

### Gate 2 — Review difficult grammar before expanding it

**Owner conversation:** Compare alternate expressions for state vs. event, direct/transitive vs. passive/middle, reference and zero-anaphora, conditional/concessive/counterfactual, relative clauses, quantifier scope, and imperative/hortative use.

**Engineering tasks:** Reconcile the 18-gap register with existing v1.0/v1.1.0 rules. Present the soundness, naturalness, backwards-compatibility and collision implications for each candidate; include positive and negative minimal pairs. Do not assume all four “critical” gaps still require a new morpheme: for example, the v1.0 standard already mentions certain pronoun-dropping contexts.

**Exit evidence:** An owner-readable decision packet for each proposed rule: alternatives, examples, failure cases, version impact, and an explicit choice to adopt/defer/reject. Unchosen options remain experimental.

### Gate 3 — A real learner and literary pilot

**Owner conversation:** Read aloud or review permitted Alei texts, test emotional nuance, compare Turkish glosses, and assess intelligibility with real people who consent to participate.

**Engineering tasks:** Separate independent reviewers from authors and AI-generated examples; measure comprehension and grammar error rates with an agreed protocol. Expand exercises gradually using audited material. No invented CEFR levels, fluency scores, or “human-validated” labels.

**Exit evidence:** Traceable pilot protocol and results, an updated beginner curriculum, and independently reviewed examples.

### Gate 4 — Robust AI translation, research and optional local model

**Owner conversation:** Define intended uses: daily conversation, novels/poetry, tutor, translator, or small local Alei speaker. Prioritize human language quality over a programming language.

**Engineering tasks:** Versioned datasets with source rights and leakage tracking; held-out evaluations created separately from development data; independent model/human comparisons; model-assisted tutoring with grounding and abstention. Consider a 4B/LoRA system **only** after sufficient high-quality data and baselines are available.

**Exit evidence:** Demonstrated cross-model meaning preservation, uncertainty behavior, independently held-out metrics, and repeatable release artifacts. [AleiFlow](README.md) stays a separate experiment.

## Immediate tracking references

- [Issue #2 — 101 example human review](https://github.com/egecagintepe/alei-language/issues/2).
- [Issue #3 — semantic role/type evidence](https://github.com/egecagintepe/alei-language/issues/3).
- [Issue #4 — independent AI speaking/translation evaluations](https://github.com/egecagintepe/alei-language/issues/4).
- [Issue #5 — human speaker trials](https://github.com/egecagintepe/alei-language/issues/5).
- [Issue #11 — Alei greeting stress](https://github.com/egecagintepe/alei-language/issues/11).
- [Official and historical decision records](governance/decisions/README.md), including open historical `Mivavar/Miravar` status.

**Release distinction:** “Merged into main” means **software shipped**. “Owner adopted” means **the language changed**. These cannot be conflated.
