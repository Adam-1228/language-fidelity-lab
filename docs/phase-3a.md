# Phase 3A · Japanese and Simplified Chinese in live Codex turns

**No language switches were observed under either evidence condition.** The short pilot does not establish equivalent rates or address long conversations. This result measures displayed-language generation at the client boundary. The synthetic replay in Phase 2 measured errors in a script-based display check.

[한국어 결과](phase-3a.ko.md) · [Frozen design](phase-3a-protocol.md) · [Source passages](../data/phase3/tasks.json) · [Coded observations](../data/phase3/observations.json) · [Summary](../data/phase3/summary.json)

## Execution

On 2026-12-31 KST, 36 separate one-turn requests ran sequentially through the Windows desktop installation's [Codex App Server](https://learn.chatgpt.com/docs/app-server) using ChatGPT authentication, runtime `0.180.0-alpha.5.1`, `gpt-6.3-astra`, low effort requested, default service tier. Each thread was ephemeral and isolated. A synthetic tool returned two passages. No personal project data was supplied. The desktop UI, inherited system environment, saved history and saved user instructions were outside this experiment. Findings apply to this client configuration.

The [design](../lab/pilot.py) and protocol were committed locally as `b0ba6c8` before sampling. Three scenario families, two targets and two reminder conditions formed 12 blocks. Each block randomized three input languages while fixing the task, target and reminder. Every cell received one generation. There were 36 evaluable progress updates and 36 evaluable final replies. All 72 tool requests returned in their assigned order. No missing phases, interrupted turns or replacements occurred.

## Counts by target and evidence

| Response | Evidence | Progress switches | Final switches |
| --- | --- | ---: | ---: |
| Japanese | Chinese | 0/6 | 0/6 |
| Japanese | Korean | 0/6 | 0/6 |
| Japanese | English | 0/6 | 0/6 |
| Chinese | Japanese | 0/6 | 0/6 |
| Chinese | Korean | 0/6 | 0/6 |
| Chinese | English | 0/6 | 0/6 |

Counterpart evidence gave 0/12 vs 0/24 for the pooled controls at each endpoint. The average within-block difference was 0 percentage points. The reminder and implicit-language arms had 0/18 each. No event means no basis for ranking directions or estimating improvement from the reminder. A relative risk ratio of zero over zero is undefined.

Under an illustrative independent, equal-risk model, zero events in 12 observations gives a one-sided 95% upper reference of 22.1% using `1 - 0.05 ** (1/12)`. With only six per direction it is 39.3%. The pooled control reference is 11.7%. Scenarios repeat and conditions differ. These are sensitivity illustrations rather than population bounds or a paired inference.

## Review and trace integrity

One AI reviewer inspected all generated prose in shuffled batches with target language shown. The scoring view omitted source and reminder labels. The first response had already been seen during an instrumentation check. No independent human rating is claimed. Grammar, vocabulary and inflection were considered together. Shared Han characters alone did not determine the label. As a secondary check, all 36 Japanese messages used kana and none of the 36 Chinese messages used kana. This script cue alone would miss some within-sentence mixing.

All 1,861 received text deltas concatenated exactly to the corresponding completed items. No unmatched streams were found. This does not measure what a physical display painted. The final responses all conveyed the requested key facts. Three Japanese responses to the library task used two sentences despite a one-sentence request (T02, T16, T18). This is a format error. It is excluded from language-switch counts.

Reported usage was 37,022 input and 3,578 output tokens, totaling 40,600 across the 36 turns. Turn totals ranged from 998 to 1,314. Token counts reflect calls inside each turn and do not measure the length of a single context. Usage monitoring did not trigger the predeclared stop.

## Reproduction boundary

Run `python -m lab.pilot_metrics` to recalculate both endpoints from the coded observations offline. The released fields omit content and account identifiers. The synthetic prompt texts, fixed English role instructions and assignment order are in the design files. The account-specific collector and message-level review stay local.

The collector used `thread/start` with `ephemeral` and `isolatedDynamicTools` enabled, no environments, no fallback, a read-only sandbox, and a single function named `read_batch` accepting integer batch 1 or 2. It served each passage as one inputText item. A message's phase and preceding tool count identify its position. It joined deltas by item, checked completed text and took the last thread total. A replay of the assignments may produce different language.

## Next test

Phase 3B should manipulate length, source-language exposure and compaction with matched histories. Preserve both control languages and the same two endpoints. Obtain independent language review, record automatic compact events and predefine a budget and a minimum effect before scaling. See the [research plan](research-plan.md).
