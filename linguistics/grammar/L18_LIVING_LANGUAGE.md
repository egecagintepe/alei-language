# Operation Living Language — L18

2026-12-10 · Experimental language development, not canonical release.

## Vocabulary and grammar

120 everyday candidate roots cover 15 domains (eight each). The working standard keeps 270 roots; the previously proposed 122 plus these 120 yield 242 experimental roots, 512 roots across the combined inventory. This is not a 512-root official language. All new proposals have distinct intended concepts, a Turkish definition, English gloss label, contrast references, licensed derivatives and origin metadata. Initial fallback strings were revised for aesthetic variety: 51 initial authored forms, 38 authored alternatives, 31 screened melodic alternatives. Written spelling, selected morphological forms and ordered pairs of canonical roots are collision-screened. Neither these checks nor aesthetic choices replace independent semantic and listening tests.

The L18 grammar adds 120 nominal heads and eight action frames (purchase, sale, cooking, washing, forgetting, deliberate listening, returning an item, borrowing) via a task-local lexical context. It does not alter the default L16/L17 inventories or official lookup. Earlier grammar profiles and source decisions are preserved. New root uses and action frames are proposals, not universal semantic valency.

## Corpus and literary work

| Material | Count | Provenance |
| --- | ---: | --- |
| Previous combined development records | 413 | Original provenance retained |
| New lexical contexts | 120 | Project AI-authored intention pairs |
| Everyday dialogues | 100 | Ten scripted ten-turn conversations |
| Story | 30 | One connected narrative |
| Poem | 12 | One short lyrical composition |
| Scientific essay | 12 | One short technical prose text |
| Controlled contrast exercises | 360 | Three mechanical variants per lexical context |
| Combined development export | 1047 | Public development only |

The 274 newly authored records and 360 generated practice variants have distinct provenance. All new rows include Turkish and English intended meanings; neither constitutes independent translation verification. A structural round trip checks normalized AST stability, target lexical use and exercise tense/negation/question features. It does not certify literary naturalness, semantic equivalence, context or external truth. Duplicate surfaces are reported. The export is not a held-out benchmark or training-certified corpus.

Files: [lexical contexts](../corpus/l18-lexical-contexts.jsonl), [living texts](../corpus/l18-living-texts.jsonl), [candidate registry](../lexicon/l18-candidates.jsonl).

## Dictionary and Academy

The dictionary exposes 884 rows (registered roots, derived and compound lexemes, functions, compatibility entries and candidate roots/licensed verb and quality entries). Rows are not all unique canonical words. English labels on source records are the inherited semantic anchors, not full translations. Proposal derivative labels point to the root gloss, not independently conjugated translations. Search accepts Alei, Turkish, English and official-only filtering; accent folding is search-only and does not change lexical identity.

The four-stage curriculum contains 8 source-backed lessons, 15 domain lessons, 10 dialogue lessons and 3 extended-reading lessons. Experimental lessons support four Turkish/English/Alei translation directions, answer hiding, seeded quizzes and exact-reference feedback. Foundation lessons retain source Turkish only. The offline site contains an embedded data snapshot; a build/check script verifies it against the live Python dictionary and Academy. Browser interaction/visual testing and external deployment are not part of this delivery.

See [student guide](../../docs/learners/L18_LIVING_LANGUAGE_GUIDE.md), [offline reader](../../docs/site/living.html), [listening protocol](../../research/L17_LISTENING_PROTOCOL.md).

## Reproduction

```bash
python -m alei_language.cli l18-lexicon
python -m alei_language.cli l18-message 'Mei da liren mei ri mayenan.'
python -m alei_language.cli l18-dictionary mother --language en
python -m alei_language.cli l18-pronunciation Mayena
python -m alei_language.cli l18-corpus
python -m alei_language.cli l18-dataset
python -m alei_language.cli l18-academy
python -m alei_language.cli l18-lesson text-story --reveal
python scripts/build_living_site.py --check
python -m unittest discover -s tests -v
```

## Remaining gates

Independent semantic adjudication, actual human learner/listening trials, real cross-model transmissions, robust baselines and training data quality checks remain pending. Current v1.1.0 is unchanged; 120 new roots are added to the review queue, not adopted. The earlier v1.2 draft remains a proposal. Next consolidated operation is Intelligence: external evaluation protocol and actual execution where model/participant access is available, with training only if evidence and data quality justify it.
