# L9 — Expressive expansion research packet

2026-12-10 · **Experimental**; no change to the ratified language. This packet builds on the immutable v1.0 standard, owner-adopted v1.1.0 overlay, and L8 gap reconciliation. All new examples are open development material authored by the project AI, not independent gold translations.

## 1. Design rule

Reuse the official 270 roots first. Introduce a new root only for a distinct need; keep semantic contrasts, selected derivations, and evidence explicit. A short form does not automatically identify a real object or carry the precision of a complete machine message.

The [candidate registry](../lexicon/l9-candidates.jsonl) proposes fourteen roots across nature, daily life, emotion, time, logic and agent communication. The candidate audit checks registered spellings, selected derivatives, orthography and near neighbors. It does not certify meaning, pronunciation, naturalness or all productive derivations.

| Root | Proposed meaning | Contrast |
|---|---|---|
| Şevan | astronomical star | Nüra (moon/celestial body), Sümei (sun) |
| Ardım | digital file | Arim (data), Tüsim (record/log) |
| Deyruk | error | Lümal (error correction) |
| İşar | identifier | Sima (name), Vülem (code) |
| Tavrek | execution event | Lerim (role/task), Jav (production) |
| Neyrek | doubt | Jeval (curiosity) |
| Veyrim | probability | Yel (ability/possibility) |
| Zeyvar | certainty | Sevim (evidence) |
| Şayram | earliness relative to a time | Deira (morning) |
| Eşram | wish concerning unrealized past | Nael (desire), Feyal (hope) |
| Şeylum | acoustic silence | Norel (inner peace), older Şul proposal |
| Peyram | crossing a boundary | Avel (going) |
| Tavrim | deadline | Oren (time) |
| Zeyrak | failure | Vimel (success), Deyruk (error) |

These are **not adopted Alei words**. In particular, Deyruk competes with older Yan; Şeylum competes with older Şul. Both old alternatives remain in historical research; neither pair should be adopted as accidental synonyms.

## 2. Bounded working human–agent profile

`alei-l9-dev-1` recognizes and emits eight explicitly scoped constructions. The same Alei text can be interpreted as a typed message. It is not a second language or an execution protocol.

| Construction | Candidate example | Intended reading | Mechanism |
|---|---|---|---|
| Perception | Mei liren şevanan. | Yıldızı görüyorum. | Proposed root; existing marked object |
| State | Lüra da fali. | Kapı açıktı. | Existing tensed zero-copula + proposed state quality |
| Past wish | Mei eşramen ke Sai da pürelen peli şayrami. | Keşke daha erken gelseydin. | New narrowly defined wish predicate and comparison |
| Execution bound | Ne tavreken leriman peli ena! | Görevi bir defadan fazla çalıştırma. | Experimental post-object numeric comparison, scopes over execution count |
| Missing file | Ardım ne da yenililen. Deyruk ri işar pora zui pora. | Dosya bulunamadı; hata kodu 404. | L6-style proposed passive, specific identifier phrase |
| Probability | Veyrim zui pada davi lume. | Olasılık 0,25. | Proposed context-dependent probability phrase |
| Outcome | Mei da zeyraken. | Başarısız oldum. | Candidate derived predicate |
| Acoustic state | Lem şeylumi. | Ev sessiz. | Candidate quality predicate |

The profile intentionally interprets only these patterns and specified substitutions; it does not make unrestricted assertions about other sentences. The negative examples in the tests must be rejected. The original parser and canonical lookup are unchanged.

### Semantics to review before adoption

- **Fali/Dumi**: Fal and Dum are opening/closing *actions*. The proposed qualities denote the resulting state, not an ongoing event. Compare independent lexical statives and a generic resultant-quality rule; latter risks overgeneralizing `-i` to arbitrary action roots.
- **Eşramen**: in this profile only, the embedded past event is desired but was not realized in the relevant earlier form; it need not imply that the arrival never happened. This is a lexical approach versus adding a general irrealis particle. The comparison reference time remains unresolved.
- **Execution bound**: compare an explicit quantity operator with reusing `peli`. The prototype chooses the latter in one fixed imperative frame; it does not infer a count window or authorize execution.
- **Yenililen**: the experimental patient-promoting `-il-` form is derived from Yenilen (find). The profile admits only this exact negative past template. No generalized passive rule is adopted; agent identity and file identity remain unresolved.
- **Identifier phrase**: after the fixed `Deyruk ri işar` frame, individual digit words are a character sequence, not a positional number. Thus `zui zui pora zui pora` = the identifier "00404", distinct from quantity 404. No external error namespace (e.g. HTTP) is inferred.
- **Probability**: exact decimal values from 0 through 1; the proposition/event whose probability is asserted must be supplied by context. This is not a confidence calibration result.
- **Human brevity vs machine precision**: short forms retain unresolved context instead of silently adding referents. The JSON report contains only explicit decoded fields plus named unknowns; additional identity, time or authorization must come from an external trusted context. No autonomous action is authorized.

## 3. Remaining design queue

This packet directly addresses state/event, missing-file passive, past wish, numeric upper bound and lexical gaps in the L8 scenario corpus, but only as prototypes. It does not resolve the remaining full-grammar questions.

| Gap | Next discriminating experiment |
|---|---|
| Voice/middle | Compare explicit active subject, agentless passive and spontaneous change; do not use instrumental se as middle. |
| Reference/ellipsis | Compare repeated noun, pronoun and omission; preserve unknown antecedents. |
| Causatives | Compare lexical cause construction with explicit linked clauses; do not repurpose causal sira without evidence. |
| Lifetime negation | Distinguish never, not yet, and did not; use independently specified time domains. |
| Counterfactual | Extend beyond the narrow Eşramen template; compare factive, hypothetical, wish and conditional minimal pairs. |
| Concession | Evaluate proposed şe-el against alternative multi-clause expressions. |
| Exclusive focus | Separate only, at most, exactly and not all; never reuse teli (three). |
| Ordinals | Compare dedicated ordinal marker and compositional rank construction. |
| Participles/relatives | Test object/subject gaps separately from existing ke complements. |
| Spatial precision | Contrast inside/on/near, origin/opposite direction and crossing; do not infer topology from lo. |
| Quotation | Compare explicit quotation framing vs indirect report; preserve speaker and scope. |
| Hortative | Distinguish inclusive let's from second-person commands, already permitted in the standard. |

## 4. Reproduction

```bash
python -m alei_language.cli l9-lexicon
python -m alei_language.cli l9-lexicon Şevanan
python -m alei_language.cli l9-message "Ne tavreken leriman peli ena!"
python -m alei_language.cli l9-message '{"kind":"file_not_found","error_id":"00404"}' --direction encode
python -m unittest discover -s tests -v
```

The numbers, templates and test results measure software consistency only. Naturalness, independent meaning preservation, human learnability and comparison against ordinary languages require separate experiments.
