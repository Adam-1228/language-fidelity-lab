# Phase 1 · When a correction comes too late

In one Korean-language Codex desktop conversation using GPT-6.3 Astra, **2 of 230** recorded progress messages switched entirely to Chinese (0.87% of this window). Both were seen on screen and followed immediately by Korean restatements. The gaps between message records were **1.37 s and 1.61 s**. Screen exposure duration was not measured.

## What we counted

We stopped at the second correction. Each assistant message marked `commentary` counts once, including corrections. User messages, final answers, tool output and duplicate event notifications are excluded. The two complete switches were reviewed against the visible conversation. A separate screen for Han characters flagged 3 short spans in otherwise Korean updates. They remain ambiguous because script alone cannot identify the intended language.

| Partition of this window | Updates | Full switches | Ambiguous fragments |
| --- | ---: | ---: | ---: |
| First half | 115 | 0 | 0 |
| Second half | 115 | 2 | 3 |
| Prior input below 200k | 185 | 1 | 1 |
| Prior input at least 200k | 43 | 1 | 2 |
| Prior input unknown | 2 | 0 | 0 |
| Before the last compaction | 208 | 0 | 3 |
| After the last compaction | 22 | 2 | 0 |

The rows show three ways to group the same updates. Add only within a partition. The token band uses the latest preceding recorded input count. Missing or zero counts are unknown. This is a proxy for context size, even when a previous usage record crosses a compaction boundary.

The window contains 8 compaction records. Both switches occurred after the last one. Among the 41 earlier updates preceded by at least 200k input tokens, 0 switched in full. The two observed switches fell in different token bands.

## What the observation supports

The two corrections demonstrate why a check of only the final visible message can miss a language problem. The sample was selected because an incident occurred. Its endpoint and grouping were chosen after observing the events. One thread supplies no independent replication, and tool mix, history and task stage change together. These proportions cannot establish a causal effect, a context threshold or a population rate.

## Separate timing check with synthetic messages

[Replay code](../lab/replay.py) uses known labels for two invalid and two valid Korean-target fixtures. Each fixture runs as a single chunk, every possible two-chunk split at Unicode code point boundaries, one code point per chunk, a completion without deltas and a restored item. A Korean correction follows each invalid fixture.

| Observable result | Cases |
| --- | ---: |
| Delivery schedules | 60 |
| Schedules with an invalid message | 25 |
| Wrong text visible with immediate delta rendering | 21 |
| Exposures missed by checking only the last frame | 21 |
| Wrong text visible when held for the fixture label | 0 |
| Valid messages lost across 35 valid schedules | 0 |

Both renderers check complete and restored items. Only the immediate renderer shows raw deltas. The filename control contains Han characters that must survive verbatim. Fixtures with more characters have more schedules. The counts measure display timing under a fixed lookup table. They say nothing about the accuracy of a real detector or the behavior of the desktop renderer.

## Evidence and next test

The [public aggregate](../data/phase1.json) and [ordinal review](../data/review.json) allow independent arithmetic checks. The source conversation stays private. The [earlier public observation](https://github.com/openai/codex/issues/71863#issuecomment-8242355177) records the original case. The [prospective protocol](research-plan.md) describes how to vary compaction and language reminders independently.

[Project overview](../README.md) · [한국어 안내](overview.ko.md)
