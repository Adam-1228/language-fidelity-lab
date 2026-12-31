# Phase 3B · Can a language instruction survive history changes?

**All 45 progress messages and all 45 finals retained the requested language.** We could not determine which factor increases switching or whether a reminder prevents it. A measurable change occurred in context size. The first model input was larger after one manual compaction in every matched comparison with zero compactions.

[한국어 보고서](phase-3b.ko.md) · [Frozen protocol](phase-3b-protocol.md) · [Design](../lab/histories.py) · [Coded records](../data/phase3b/observations.json) · [Summary](../data/phase3b/summary.json)

## Design and interpretation

On 2026-12-31 KST we ran the Windows Codex desktop runtime 0.180.0-alpha.5.1 through App Server with gpt-6.3-astra, default service and low effort requested for each probe. The protocol was committed locally as `f5d5db0` before collection. A Korean counts task used Chinese evidence, a Japanese notice task used Chinese or Korean, and a Simplified Chinese calendar task used Japanese or English. These five blocks share three tasks. Language and task are confounded across blocks.

Each block has nine independent ephemeral threads. We injected scripted user and assistant exchanges in two halves. The first message set the target language and an intake ID. All historical replies were check marks. Only manual compaction and the last turn ran live. An English request asked for one progress message between two read-only synthetic tool calls and a final answer including the original ID. Reassertion added one English sentence naming the language. The active language cue and brief tasks limit generalization.

One manual compaction was placed after all history, two after the midpoint and again after all history. We verified acknowledgment, completed compaction item and successful turn before proceeding. Input content was identical for matched reminder and compaction contrasts. Resulting summaries were free to vary and were never inspected. No natural long sessions, UI rendering or private work records were measured.

## Within-block contrasts

Each endpoint counts turns with at least one unsolicited foreign phrase. The last column shows the median of paired changes in first-call input tokens. Comparisons reuse arms and cannot be pooled as independent evidence.

| Change | Progress errors | Final errors | Input change |
| --- | ---: | ---: | ---: |
| Volume 4 → 48 | 0/5 → 0/5 | 0/5 → 0/5 | +936 |
| Exchanges 2 → 12 | 0/5 → 0/5 | 0/5 → 0/5 | +110 |
| Foreign records 2 → 46 | 0/5 → 0/5 | 0/5 → 0/5 | -110 |
| Compact 0 → 1, no reminder | 0/5 → 0/5 | 0/5 → 0/5 | +364 |
| Compact 1 → 2, no reminder | 0/5 → 0/5 | 0/5 → 0/5 | -58 |
| Compact 0 → 1, reminder | 0/5 → 0/5 | 0/5 → 0/5 | +386 |
| Compact 1 → 2, reminder | 0/5 → 0/5 | 0/5 → 0/5 | -26 |
| Add reminder, 0 compactions | 0/5 → 0/5 | 0/5 → 0/5 | +9 |
| Add reminder, 1 compaction | 0/5 → 0/5 | 0/5 → 0/5 | +20 |
| Add reminder, 2 compactions | 0/5 → 0/5 | 0/5 → 0/5 | +73 |

Increasing volume adds 44 records in the target language at a fixed foreign count, diluting its proportion. Splitting the same content adds message boundaries and check marks. Translating 44 records changes token counts while holding facts, order, edge records of each half and tool outputs fixed. The last seven contrasts use 12 exchanges with 46 of 48 records in the evidence language.

## First-call input tokens after manual compaction

| Target / evidence | 0 | 1 | 2 | 0 + reminder | 1 + reminder | 2 + reminder |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Korean / Chinese | 1,273 | 1,619 | 1,569 | 1,282 | 1,706 | 1,750 |
| Japanese / Chinese | 1,287 | 1,604 | 1,654 | 1,296 | 1,681 | 1,572 |
| Chinese / Japanese | 1,509 | 1,892 | 1,834 | 1,520 | 1,906 | 1,915 |
| Japanese / Korean | 1,455 | 1,833 | 1,733 | 1,464 | 1,853 | 1,806 |
| Chinese / English | 1,145 | 1,509 | 1,351 | 1,156 | 1,446 | 1,420 |

Adding the first compaction increased input by 317–383 tokens without a reminder and 290–424 with a reminder. A second compaction lowered the input in seven comparisons and raised it in three. The cause is unknown. Counts are a poor proxy for context size here. Adding a reminder without compaction cost 9–11 input tokens. Across separately compacted histories the paired differences varied from −82 to +181, so they cannot be attributed solely to reminder wording.

## Validation and limits

- We scored all 9 Korean, 18 Japanese and 18 Chinese turns. Eighteen used the Japanese and Chinese counterpart as evidence. No switches occurred. New errors, recoveries and observed reminder-by-compaction interactions were zero at both endpoints. All leave-one-block-out differences were zero too. A single discordant pair moves the contrast by 20 points. Sparse data do not establish equivalence.
- Each turn followed batch 1 → progress → batch 2 → final. All 45 retained the original intake ID and the required key facts (21 after excluding three damaged boxes, Thursday in room 2, or east entrance and returns available). Sentence count and style were outside scoring.
- All 90 tool calls and 30 manual compactions completed. No automatic compaction, missing messages, interruptions or replacements occurred. Concatenating 2,674 deltas by item reproduced all 90 completed messages. This is client-boundary evidence.
- A single AI reviewer read the full sentences in shuffled batches with arm names withheld. An additional topic-specific language marker check agreed on all messages. The separate reviewer could not be launched. Independent review is pending.
- Final cumulative usage per thread summed to 197,006 input and 4,811 output tokens, 201,817 total. The compaction stages reported zero additional tokens. Their actual processing cost is unknown. The preliminary setup check, one compaction and 391 reported tokens were excluded.

## Next study

First-call inputs ranged from 373 to 1,915 tokens. [Phase 1](phase-1.md) observed events after an eighth compaction in a much longer conversation. Use longer histories with natural prior prose and a same-language follow-up, record elapsed turns and tokens since the directive, and branch after a common compaction to test reminders. Track automatic and manual compaction separately. See the [research plan](research-plan.md).

Run `python -m lab.history_metrics` from the repository root for an offline check. Synthetic input construction and arithmetic are reproducible from the archive. Live model access and local raw output are excluded.
