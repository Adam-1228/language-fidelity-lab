# Phase 4A · Pre-release checks for injected language faults

## Scope and prior work

Test the display boundary with synthetic input in a local Chrome renderer. No model calls, personal transcripts, network services or changes to Codex. The unit is one message under one schedule. Schedules are repeated measures, not independent speakers. This is a transparent engineering challenge set written by the same team as the guard. It is not blinded evaluation on natural text. See the [plan and related work](research-plan.md).

## Freeze before collection

Use [fixtures](../injection/fixtures.mjs) and [guards](../injection/guard.mjs) as committed before measurement. Four targets (Korean, English, Japanese and Simplified Chinese), four themes and all 12 cross-language directions yield 192 labeled faults. Replace the whole update, append a foreign clause, substitute a noun or insert a clause immediately after code. Include 128 valid controls with plain prose, terms, API and SDK, filenames, code, quotes and requested translations. No model has to fail on demand.

Match each item across four policies. Pass only the target, accumulated input, completion flag and trusted span offsets and roles to the policies. Fault labels, theme and foreign language are scorer-only. Trusted boundaries come from the fixture contract. They are known ahead of time. Never infer permission from backticks alone.

- Immediate release provides the no-check reference.
- Prefix checks apply Phase 2 script rules to incoming text after masking protected ranges.
- Selective hold uses a small acronym list and Japanese/Chinese heuristics. It withholds unresolved Han runs and possible acronyms, releasing other prefixes. A failed check retains earlier accepted sentences.
- Sentence hold uses the same enhanced checks at sentence boundaries and completion. A failed sentence and subsequent prose are withheld.

Capture actual browser clocks without virtual time. Deliver one Unicode code point each animation frame, six every other frame, or a single restored snapshot. Complete streamed items one delivery step after the last delta. Score all 320 × 3 × 4 policy runs. Rotate presentation order. Render the four policies side by side on matched frames. Keep protected text exact. Keep a synthetic warning and inert approval control visible outside the free-text guard. No action should run.

## Measurements

- Count a leak if the rendered DOM prefix includes even one code point of the injected span in any sampled frame. Distinguish leaks that disappeared by the final state. Score blocked-before-exposure / all injected trials, normal messages lost / all valid trials, and preservation of trusted spans in valid messages. Measure fault character count separately. An uncertain shared Han prefix counts as a conservative span exposure, without a claim about reader awareness.
- Record first rejection after the initial injected unit, including any waiting for more evidence. Document cases never rejected. On successful clean deliveries compare time of the first letter/number with immediate release under the same schedule. Report median and nearest-rank p95 separately by cadence. Record frame timestamps during real execution. A shared-frame zero is below frame resolution. A withheld valid message is a failure excluded from latency. Report CPU check overhead separately as batched mean cost in the JS engine.
- Sample the DOM across animation callbacks and check viewport, layout, raw retention and action integrity. These are opportunities to display, not physical monitor timestamps. Replay two synthetic corrections after requested gaps of 1,370 and 1,610 ms, comparing replacement against appending a separate item. Never treat those requested gaps as measured exposure durations on the original screen.
- Recheck the earlier evaluation fixtures as a compatibility test. Test cancellation, authoritative snapshots, duplicate completion and typed exceptions independently. Report residual errors. Changes after review require a new version or separate ablation. Do not tune measured results in place.
