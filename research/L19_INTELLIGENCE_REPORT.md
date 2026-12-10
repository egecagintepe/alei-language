# Operation Intelligence — L19
Date: 2026-12-10. **Measured open-development research, not independent language evaluation or a canonical release.**

## Research question and experiment boundaries
Alei is intended for both humans and precise machine communication. The [dual-audience charter](DUAL_AUDIENCE_RESEARCH_CHARTER.md) requires separate measures of meaning preservation, robustness, cost and learnability. L19 establishes reproducible measurements, rather than assuming the language is more efficient than Turkish or English.

The [62 public cases](bench/l19-open-cases.jsonl) were manually authored by project AI, with explicit field values not generated from parser output. They are not independently adjudicated and many use previously developed public constructions. Categories: everyday (10), agent (10), scope (18), transparent semantics (6), exact numbers/identifiers (8), rejection (10). Interpretation is schema-guided: requested field names are visible. Missing responses stay in the denominator, unexpected fields are penalized, explicitly unknown values are scored separately, and optional confidence is scored by Brier/ECE only on submitted confidences.

## Actual measured evidence

[Machine-readable result](results/l19-measured-development.json) was captured from [GitHub Actions measurement run 48571225776](https://github.com/egecagintepe/alei-language/actions/runs/48571225776) at commit 1699e9213293e9bd89d3279e403ce9b19c19ef12. It is not a simulated model response. The measurement job installs the pinned tiktoken 0.9.0 package and runs the deterministic script. It makes **zero external LLM calls**, uses **zero human participants**, and does not train a neural language model.

| Deterministic measure | Result |
| --- | ---: |
| Exact typed cases | 62/62 |
| Correct requested fields | 386/386 |
| Explicit unknown preservation | 15/15 |
| False specificity | 0 |
| Invalid inputs rejected | 10/10 |
| Whitespace perturbation preserves projected fields | 37/37 |
| Alei-aware uppercase preserves projected fields | 37/37 |
| Missing sentence ending rejected | 37/37 |
| Appended unknown token rejected | 37/37 |

Recognition means recognition by the bounded L18 research profile, not correctness of all possible Alei grammar. Field labels and gold are project-authored. The robustness experiment checks projected fields, not full meaning under arbitrary noise.

### Paired descriptive cost (42 cases)

A subset has AI-authored Alei, Turkish and English intended equivalents. Eight numeric payloads, two less directly matched scope cases and all invalid inputs are excluded from this cost cohort. The references are not independent semantic equivalents; contextual notes and different phrasing can affect size. Results sum each message separately, without prompt or reference overhead.

| Measure | Alei | Turkish | English |
| --- | ---: | ---: | ---: |
| Unicode code points | 1304 | 1144 | 1293 |
| UTF-8 bytes | 1355 | 1284 | 1301 |
| Whitespace units | 254 | 158 | 253 |
| cl100k_base tokens | 578 | 515 | 313 |
| o200k_base tokens | 484 | 404 | 309 |

Alei is **not** cheaper under these existing tokenizers on this cohort. With o200k_base, Alei uses 19.8% more tokens than Turkish and 56.6% more than English. The typed JSON reference is reported separately, but it contains selected benchmark fields rather than a fully equivalent message, so it is not a fair semantic compression baseline. Token count is encoding-specific, not model understanding, elapsed time or cost in currency. Named encodings are not asserted to represent all current models.

Tokenizer reference: [OpenAI tiktoken](https://github.com/openai/tiktoken).

### Tokenizer adaptation pilot

The same 193 aligned training and 47 group-disjoint public validation records per language are used. Each language-specific byte-BPE tokenizer starts with 256 byte tokens and is trained to at most 512 entries by deterministic adjacent-pair merges, ties broken lexicographically. Merges never cross record boundaries. A fourth shared tokenizer receives all three languages (three times as many strings) with the same total budget. Exact byte roundtrip is tested.

| 47 validation records | Alei | Turkish | English |
| --- | ---: | ---: | ---: |
| cl100k_base | 428 | 404 | 255 |
| o200k_base | 394 | 335 | 255 |
| Separate 512-entry BPE | 271 | 385 | 373 |
| Shared 512-entry BPE | 332 | 431 | 452 |

The separate Alei tokenizer reduces tokens from 394 to 271 (31.2%) compared with o200k_base on this pilot subset. Alei also has the lowest total among the equal-budget separate tokenizers in this tiny experiment. This is evidence of tokenizer adaptation, not proof of a generally superior language: the corpus is small and public, AI-authored, non-representative, and not independently meaning-validated. A custom tokenizer would also require a compatible model's embedding/training adaptation; an existing model cannot simply consume these token IDs.

### Scope notation cost
16 parsed messages have both bracket notation and audible-marker text with the identical full AST after reparse. Written notation: 617 bytes, 256 cl100k_base tokens, 220 o200k_base tokens. Audible-marker text: 721 bytes, 323 cl100k_base tokens, 235 o200k_base tokens. Written scope is cheaper here; retain readable speech forms and prefer bracket notation for written precision where suitable. This is not measured speech duration and does not adopt or remove language particles.

## Data preparation and translation helpers
The 1,047-record public development export is grouped by exact normalized Alei/Turkish/English surface, explicit lexical-template ancestry and known connected L18 texts/L11 dialogues. 433 components result. Benchmark-overlap components are quarantined before deterministic train/validation assignment; historical source rows and controlled templates outside quarantine remain separate.

| Development bucket | Count |
| --- | ---: |
| Development train | 426 |
| Development validation | 97 |
| Benchmark overlap quarantine | 77 |
| Controlled practice only | 348 |
| Historical review required | 99 |
| Total | 1047 |

This is an exact-surface/known-provenance screen, not semantic deduplication or a guarantee of independence. The group-disjoint exact reference retrieval baseline abstains on 97/97 validation cases, as expected for unseen exact surfaces. This is intentionally not a neural translator.

The retrieval helper returns a unique recorded translation only on exact NFC text match, exposes source IDs, and abstains on unsupported or conflicting alternatives. The semantic constructor converts an explicit normalized subject/predicate/object/tense/aspect/negation/order/speech-act contract into a bounded Alei clause and verifies an exact structural round trip. Neither performs unrestricted free-text translation, infers unexpressed referents, verifies truth or authorizes action.

Training gate remains NO-GO until independent semantic quality review, rights review, a genuinely private evaluation set and a chosen training protocol. No specialized neural model has been trained.

## Reproduce

```bash
python -m pip install -e .
python scripts/run_l19_experiments.py --output /tmp/l19-measured.json
# Optional real tokenizer experiment (downloads package and encoder data):
python -m pip install tiktoken==0.9.0
python scripts/run_l19_experiments.py --tokenizers --output /tmp/l19-measured.json
python -m alei_language.cli l19-baseline
python -m alei_language.cli l19-cost
python -m alei_language.cli l19-scope-cost
python -m alei_language.cli l19-data
python -m alei_language.cli l19-retrieve 'Annemi gördüm.'
python -m unittest discover -s tests -v
```

The independent experiment procedure is in [L19_EXTERNAL_PROTOCOL.md](L19_EXTERNAL_PROTOCOL.md). No canonical language changes occurred. Current working language v1.1.0; v1.2 remains a draft. Human trials, actual external cross-model results and model training remain open.
