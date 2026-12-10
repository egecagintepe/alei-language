# Phonology

The source §2 defines 28 letters, eight vowels, four diphthongs and normally penultimate stress. `ñ` is /ɲ/, `ŋ` /ŋ/; `ı` and `i` differ. Three adjacent vowels or consonants are disallowed in proposed forms. The validator reports mechanical problems, not pronunciation quality.

See [the source](../standard/README.md) and [audit](audits/bootstrap-audit.md).

## Read-only word-level pronunciation aid

The CLI now exposes a **bounded orthographic** analysis:

```bash
python -m alei_language.cli phonology Saelen --version 1.0
python -m alei_language.cli phonology Alei --version 1.1.0
```

The report returns vowel nuclei, permitted diphthongs, normalized spelling, source-lexicon status, and the general penultimate-stress *prediction*. It does **not** reconstruct exact syllable boundaries around consonant clusters, generate full IPA, model prosody, provide audio, or certify speaker naturalness.

### Important open discrepancy: greeting stress

- The pinned standard §2.2 counts `ei` as a single diphthong and predicts penultimate stress for multi-nucleus ordinary words.
- `Alei` contains `a + ei` nuclei. The generic algorithm predicts stress index `0` (first nucleus).
- The current README explicitly transcribes the greeting as `[aˈlei̯]`, stressing the **second** nucleus.
- [Issue #11](https://github.com/egecagintepe/alei-language/issues/11) requests an **owner decision**: regular stress, a narrowly defined greeting exception, or another attested interpretation.

Neither software nor documentation silently declares an exception. The immutable standard and existing README transcription are preserved pending a dated owner ruling.
