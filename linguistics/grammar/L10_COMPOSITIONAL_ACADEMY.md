# L10 — Compositional language laboratory and Alei Academy

2026-12-10. Research software only. All L9 candidates remain experimental, and no normative rule is adopted by this packet.

## Why this step matters

L9 recognized eight fixed message families. L10 adds independent grammatical slots, so the same machinery can handle different actors, actions, explicit objects, time, aspect, negation, and focus. Existing v1.0 §§4.2–4.3 supply the ordering conventions; §§4.6 and 4.9 supply polar questions, conditions, and link words.

The experimental `alei-l10-dev-1` profile uses six pronouns, sixteen selected predicates, eighteen object stems, two marked tenses plus unmarked, three marked aspects plus unmarked, affirmative/negative polarity, and SVO/SOV (or SV in its bounded intransitive frames). Its role inventory is deliberately narrow. An explicit object is required in the selected transitive frames; this is a profile restriction, not a universal Alei rule. It does not recognize arbitrary embeddings, imperatives, quantification, location complements or relative clauses. It does not infer the actual present from unmarked tense.

## Scope minimal pairs

| Text | Intended distinction |
|---|---|
| Mei da fa sileven tüvanan. | I finished reading the book. |
| Mei tüvanan da fa sileven. | The same core event, object-focused ordering. |
| Mei ne da fa sileven tüvanan. | Negated completed reading, not necessarily no reading at all. |
| Sai da fa sileven tüvanan le? | A question about completed reading, not an instruction. |
| Şe Sai ne va yenilen ardıman, Mei va miraven sain. | If you will not find the file, I will help you. The negation is in the antecedent only. |
| Mei da sileven miselan lia Sai ne da yelaren miselan. | I read the message, but you did not write the message. Repeated noun does not establish identity. |

The examples are project-AI compositions, not independently checked translations. In particular, `Ardım` (digital file), `Tavrek` (execution), `Şevan` (star), `Deyruk` (error) and `Zeyrak` (failure) are still candidate roots, with selected derivatives admitted only in experimental modes.

A report lists explicit clause roles separately, and does not assert the truth of the sentence or establish real-world identity. A caller may supply external opaque labels for existing role slots (e.g. task-0042 for clause.Patient); labels are not authenticated by the parser and cannot grant permissions.

## Short dialogue — open development composition

The following is a scripted human/agent practice dialogue, not a participant study:

| Speaker | Alei | Intended Turkish |
|---|---|---|
| A | Alei! | Merhaba! |
| B | Alei! | Merhaba! |
| A | Sai da fa sileven miselan le? | Mesajı okumayı bitirdin mi? |
| B | Mei da fa sileven miselan. | Mesajı okumayı bitirdim. |
| A | Sai va yelaren miselan le? | Mesajı yazacak mısın? |
| B | Mei va yelaren miselan. | Mesajı yazacağım. |
| A | Şe Sai ne va yenilen ardıman, Mei va miraven sain. | Dosyayı bulamayacaksan sana yardım edeceğim. |
| B | Mei va hüvaren ardıman. | Dosyayı arayacağım. (Outside L10 profile; mixed experimental composition.) |
| A | Elai! | Teşekkür ederim! |
| B | Lanei! | Rica ederim! |

Greetings use attested v1.0 forms; the other lines are candidate compositions. No claim that the profile parses every line. A larger human dialogue will require context tracking, pronoun resolution, vocabulary for task identity, deadline expressions, and independent review.

## Academy — eight beginner lessons

The Academy module groups 66 source example selections (some examples may be context-sensitive) into eight lesson topics. Each record includes its original source ID, line and assistant review status. Answers are optional. Answer feedback reports normalized source-string equality rather than semantic correctness; this cannot grade natural translation or proficiency.

```bash
python -m alei_language.cli academy
python -m alei_language.cli academy greetings --reveal
python -m alei_language.cli academy greetings --number 1 --answer 'Alei!'
python -m alei_language.cli l10-message 'Şe Sai ne va yenilen ardıman, Mei va miraven sain.'
python -m alei_language.cli l10-message 'Mei va tavreken leriman.' --bindings '{"clause.Patient":"task-0042"}'
python -m alei_language.cli l10-bench
```

## Development evaluation

The generator exhaustively enumerates the supported single-clause slots (52,704 structural combinations) and tests exact encode/decode identity. Twelve negative strings check marker conflicts, missing objects, extra clauses and trailing text. Implausible meanings may occur in the Cartesian product. Encoder and decoder share the same definition; the result is a software consistency baseline, not independent translation evidence or a claim of efficiency against other languages.

The next experiment must use independently annotated meaning targets, human comprehension, naturalness judgments and separately controlled evaluation data. The existing source corpus and all generated cases are open development material, not hidden tests. The language owner need not conduct the technical work personally; owner decisions remain distinct from software releases.
