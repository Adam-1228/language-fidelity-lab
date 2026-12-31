# Research plan

**Can an agent use multilingual evidence and still keep every user-facing update in the chosen language?** Consider a Korean conversation that asks for an English issue based on a Japanese manual. A good result has Korean progress messages and explanations, exact commands and quotations, and an English issue.

The unit of language choice is a span with a purpose. A single rule applied to every character would corrupt the deliverable.

## Three questions

1. **Generation.** Which instructions and context conditions affect the language of the first assistant text available to a client? The observable response may already have passed through provider processing.
2. **Display.** Can a client prevent unintended prose from reaching a reader while preserving useful progress, safety information and requested foreign-language content?
3. **Feedback.** Can coarse, locally reviewed counts expose regressions even when a display correction succeeds?

## Six stages

| Stage | Work | Evidence needed to advance |
| --- | --- | --- |
| 1 · Observation | Separate full switches from ambiguous fragments and define the observation window. | [Case report](phase-1.md), checked aggregates, limits and timing control. |
| 2 · Synthetic benchmark | Expand the small timing control into labeled multilingual streams. | Held-out cases, explicit span roles, interrupted delivery, restoration and human review of disagreements. |
| 3 · Controlled Codex trials | Vary history compaction and instruction persistence using synthetic tasks. | Repeated independent histories, paired comparisons, resource accounting and uncertainty estimates. |
| 4 · Display prototype | Compare immediate display, sentence buffering, full-update validation and localized event templates. | First-visible errors, valid text retention, timing and user action integrity. |
| 5 · Open weights, conditional | Compare prompt baselines, decoding interventions and optional training on a suitable open model. | Matched tasks, model and license record, compute budget, independent quality checks. |
| 6 · Integration | Combine the promising generation and display interventions. | Held-out results, negative findings, cost, reproducible synthetic traces and an independent report. |

## Experiment design

### Controlled histories

Build unrelated synthetic sessions in which the required output language is explicit. Balance tool-result language, task type, evidence size and position. Use both monolingual controls and multilingual controls with an intentionally foreign deliverable. Change one dimension at a time before testing interactions.

For each eligible saved history, branch at the same turn and randomize execution order.

| Arm | Manual compaction | Reassert language on the next request |
| --- | --- | --- |
| A | No | No |
| B | No | Yes |
| C | Yes | No |
| D | Yes | Yes |

Use the documented [Codex App Server](https://learn.chatgpt.com/docs/app-server) operations `thread/fork` and `thread/compact/start`. Wait for completion of the `contextCompaction` item. Record any unplanned automatic compaction separately. Compare C with A and D with B. The contrast between these differences estimates whether reminders change the effect of manual compaction. Also compare uncompressed histories at matched token lengths. Compaction changes both content and length, so report the total effect of the intervention separately from any mechanism hypothesis.

Hold model, client build, reasoning settings, tool responses and follow-up request constant within a block except for the assigned reminder. Report missing phase metadata, refusals, interruptions and turns without progress. Define stopping points before collection. Use a pilot to budget independent histories and choose precision before a confirmatory run. Resample whole independent histories with all their branches for uncertainty estimates. Avoid treating repeated messages as independent trials.

### Test every visible state

Replay the same event records under all display policies. Group by thread, turn and item. Preserve `commentary`, `partial_answer` and `final_answer` when available. Keep unknown phases separate. Test split words, late language changes, no deltas, cancellation, reconnects, repeated completion, history restoration and explicit locale changes. Include filenames, code, quotations and translation requests. A reviewer labels expected language and literal spans before replay.

Keep the language preference outside compressed history and separate from the menu language. A strict progress option can use translated templates driven by verified events. For richer updates, buffer short narrative messages, check the text and show a truthful localized status if the check is inconclusive. A template cannot claim completion before the event occurs. Questions, warnings and approval requests need a dedicated visible path that preserves the action, its arguments and the user's ability to decline. Never repeat a tool action to repair its wording.

### Measure and learn

| Measure | Numerator or observation | Denominator or unit |
| --- | --- | --- |
| First-output error | Reviewed unintended prose before client correction | Evaluable generated messages |
| Visible error | At least one bad visible state per message | All eligible messages, including suppressed ones |
| Repair success | Correct, faithful replacement before exposure | Confirmed pre-display errors |
| False block | Valid message unnecessarily withheld or altered | Valid controls |
| Utility | Useful updates delivered, exact protected spans retained, tasks correct | Report each on its own eligible population |
| Delay | Time to first useful text and added display latency | Paired median and 95th percentile in milliseconds |

Do not count an empty screen as success. Report omissions, abstentions and indeterminate cases separately. Compare quality with and without the display layer to catch degradation masked by repairs. For local feedback, group by coarse input and compaction bands and message type. Review possible errors locally. Publish only reviewed aggregates or synthetic fixtures and suppress identifying combinations. Convert a verified failure pattern into a new synthetic regression case and keep the held-out set separate.

## Related work

[Understanding and Mitigating Language Confusion in LLMs](https://aclanthology.org/2024.emnlp-main.380/) motivates multilingual prompt baselines. [Output Language Alignment in Code-Switched LLM Interactions](https://aclanthology.org/2026.acl-long.2162/) motivates tests where instructions and task content use different languages. This plan adds explicit evaluation of the intermediate states a reader can see.

[Project overview](../README.md) · [한국어 안내](overview.ko.md)
