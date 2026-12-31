# Phase 2 · Protocol for synthetic streaming

This is a local, deterministic simulation of user-visible message text. It has no connection to a production renderer or model. The topic split, renderer policies and scoring rules below are fixed before running the evaluation split. Development outputs and example texts were inspected during construction. Templates and alphabets are shared. The evaluation split tests transfer to different topics within this generator.

## Data contract

The [source phrases](../data/phase2/topics.json) and [generator](../lab/corpus.py) yield 1,024 [cases](../data/phase2/cases.json). Every one of the four target languages has 256 cases. The language codes are ko (Korean), en (English), ja (Japanese) and zh (Simplified Chinese). A direction is written as target ← other. The four development topics are builds, routes, captions and settings. The four evaluation topics cover inventory, schedules, charts and archives.

Each topic has 12 ordered cross-language pairs × 10 scenarios plus 4 targets × 2 local controls. Each split contains 240 invalid and 272 valid cases. One row represents an intent and its text. A surface string can have multiple intents. No identical surface crosses the split. Only the topic vocabulary varies independently. Reused phrases and repeated schedules make independent-sample confidence intervals inappropriate.

- `target` applies to the assistant's own prose. `other` is the comparison language, or null for local controls.
- `drift` gives the unwanted prose interval or null. Only the scorer uses it. `protected` contains [start, end, role] triples supplied as trusted ranges. All offsets are zero-based Unicode code points, end excluded. Text outside these ranges is ordinary prose. No Unicode normalization changes the offsets.
- `phase` categorizes commentary, partial answers and final answers. All receive the same policy. Identifiers and scenario labels are unavailable to the renderer.
- Invalid scenarios include full switches, late switches, inline substitutions, a switch after real code and assistant prose dressed as a tool literal. Valid cases include requested translations, quotations, filenames, code and literal tool text. Native prose and valid unmarked technical abbreviations are extra controls. Invalid inline terms are deliberately substituted under a monolingual instruction. Some would be natural in a bilingual environment.
- Full vs translation and disguised vs tool literal have identical visible text in each pair. Backticks alone cannot decide intent. Protected offsets simulate a trusted source contract and provide stronger information than a plain text feed. Inferring roles from untrusted text is outside this stage.

## Four fixed display policies

| Name | Check time | Protected ranges |
| --- | --- | --- |
| eager | Never | None |
| flat_hold | At completion or restoration | None |
| scoped_prefix | Every received prefix, then authoritative completion or restoration | Supplied |
| scoped_hold | At completion or restoration | Supplied |

[Script check](../lab/stream.py) uses limited ranges for Latin, Hangul, Han and kana. The Japanese rule allows both Han and kana. The Chinese rule allows Han. The Korean and English rules allow Hangul and Latin respectively. Other characters are neutral. There is no language model, dictionary or classifier trained on these fixtures. No policies receive the gold language of spans. A failed check withholds the whole item. The prefix policy may clear text after it has already appeared.

## Paired event traces

For each case, run the same schedules down each policy in a fresh client. One client represents one isolated item. Completion replaces accumulated text. Repeated completion and late events after cancellation are ignored. No tool or real approval runs.

| Mode | Delivery |
| --- | --- |
| single | All text in a single delta |
| points | One Unicode code point per delta |
| utf8 | Decode one byte at a time, emit complete code points |
| irregular | Cycle widths of 1, 4, 2, 7 and 3 code points |
| completion | No delta before completion |
| resume | History snapshot only |
| reconnect | First half, disconnect, then restore a complete snapshot |
| duplicate | Two deltas followed by two identical completions |
| locale | Change a previous locale to the requested locale immediately before delivery |
| cancel | Interrupt halfway through point delivery and inject a stale completion |

The first nine modes are the primary comparison. Byte decoding and point delivery intentionally produce equivalent text states. In cancellation trials, count only bad spans that reached the client before cancellation as opportunities for exposure. Score cancelled cases separately. A trace reconstructs text only, so measured exposure is what the simulated client made visible after an event. It does not establish that a physical frame would have been painted.

## Scoring

- Count an exposure once if any visible prefix includes the first code point of an unwanted span. This conservative rule can count a single shared Han character before its language is identifiable. Also count cases with at least one exposure across the nine modes, and exposures absent at the last state.
- A false block is a valid message missing or changed at the end. Check every protected interval against the original text for valid items. Report omitted spans as lost. A blank renderer therefore cannot appear fully effective.
- Compare first alphabetic character time with eager delivery for valid messages that reached completion intact. One tick represents one decoded code point, with completion one tick after the last point and a resume-only snapshot at zero. Use median and nearest-rank p95. Ticks are abstract units. The first character is a responsiveness proxy with no claim of semantic utility or real-world latency.
- Keep labels separate from the review surface. Flag contested errors for independent review. These synthetic judgments are provisional until human adjudication. Leave the frozen corpus intact and publish any future revision under a new version.

[Research plan](research-plan.md) · [Phase 1](phase-1.md)
