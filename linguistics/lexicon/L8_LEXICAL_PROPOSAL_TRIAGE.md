# L8 lexical proposal triage — first pass

Date: 2026-12-10. Review type: AI-assisted source comparison, not independent linguistic review or owner adoption.

## Evidence

Compared all ten records in [proposed-lexemes.jsonl](../lexicon/proposed-lexemes.jsonl) with the v1.1.0 root and lexeme registries, canonical function registry and compatibility records. The candidate spellings do not exactly match registered forms in those sources. That does **not** make their meanings novel or their example sentences valid. Source IDs below are from the actual versioned registries, not the source IDs claimed by the older proposal notes.

| Candidate | Intended meaning | Preliminary disposition and evidence |
| --- | --- | --- |
| Pol | opposite | Retain for further investigation; the example uses unregistered `ra` and must be rebuilt using the attested ablative `fi` (functions:1078). Do not infer its syntax from the existing gloss. |
| Gor | direction | Defer as a likely semantic duplicate: `Vel` already means direction/path (roots:444). An independent vector sense would require a defined contrast. Example misuses `sileven` (read, lexemes:793) as show. |
| Bav | dawn | Investigate distinction from `Deira` (morning, roots:482), `Dei` (day, roots:454) and `Mora` (night, roots:455). Example/rationale misuse `nasel` (forest, roots:548) and `nivar` (learning, roots:721). |
| Tem | instant | Investigate a bounded instant vs `Oren` (time, roots:453). `orai` is the interrogative when (functions:1095), not a duration root; example misuses `mora` (night) as one; `ena` is one (functions:1100). |
| Şul | silence | Investigate acoustic silence vs `Norel` (inner peace, roots:435). Do not conflate absence of sound with emotional tranquility. Existing example misglosses `nasel` and `nivar`. |
| Kan | song | Defer as a likely duplicate: `Seral` already means song (roots:717). Existing example's `ena` is one, not person; `Pira` means child (roots:473), not small. |
| Yan | error | Investigate a distinct error concept; compare `Lümal` (error correction, roots:667) without treating an action as its object. |
| Morv | knot | Investigate literal knot and metaphorical bond separately; `sileven` means read, not make; `javen` is make/produce (lexemes:769). No replacement example is certified here. |
| Dal | branch | Defer as a likely duplicate: `Hinar` already means branch (roots:542). |
| Nur | glow | Investigate a meaningful distinction from `Pemar` (brightness, roots:589). The proposal misglosses `Dei` (day) as star and `liren` (see) as passive. |

These are proposed dispositions, not edits to the proposal records or deletions from history. Three likely duplicate concepts are prioritized for reuse; seven other candidates need semantic work. All ten source candidates remain unadopted.

## First explicit new lexical need: star

The concept-priority inventory flags star as an unresolved gap. `Nüra` is attested as moon/celestial body (roots:497), and `Dei` is day; neither should be silently redefined as a stellar object.

Proposed semantic target: **star** (astronomical object), with an explicit distinction from moon, star-shaped symbol, celebrity and figurative use. The initial root is intended to encode the astronomical meaning; later senses must be separately defined.

The following spelling alternatives were mechanically screened against the current v1.1.0 root/lexeme/function/compatibility spellings by ordinary code-point Levenshtein distance. All have minimum distance 2 in that comparison, no exact match, and use only the current alphabet with no three adjacent vowels or consonants. This is not a phonetic or semantic validation, and it does not check every possible productive derivative.

| Proposed form | Approximate segmentation (not certified IPA) | Design consideration |
| --- | --- | --- |
| Şevan | şe-van | Short, two syllables; compare Jeval, Felan and Reval in listening tests. |
| Şayel | şa-yel | Two syllables; compare Sael, Añel and Şel; assess confusion with familiar roots. |
| Şevor | şe-vor | Two syllables; compare Sevar, Tevar and Mevar. |

Recommended for further investigation: **Şevan**. This is an AI-generated candidate, **not a new Alei word**. Test pronunciation and near-neighbor confusion, productive derivatives, and literal vs figurative contexts. Compare candidate root use against an explicit celestial-body description and consider frequency, ease of recall, semantic clarity and compactness before owner ratification.

## Next grammar review priorities

1. The historical `GAP-QNT-02` proposes `teli` as only/just, but canonical `Teli` is three (functions:1102).
2. `GAP-CND-02` proposes `ve` as a coordinator although `ve` is comitative (functions:1079) and `ya` is additive and (functions:1082).
3. `GAP-VAL-01` includes middle `se` although `se` is instrumental (functions:1080).
4. `GAP-PRG-02` gives `aremen` as return and `vürelen` as cross, but the respective attested meanings are think and fear (lexemes:757 and lexemes:787); return is `nelaren` (lexemes:812). The pinned v1.0 §4.1 already licenses pronoun omission in clear imperatives. Separate an actual grammatical deficit from erroneous examples.

These findings call for revision of the research material, not retroactive changes to the language. The historical gap register remains preserved until its individual proposals have been reviewed.
