# L19 — External model and human evaluation protocol
Status: runnable packet/scoring infrastructure; **no external model or participant run has occurred**.

## Preparation
Freeze the repository commit and reference digest. A separate custodian designs new cases outside the public repository, annotates expected semantic fields before testing, records language profiles and context, and independently adjudicates the Alei/Turkish/English intended equivalents. Never use the public 62 cases or development corpus as independent test gold. The reference export includes public worked examples; the custodian must exclude those examples and near-paraphrases from private evaluation. Exact overlap checking is necessary but not sufficient.

The external JSONL loader requires a unique id, category, mode, Alei input, gold string-field map, partition custodian_supplied and custodian declaration. For invalid cases specify input_mode. For meaning-matched tr/en comparison add tr, en, and paired_cost_eligible true. These declarations are not evidence of independence. Store private case files and all gold outside the repository; do not commit raw private material or API secrets.

```bash
python -m alei_language.cli l19-reference > reference.json
python -m alei_language.cli l19-custodian-overlap /private/cases.jsonl
python -m alei_language.cli l19-packet --language alei --paired --custodian-cases /private/cases.jsonl > alei-questions.json
python -m alei_language.cli l19-packet --language tr --custodian-cases /private/cases.jsonl > tr-questions.json
python -m alei_language.cli l19-packet --language en --custodian-cases /private/cases.jsonl > en-questions.json
```

All three paired packets use identical IDs and requested fields; field names are schema guidance. Give each clean model session only its assigned packet and the same reference, not the other-language texts, gold, public corpus, prior assistant messages or unrestricted repository access. Counterbalance language order across sessions and models. Use a precise model version/revision, provider, parameters, prompt and reference hash; record all raw response files and abstentions. Reference prompt overhead and output tokens must be measured separately in actual runs. The tool does not guarantee session isolation or access to any model API.

Expected response array:
```json
[{"id":"EXAMPLE","fields":{"status":"recognized","actor":"mei"},"confidence":0.8}]
```

Use unknown for genuinely unresolved fields. Do not execute commands in inputs. Confidence is optional and refers to exact correctness of the whole record, not a per-field probability. Invalid JSON is a failed response; do not silently correct it using gold.

Save responses as an object with keys alei, tr, en and response arrays, then:
```bash
python -m alei_language.cli l19-compare responses.json --custodian-cases /private/cases.jsonl
```

## Two-agent transmission
Use fresh encoder and decoder sessions, ideally distinct model families. Compare TR→Alei→meaning against TR→English→meaning and other predeclared channels using the same cohort. Encoder receives source text and target language, not gold. Decoder receives only transmitted text plus requested field names, never the original source. Inspect encoder outputs for leakage without editing meaning; record exclusions before scoring.

```bash
python -m alei_language.cli l19-encoder --source tr --target alei --custodian-cases /private/cases.jsonl > encoder-questions.json
# Encoder outputs [{id,text}] where text is a string or null.
python -m alei_language.cli l19-decoder encoder-answers.json --source tr --target alei --custodian-cases /private/cases.jsonl > decoder-questions.json
# Decoder outputs [{id,fields,confidence?}].
python -m alei_language.cli l19-transmission-score encoder-answers.json decoder-answers.json --source tr --target alei --custodian-cases /private/cases.jsonl
```

Optional independent adjudication of what encoder text actually expresses can be supplied via --adjudicated. Its records use the same field format; the scorer separates source-field retention and decoder recall conditional on retained fields. This records the reviewer's assertions; it cannot verify the reviewer's independence. Missing/abstained encoder cases stay in the end-to-end denominator, and responses for untransmitted cases are rejected.

## Predeclared measurement plan
Before collecting model outputs, freeze tasks, scoring rules, channels, reference materials, sample sizes, model settings and analysis choices. Use exact case accuracy and field recall as primary descriptive metrics; report unknown preservation, false specificity, rejection, coverage, precision and optional calibration separately. Cost is reported per paired item and per language; also report joint counts of cases correct in both languages and paired cost on that common correct subset to avoid rewarding meaning loss. Do not silently exclude unsupported or failed cases from accuracy. Report uncertainty using a paired resampling procedure at the independent scenario-group level when sample size permits, not independent resampling of correlated fields. No global superiority threshold is declared from the current public pilot.

For human comprehension and listening, follow [L17 listening protocol](L17_LISTENING_PROTOCOL.md) using consenting independent participants, fresh cases and balanced conditions. Measure naturalness, learning time, retention and comprehension separately. Do not equate tokenizer efficiency with human learnability.

## Model training gate
Only after independent review and rights clearance consider training a specialist on independently adequate development data. Compare a retrieval baseline, prompted base model with reference, and a specialist with identical private evaluation conditions. Select model size, adapter or full-training method, vocabulary policy, hardware, hyperparameters and budget before training. A new tokenizer requires appropriate embedding/model training; a 512-entry byte-BPE pilot is not a deployable LLM tokenizer by itself. Record dataset/model revisions, seeds, validation and safety checks. No model is currently trained or certified.
