# Alei — An Open Human-First Constructed Language

[![License: Apache-2.0](https://img.shields.io/badge/Code-Apache--2.0-blue.svg)](LICENSE)
[![Docs: CC BY 4.0](https://img.shields.io/badge/Docs-CC%20BY%204.0-lightgrey.svg)](LICENSE-DOCS)
[![Standard: v1.0 / v1.1.0-RC](https://img.shields.io/badge/Standard-v1.1.0--RC-green.svg)](standard/README.md)
[![Language: Alei](https://img.shields.io/badge/Language-Alei-teal.svg)](governance/decisions/README.md)

**Alei** is an open, human-first constructed literary language engineered for clear expression, transparent semantic composition, and poetic elegance. **Alei** is the official owner-approved name of the language ([AD-2026-001](governance/decisions/README.md)); `Alei!` serves as its universal greeting ("Hello!").

The language combines a productive, easy-to-learn grammatical root core with an analytical **transparent semantics layer** that allows concepts to be described through explicit attribute roles (such as source, color, taste, purpose, or material) without resorting to opaque or arbitrary naming.

> [!NOTE]
> **Human Alei first:** Alei is designed for human speakers, writers, and learners. The separate *AleiFlow* project is an isolated experimental programming-language track and is not the primary mission of this repository.

[Türkçe Tanıtım (README.tr.md)](README.tr.md) · [Start Here Guide](docs/start-here.md) · [Grammar Reference](docs/grammar.md) · [Standard Specification](standard/README.md) · [Interactive Docs Site Preview](docs/site/index.html)

### Research results — Operation Intelligence (L19)

[Measured pilot report](research/L19_INTELLIGENCE_REPORT.md) · [Raw measured results](research/results/l19-measured-development.json) · [External evaluation protocol](research/L19_EXTERNAL_PROTOCOL.md)

The deterministic parser recognized 62/62 public schema-guided cases and 386/386 fields. On 42 intended paired messages, Alei uses more tokens than Turkish and English with the measured cl100k_base and o200k_base encodings. A small equal-budget Alei-specific byte-BPE pilot reduced token counts on 47 public validation records, but is not a model or independent language evaluation. External model/human studies and specialist training have not run.

```bash
python scripts/run_l19_experiments.py
python -m alei_language.cli l19-reference
python -m alei_language.cli l19-baseline
```

### Current research — Operation Living Language (L18)

The [L18 research profile](linguistics/grammar/L18_LIVING_LANGUAGE.md) adds 120 everyday root proposals, bringing the combined inventory to 512 roots (270 official working roots and 242 experimental candidates), a searchable 884-row Alei–Turkish–English dictionary, 36 lessons and 1,047 public development records. The new 634 records comprise 274 AI-authored contexts/text lines and 360 controlled exercises. See the [offline reader](docs/site/living.html) and [learner guide](docs/learners/L18_LIVING_LANGUAGE_GUIDE.md). Clone the repository and open `docs/site/living.html` locally; no service is required.

The [L17 standardization draft](governance/proposals/L17_V1_2_STANDARD_DRAFT.md) is unratified; the official working language remains v1.1.0. Independent human and model validation are pending.

```bash
python -m alei_language.cli l18-dictionary mother --language en
python -m alei_language.cli l18-message 'Mei da liren mei ri mayenan.'
python -m alei_language.cli l18-academy
python -m alei_language.cli l18-lesson text-story --reveal
```

---

## 1. Quick Dialogue & Pronunciation

Here is a source-based everyday conversation using Alei v1.1.0 forms (not independently speaker-validated):

```text
A: Alei! Sai süli le?
   [aˈlei̯ | sai̯ ˈsy.li le]
   "Hello! Are you well?"
   (hello | 2SG good-ADJ Q)

B: Alei! Mei süli. Sai yelen ke miraven mein le?
   [aˈlei̯ | mei̯ ˈsy.li || sai̯ ˈje.len ke miˈra.ven mei̯n le]
   "Hello! I am well. Can you help me?"
   (hello | 1SG good-ADJ || 2SG can-VB COMP help-VB 1SG-ACC Q)

A: Ei, Mei yelen ke miraven sain. Süli vel!
   [ei̯ | mei̯ ˈje.len ke miˈra.ven sai̯n || ˈsy.li vel]
   "Yes, I can help you. Have a good journey!"
   (yes | 1SG can-VB COMP help-VB 2SG-ACC || good-ADJ path)
```

### Pronunciation at a Glance
- **28-letter Latin alphabet** (8 vowels: `a e ı i o ö u ü`; 20 consonants: `b d f g h j k l m n ñ ŋ p r s ş t v y z`).
- `ı` (back unrounded, like Turkish *ı*) and `i` (front unrounded) are strictly distinct.
- `ñ` is palatal nasal [ɲ] (like Spanish *ñ*); `ŋ` is velar nasal [ŋ] (like English *sing*).
- Diphthongs `ai`, `ei`, `ae`, `au` are pronounced as single gliding syllables.
- Regular stress: penultimate syllable (second from end).

---

## 2. What Makes Alei Interesting?

```text
┌────────────────────────────────────────────────────────────────────────┐
│                      Alei Architecture Overview                        │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
    ┌───────────────────────────────┴───────────────────────────────┐
    │                                                               │
    ▼                                                               ▼
┌───────────────────────────────┐       ┌───────────────────────────────┐
│     Human Literary Core       │       │  Transparent Semantics Layer  │
│  - 270 attested roots         │       │  - Analytical descriptions    │
│  - 28-letter Latin alphabet   │       │  - HEAD-ROLE-VALUE structure  │
│  - Penultimate syllable stress│       │  - Ontological type safety    │
│  - Regular -en, -i, -na, -an  │       │  - Rejects unknown guessing   │
└───────────────┬───────────────┘       └───────────────┬───────────────┘
                │                                       │
                └───────────────────┬───────────────────┘
                                    │
                                    ▼
┌───────────────────────────────────────────────────────────────────────┐
│                      Alei Analysis & AST Engine                       │
│  - Typed SentenceAST (IR) with explicit ambiguity classification      │
│  - Machine-readable verbal valency frames and voice checking          │
│  - Deterministic verification suite                                   │
└───────────────────────────────────┬───────────────────────────────────┘
                                    │
                    ┌───────────────┴───────────────┐
                    ▼                               ▼
┌───────────────────────────────────────┐   ┌───────────────────────────┐
│      Human Writing & Agent Skills     │   │   Academic Research Lab   │
│  - 7 procedural skills                │   │  - Alei-Bench (6 tasks)   │
│  - Poetry, dialogue, and prose        │   │  - Blind transmission v2  │
│  - RFC-based owner governance         │   │  - Epistemic calibration  │
└───────────────────────────────────────┘   └───────────────────────────┘
                    │
                    ▼
    [AleiFlow is an isolated experimental programming-language track]
```

1. **Root Economy with Productive Morphology:** A carefully conserved vocabulary of 270 attested roots forms the foundation for regular noun, verb (`-en`), adjective (`-i`), and plural (`-na`) inflections.
2. **Transparent Open Semantics:** Beyond everyday vocabulary, complex or unfamiliar concepts can be composed analytically using hyphenated `HEAD-ROLE-VALUE` expressions. For instance:
   - `meyar` = fruit
   - `meyar-ro-yenar-li-reş-ze-selim-mu-molir` = a fruit originating from a tree (`ro-yenar`), typically red (`li-reş`), sweet (`ze-selim`), and spherical (`mu-molir`).
   *This does not magically claim to define every real-world apple, but it transparently communicates key perceptual properties.*
3. **Epistemic Discipline:** Alei tools explicitly reject arbitrary name deduction. An unknown term like `Jajaya` cannot be inferred without a shared definition.
4. **Governed Human Language Evolution:** Language rules, roots, and official decisions follow a strict, public human-governed RFC process.
5. **Academic Research Foundation:** Explore our [Research Workspace](research/README.md) including the [Literature Survey](research/literature-survey.md), [Alei-Bench Specification](research/benchmark-design.md), and [2026–2027 Publication Roadmap](research/roadmap.md).

---

## 3. Get Started in 60 Seconds

Alei requires **Python 3.11+**. You can clone and inspect the tools in one minute:

```bash
# 1. Clone the repository
git clone https://github.com/egecagintepe/alei-language.git
cd alei-language

# 2. Install the library in editable mode
python -m pip install -e .

# 3. Look up an owner-approved root in v1.1.0 (preferred help root Mirav)
python -m alei_language.cli lookup mirav --version 1.1.0

# 4. Check a legacy alias (Mivav returns with a deprecation warning)
python -m alei_language.cli lookup mivav --version 1.1.0

# 5. Parse a full grammatical sentence into a typed AST with valency checks
python -m alei_language.cli parse-ast "Mei da sileven tüvanan." --version 1.1.0

# 6. Parse an open-semantics hyphenated description
python -m alei_language.cli parse-semantic "meyar-li-reş-ze-selim"

# 7. Run the test suite (58 verified deterministic tests)
python -m unittest discover -s tests
```

---

## 4. Learning Pathways & Documentation

- 📖 **[Start Here Guide](docs/start-here.md):** Step-by-step introduction to grammar, word order, and cases.
- 📐 **[Grammar Reference](docs/grammar.md):** SVO/SOV constituent structure, nominal predicates, questions with `le`, and modal complements with `ke`.
- 🗂️ **[Full Glossary](docs/glossary.md):** Attested v1.0 roots, v1.1.0 additions, and grammatical functions.
- 🎭 **[Experimental Literature](linguistics/corpus/experimental-literature.md):** Original prose scenes, poems, and 12 minimal pairs demonstrating scope, aspect, and valency contrasts.
- 💬 **[Communicative Dialogues](linguistics/corpus/experimental-dialogues.md):** 30 practical conversational turns and 8 multi-turn dialogues with persistent characters.
- 🔬 **[L5 Linguistic Research Report](docs/research/blind-translation-01-five-stanza-audit.md):** Analysis of the first ChatGPT-to-Gemini blind back-translation experiment.

---

## 5. For Developers and Agent Systems

Alei includes seven procedural **Agent Skills** located in `.agents/skills/`:
- `alei-speak`: Conversational generation and dialogue practice.
- `alei-tutor`: Step-by-step human language instruction.
- `alei-translate`: Translation between Alei, Turkish, and English with uncertainty tracking.
- `alei-audit`: Structural validation of syntax and transparent semantics.
- `alei-propose`: Drafting candidate root proposals according to phonotactic rules.
- `alei-research`: Exploring lexical neighborhoods and historical provenance.
- `alei-literary`: Composing original poetry and expressive prose.

> [!IMPORTANT]
> Agent Skills are deterministic procedural guidelines; they do not alter model weights or act autonomously without a runner harness.

---

## 6. How to Contribute

We welcome contributions from linguists, conlangers, writers, educators, and software engineers!

- **Suggest a New Word or Idiom:** Submit an issue using our [Word Proposal Template](.github/ISSUE_TEMPLATE/idiom-proposal.yml). Propose transparent compounds from existing roots first before proposing new roots.
- **Report a Grammar Friction Point:** Open an issue using our [Grammar Gap Report Form](.github/ISSUE_TEMPLATE/grammar-gap.yml).
- **Contribute Creative Writing:** Submit short stories, dialogues, or poems to our experimental corpus.
- **Join the Community:** Participate in [GitHub Discussions](https://github.com/egecagintepe/alei-language/discussions).

*Note: All proposed words and rules remain categorized as `proposal` until explicitly adopted by the repository owner in an official Decision Record.*

---

## 7. Current Project State & Release Roadmap

| Layer | Status | Evidence |
| --- | --- | --- |
| **Alei v1.0** | Pinned and immutable | 270 roots, 101 source examples; archive hash in standard manifest. |
| **v1.1.0-RC** | Owner decisions AD-2026-001/002 | Official name **Alei** and preferred help forms **Mirav/Miraven**; historical aliases preserved. |
| **L5 engineering** | Mainline research infrastructure | Typed AST, valency frames, explicit limits, and experimental literature. |
| **L6 generative grammar** | **Experimental software; grammar unratified** | [PR #10](https://github.com/egecagintepe/alei-language/pull/10), adversarial regression tests, learner draft. |
| **L7 learning / AI research** | Planned, with first read-only tooling | [L7 roadmap](docs/ALEI_LANGUAGE_ENGINEERING_L7.md), source review and dev-only corpus export. |

### Evidence-first language tooling

```bash
# Generate five reproducible exercises, without giving away answers
python -m alei_language.cli practice --count 5 --seed 42
# View the same exercise set with the source glosses visible
python -m alei_language.cli practice --count 5 --seed 42 --reveal

# Inspect pinned sources and assistant-authored review notes for example 19
python -m alei_language.cli audit-examples --number 19

# Conservative grammar interpretation (default: no experimental constructs)
python -m alei_language.cli parse-ast "Mei da miraven sain." --version 1.1.0

# Experimental L6 parser; no proposed grammar is owner-adopted by this command
python -m alei_language.cli parse-ast "Eli peli süli Mei nera." --version 1.1.0 --mode l6

# Deterministic open-development data, NOT an independent blind benchmark
python scripts/export_alei_dataset.py --output /tmp/alei-examples.jsonl
```

**Limits:** The 101 source examples are attested within the historical standard, but the existing assistant-authored annotations are not independent human validation. The deterministic recognizer is deliberately incomplete. Experimental L6 proposals (`vo`, `-il-`, `sam`, `şe-el`, novel relative-clause rules) remain noncanonical until the owner records a decision.

---

## 8. License & Citation

- **Software & Skills:** Licensed under [Apache-2.0](LICENSE).
- **Linguistic Data, Standards & Documentation:** Licensed under [CC BY 4.0](LICENSE-DOCS).

If citing Alei in linguistic research or conlang corpora:
```bibtex
@misc{alei2026,
  author = {Tepe, Ege Çağın and Alei Contributors},
  title = {Alei: An Open Human-First Constructed Language with Transparent Semantics},
  year = {2026},
  publisher = {GitHub},
  howpublished = {\url{https://github.com/egecagintepe/alei-language}}
}
```
