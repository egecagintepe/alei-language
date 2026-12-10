# Alei — Dual-audience language research charter

**Status:** research and engineering charter, not a language-standard amendment.
**Date:** 2026-12-10

## Research question

Can AI, guided by predefined criteria and human oversight, design and iteratively improve a language from scratch that is accessible to humans and useful for precise communication between independent AI agents and machines?

The inspiration is the economy of a code such as Morse: a small, regular inventory can support many messages. Morse is an encoding system rather than a natural language; Alei must additionally express meanings, context, ambiguity, emotions, and everyday and literary discourse.

The project does not assume that one globally optimal language exists. Human naturalness, semantic precision, brevity, robust decoding, vocabulary size, and expressive coverage may conflict. Investigate these trade-offs empirically rather than optimizing one undocumented composite score.

## Design constraints and measurements

| Criterion | Observable measure | Evidence required |
| --- | --- | --- |
| Human learnability | Recall and comprehension after fixed study time, delayed retention, errors | Consenting human study, not AI self-assessment |
| Human expression | Native-language reviewers' adequacy, naturalness, and ambiguity ratings across everyday and literary tasks | Independent review with reference context |
| Compositional economy | Number of independent roots, productive rules, and exception classes for a fixed concept set | Versioned lexicon and explicit rule inventory |
| Meaning preservation | Independently annotated required propositions preserved across encoding and decoding | Blinded human/model evaluation and adjudication |
| Machine interpretability | Parse coverage, role/scope accuracy, and unsupported/ambiguous rejection on held-out cases | Gold structure independent of the parser |
| Communication cost | Unicode code points, UTF-8 bytes, whitespace-separated units; optionally tokenizer-specific tokens and elapsed time | Fixed, meaning-matched messages and documented tokenizer/hardware |
| Robustness | Meaning retention under controlled spelling/noise and context loss | Paired clean/corrupted test items; no silent correction |
| Uncertainty | Correct abstention, false precision, calibration | Explicit underspecified and negative cases |

Report metrics separately and compare trade-offs. Any aggregate weighting and success threshold must be specified before evaluation and justified for the intended human/agent scenario. No claim of optimality may be based on test counts, compression alone, or success on examples used to design the system.

## Experimental architecture

1. **Human expression layer:** the existing human-first Alei standard, with ordinary conversation and writing.
2. **Machine interpretation layer:** versioned lexical and morphological analysis, typed predicates and arguments, explicit unresolved readings. Alei's transparent semantic expressions are a structured part of this research; an implementation's AST is not itself a new spoken language.
3. **Shared evidence layer:** provenance for every rule, source example and proposed extension; preserve the distinction between normative and experimental expressions.
4. **Evaluation layer:** compare the same communicative intentions across human and agent conditions, independent of the generation agent. Compare Turkish or English ordinary text and an explicit structured representation when appropriate; compare cost only after meaning adequacy is established.

A machine-oriented serialization may retain richer explicit information than conversational text, but conversion must not silently add missing referents, scope, certainty or roles. AleiFlow remains a separate programming-language experiment.

## AI-led development procedure

The project assistant leads linguistic investigation, proposal generation, source comparison, implementation, and testing. The owner need not already speak Alei or personally conduct every dialogue. The owner supplies the design direction and records decisions that change the official standard. Independent human trials remain a separate later research task.

For each development iteration:

1. Select actual communication tasks and identify what the current language cannot express reliably.
2. Check the official lexicon and rules before inventing a root or construction.
3. Prefer a transparent, natural composition when it preserves the intended meaning; compare it with a short new root when frequency, learnability or ambiguity warrants one.
4. Produce multiple candidates with provenance, minimal pairs, anticipated trade-offs, and explicit failure cases.
5. Implement candidate mechanisms in an isolated experimental path. Test both human-readable examples and machine decoding.
6. Obtain explicit owner decisions for standard changes, record compatibility impact, and release software separately.
7. Evaluate on fresh independent data. Iterate based on observed failures, not agent confidence.

## Initial reproducible descriptive baseline

The 101 pinned v1.0 source sentences and their Turkish glosses form an **open development corpus**. They have already been seen by the project; they are not blind evaluation items. The surface-cost report in this change measures only their recorded text sizes. It is not a semantic equivalence, fluency, tokenizer efficiency or compression benchmark.

The existing Alei-Bench specification remains useful for experimental designs, but empirical model and human results must be collected separately. Use current model versions when experiments actually run and record exact checkpoints, prompts, split provenance and conditions. See [benchmark-design.md](benchmark-design.md) and the [L7 engineering roadmap](../docs/ALEI_LANGUAGE_ENGINEERING_L7.md).

## Immediate research priorities

- Reconcile existing lexical proposals with canonical inventory; avoid duplicate roots and mistaken example glosses.
- Review the 18 grammar-gap records against the pinned standard, separating genuine expressive gaps from implemented or already-documented mechanisms.
- Build independently reviewed everyday and agent-message scenarios and enrich the lexicon from observed needs.
- Establish a minimal comparable development baseline before training a specialized language model.

No official vocabulary, stress rule or grammar construction is adopted by this charter.
