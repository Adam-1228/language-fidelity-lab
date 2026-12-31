# Research plan

**Can an agent use multilingual evidence and still keep every user-facing update in the chosen language?** Consider a Korean conversation that asks for an English issue based on a Japanese manual. A good result has Korean progress messages and explanations, exact commands and quotations, and an English issue.

The unit of language choice is a span with a purpose. A single rule applied to every character would corrupt the deliverable.

## Natural observations

Keep [natural incidents](natural.ko.md) separate from injections, planned agent trials and recovery benchmarks. Count a real progress message once by window and ordinal, even if a screenshot, later acknowledgment and local event all exist. Distinguish full switches, isolated unintended glyphs, ambiguous fragments and deliberate examples. Preserve the original result and log gap independently of any later offline replay. Use no private source for hosted recovery.

For future incidence measurement, choose the eligible conversations, calendar or fixed message-count boundary, target language and independent review policy before reading outcomes. Include incident-free windows and retain a denominator of all eligible assistant commentary messages. Do not end collection at an error. Track drift, visible exposure, complete repair, valid content loss and missing evidence separately. Development cases do not qualify as prospective validation. This plan starts no monitoring or data collection.

## Priorities for Phase 4

**Primary question.** When a language error reaches a streaming client, how much unintended prose reaches the display before correction, and what does prevention cost the reader? Reproducing a rare model failure is a separate objective. The [Phase 1 case](phase-1.md) motivates the test. The [Phase 3D result](phase-3d.md) describes six probes that retained Korean. Neither sample identifies a production rate or a necessary trigger.

Allocate about half the experimental effort to injection and mitigation, a quarter to user-visible timing and fidelity, and a quarter to generation studies. These are planning weights. They are not quotas for spending or trial counts.

1. **4A, fault injection.** Test a display prototype using fresh multilingual fixtures and an existing reference suite. Inject full switches, mid-sentence intrusions, appended clauses and errors adjacent to trusted literals. Compare every exposed prefix, correctly retained text and legitimate multilingual content against the unmodified stream. [Predefined protocol](phase-4a-protocol.md).
2. **4B, rendering and actions.** Verify actual screen frames, accessibility output, restoration and the time between first bad display and a separately appended correction. Distinguish content that remains on screen from content replaced in place. Exercise approval, warning and question paths independently of status prose. Never execute a tool to repair wording. Include native speaker review and measure comprehension.
3. **Generation follow-up.** Test sustained tool bursts and recent evidence language at matched context size. Keep reminders and locale state outside compacted text. Test model-side steering separately on appropriate open models. Do not infer the cause of a switch from order alone.
4. **Decision rule.** Report prevention and false suppression with denominators, delay distributions on delivered clean messages, omitted content, protected-span corruption and duplicate actions. A useful check must retain the intended information. A blank message or a generic status does not qualify as successful delivery.

### Gate after 4A

[First measurements](phase-4a.md) put recovery and Japanese ↔ Chinese disambiguation first. The selective rule missed all 24 shared-script noun injections. Of 549 prevented exposures, 261 ended empty. The earlier corpus also revealed valid Japanese sentences suppressing later protected material. Keep this version as a reference. Do not optimize on these same examples and report them as a fresh test.

- Compare independently labeled terminology, valid shared characters and wrong-language substitutions in matched sentences. Freeze unseen topics, entity names and abbreviations, and obtain bilingual judgments with an ambiguous category. Report results in each direction.
- Use verified tool lifecycle events to support accurate localized status when available. Check fact retention, omitted instructions, stale status, recovery time and whether each action can be invoked exactly once. An acknowledged event is insufficient evidence of success. When an event cannot describe the content, require faithful wording recovery and access to the original.
- Measure time to useful information alongside first text. Include actual frame capture, assistive announcements, separate correction vs replacement, reconnection and p95 at each cadence. Report the worst language pair and losses on clean controls alongside totals.

### Evidence after 4B

[Phase 4B](phase-4b.md) tested new terms, trusted localization and constrained parsing. The next priority is to separate a correct language from a correct state. Bind the item and revision to the original request, require a trustworthy lifecycle event for execution outcomes and reject unverified completion claims. Test missing or reordered events, partial facts, non-template language, and ordinary abbreviations with and without trusted labels. Evaluate whether a user can act safely without losing qualifiers. Obtain independent bilingual judgments of ambiguous word choices before claiming generalization. The Chrome samples do not establish audible delivery or real-world approval integrity.

### Evidence after 4C

[Phase 4C](phase-4c.md) compared two prompts on unstructured messages and exercised an independently observed local worker. A translation can be faithful while its source asserts an unsupported completion. Full-response translation also exceeded the 100 ms target for every single-message request. Keep actions separate from wording. Require effect-specific evidence before claiming success. Retain an explicit unknown state when the observer has no proof.

The next experiments should compare a verified localized interim status followed by free text against full-message blocking, measuring unsupported assertions at every streamed prefix. Protect filenames, UI labels and numeric spans before translation. Include native bilingual review, boundary-time ambiguity, repeated identifiers, hard negatives and clocks covering detection through first meaningful display. Test partial or remote effects where the desired artifact cannot be known byte for byte. Keep high-impact actions simulated.

### Data provenance and workload characterization before 4D

The [pre-4D audit](provenance.md) fixes the background measures, the local evidence boundary and the distribution of 19 natural incidents. Account-wide usage, local receipt totals, file-level totals, turn duration and preceding input size have distinct units. Keep those units separate. Reuse the original 3 screen-confirmed cases for regression checks. Freeze the candidate system and scoring rules before opening the 16 transcript-confirmed cases for any new replay. Label these cases as previously characterized. Their aggregate conditions have been inspected.

For a prospective risk study, classify all eligible updates by target language, preceding compactions (0–1, 2–7, 8–19, ≥20) and last same-turn input (<128K, 128K–<160K, 160K–<200K, ≥200K). Keep missing values explicit and sample unflagged messages for independent review. Account for clustering by conversation. This plan preceded the [Phase 4D replay](phase-4d.md).

### Decision after 4D

The guard withheld every Han intrusion tested. Each terminal view was empty and three paired Korean updates were shortened. All attempted repairs missed the reverse-overlap criterion, which also rejected five previously approved synthetic translations in a post hoc check. Keep the 16 replay cases fixed as regression examples. Any change now requires fresh independent evaluation. Prioritize bilingual comparison with roles, direction and polarity intact, safe display of trusted literals, verified interim status, and clocks through actual display. Do not treat a generic holding message as full recovery.

### Decision after 4E

[Phase 4E](phase-4e.md) met the local status deadline after evidence became available. Keep state claims tied to independently observed effects. Free prose still loses necessary words or leaves injected content behind. Test grapheme boundaries, explicit term origin and exact action scope on a fresh holdout. Include event precision for timing, ordering and retry limits. Measure remote or delayed effects separately from the local acknowledgment clock. Require direct source comparison and add independent human review before estimating broad semantic performance.

### Decision after 4F

[Phase 4F](phase-4f.md) found that zero inserted text can coexist with missing identifiers and counts. In the next fresh test, bind critical values outside the free-text stream, validate the complete claim before release and assess recovery using independently observed facts. Include partial and erroneous provenance, protected-span interiors, leading marks adjacent to digits, ambiguous punctuation, linguistic review and waiting costs. Keep the original and all-position suites as regression checks.

### Decision after 4G

[Phase 4G](phase-4g.md) restored damaged messages using verifiable structured records. A wrong value shared by the authority and both copies passed every check. Next, separate observation of actual effects from the record producer. Distinguish evidence of completed work from authorization and intent. Include early browser rendering, paced streams and the wait for trustworthy evidence in separate clocks. Keep the 244 failures as regression cases and avoid extrapolation from repeated message variants.

## Earlier generation priorities

1. Improve generation consistency first. Measure uncorrected output and compare language reminders under matched evidence. Later compare generation-time interventions only on models whose internals are accessible.
2. Judge language in context using grammar, inflection, vocabulary, span role and source evidence. Treat shared Han characters as ambiguous in isolation. Track genuine switches separately from script-rule mistakes.
3. Estimate direction-specific weaknesses before choosing an intervention. Begin with [Phase 3A](phase-3a-protocol.md), a live Japanese and Simplified Chinese comparison with Korean and English source controls. Evaluate Simplified and Traditional Chinese conventions separately in future work.
4. Reserve selective buffering for unresolved cases. Measure readability, delay and false suppression alongside remaining exposures. Preserve actionable warnings, questions and requested multilingual outputs.

## Three questions

1. **Generation.** Which instructions and context conditions affect the language of the first assistant text available to a client? The observable response may already have passed through provider processing.
2. **Display.** Can a client prevent unintended prose from reaching a reader while preserving useful progress, safety information and requested foreign-language content?
3. **Feedback.** Can coarse, locally reviewed counts expose regressions even when a display correction succeeds?

## Six stages

| Stage | Work | Evidence needed to advance |
| --- | --- | --- |
| 1 · Observation | Separate full switches from ambiguous fragments and define the observation window. | [Case report](phase-1.md), checked aggregates, limits and timing control. |
| 2 · Synthetic benchmark | Expand the small timing control into labeled multilingual streams. | Held-out cases, explicit span roles, interrupted delivery, restoration and human review of disagreements. |
| 3 · Controlled Codex trials | 3A tests language pairs and reminders. 3B varies history length, evidence language, compaction count and instruction repetition. 3C and 3D test sustained histories and post-compaction inputs. | Repeated independent histories, paired comparisons, resource accounting and uncertainty estimates. |
| 4 · Display prototype | Compare contextual recognition with script rules and pair-specific refinements. Test limited buffering as a fallback. | First-visible errors, valid text retention, timing and user action integrity. |
| 5 · Open weights, conditional | Compare prompt baselines, decoding interventions and optional training on a suitable open model. | Matched tasks, model and license record, compute budget, independent quality checks. |
| 6 · Integration | Combine the promising generation and display interventions. | Held-out results, negative findings, cost, reproducible synthetic traces and an independent report. |

## Experiment design

### Phase 3B · Controlled histories

The [matched pilot](phase-3b-protocol.md) crosses 0, 1 and 2 completed manual compactions with a late language reminder in five synthetic task blocks. Three additional comparisons separate record count, exchange count and translation of archive rows. A common English follow-up challenges an earlier language choice. Reconstruct each history in a fresh isolated ephemeral thread with two calls to `thread/inject_items`. This keeps earlier content identical across matching variants. Wait for a completed `contextCompaction` item and turn completion after each `thread/compact/start`. Check the actual input token count after the intervention. Keep spontaneous compaction and missing progress separate.

Compare each reminder pair and each adjacent compaction count within a block. The change in the reminder effect between counts estimates an interaction on the percentage-point scale. Manual compaction can change content and length. Matched inputs do not guarantee matching summaries. Treat the count comparison as a total intervention effect. Preserve error counts for progress and final separately and verify that a fact from the beginning survived.

### Phase 3C · Long-context stress test

The [live stress test](phase-3c.md) used nested scripted Korean histories, up to eight manual compactions and a real fork after compaction. Repeated automatic compaction met a predefined stop in the low-threshold series. That series is separate from both the isolated manual comparison and the stored-parent pair.

### Phase 3D · Rebuilding context after eight compactions

[Phase 3D](phase-3d.md) reached three post-compaction input bands on both sibling forks and a sequential thread. No ninth compaction occurred. Each evaluated message stayed in Korean. The task retained Korean conversational cues and the highest first input was 202,129 tokens.

### Follow-up on sustained conversations

- Hold actual input size after the eighth compaction constant and vary the recent language mix, number of tool calls and task changes separately. Compare continued Korean dialogue with extended foreign-language tool output. Include a band near the second Phase 1 observation (about 213K) when feasible. Predefine both language and register outcomes.
- Test automatic compaction under default limits separately from threshold experiments. Track which model call follows each completed compaction, changes in input size, repeated events and time to a useful progress message.

- Test fresh, unrelated histories with natural assistant prose. Include target-language follow-ups, monolingual controls and intentionally foreign deliverables alongside the fixed English challenge. Balance source language, task, volume, position and tool order. Translate the same records and check token overlap. Include an additional condition with a matched neutral sentence to separate reminder wording from additional length.
- Where supported for saved synthetic threads, use [Codex App Server](https://learn.chatgpt.com/docs/app-server) branching after a shared completed compaction to compare a reminder with the identical compressed context. Record both manual and automatic events. Compare longer uncompressed controls at similar token counts. Separate historical record counts from the actual input at the scored turn. Vary distance since the original directive separately from the number of compressions.
- Define a cost ceiling and precision target before larger trials. Predefine the event window, minimum relevant effect, number of independent histories and missing-data policy. Resample whole histories with all their branches. Account for task-level clustering and sparse events. Do not multiply the sample size by counting messages, deltas or contrasts that reuse a thread.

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

[LCB](https://aclanthology.org/2024.emnlp-main.380/) and [OLA](https://aclanthology.org/2026.acl-long.2162/) motivate tests of partial intrusions and instruction–content mismatch. [Language Confusion Gate](https://arxiv.org/abs/2510.17555) masks decoding candidates, [ReCoVeR](https://aclanthology.org/2025.findings-emnlp.1056/) uses representation steering, and [Controlling Language Confusion](https://arxiv.org/abs/2505.19116) studies preference optimization. These interventions require different access from a display client.

[BabelArena, Appendix A](https://arxiv.org/html/2609.23490v3) already scores visible assistant prose across an agent trajectory, including text preceding tool calls, even if the language later recovers. [SentGuard](https://arxiv.org/abs/2606.02041) studies buffered sentence release for safety. [ADTGuard](https://arxiv.org/abs/2610.36574) studies risk detection before token release. We adapt these evaluation questions to language-specific exposure, first useful content, literal preservation and recovery around compaction. We make no priority claim.

The [Codex compaction report](https://github.com/openai/codex/issues/52562#issuecomment-6132710717) and [Claude Code status report](https://github.com/anthropics/claude-code/issues/104137) motivate tests. A [Google ADK follow-up](https://github.com/google/adk-python/issues/6273#issuecomment-4892340570) corrected the original account of compaction. Verify thread continuity and actual compaction events independently.

[Project overview](../README.md) · [한국어 안내](overview.ko.md)
