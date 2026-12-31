# Phase 4E · Selective text display, observed status and direct meaning checks

Freeze this protocol, the corpus, implementations, worker, model hashes and version identifiers before measurement. Report exceptions and all outcomes. Do not tune on the new set. Use the 4D sources only for local regression. All other material is synthetic.

## Language projection

Measure 32 new Korean messages, each clean and with one non-Latin intrusion and one Latin intrusion in separate trials. The set includes marked UI labels, paths, quoted foreign prose and code, unmarked technical terms, unseen English names and ambiguous English strings. One placement per base message. The arms share the same input. The 4D baseline uses the unchanged 4B screen with no trusted ranges. Evaluate a new Korean projection with and without separately typed host spans. Only exact host-supplied literal text with the correct binding, revision and start location is protected. The host already knows the literal. Text cannot authorize itself.

At every Unicode code point prefix and the terminal view, track the original indices of visible letters. A leak is any visible letter from the inserted interval, even if the character itself is a legitimate technical term. A clean success requires an identical final string. A successful repair of an intrusion requires zero letter leaks and exact final correspondence to the clean counterpart, including spacing. Count survival of all original characters and any retraction of a previous prefix separately. Do not interpret the result as semantic safety for arbitrary deletions. Never use the projection as the source of job truth.

For the same 16 matched 4D source pairs, run the new unbound projection locally once without translation or model review. Report aggregate Han leaks, rollbacks, complete preservation of the Hangul sequence in mixed cases and exact paired follow-up passage. No use of historical private text outside the local process chain.

## Browser clock and status correctness

Create a fresh sandbox per trial. Use the 4C CSV worker with fixed input, the supervisor's job and attempt binding, observed exit, cancellation checkpoint, new output and expected bytes. The progress checkpoint must show three valid rows out of six with a live process. Accept completion only on a successful exit and valid new artifact. Report unknown on ambiguous evidence. Text notices are untrusted and can be missing or misleading. Test a mismatched identifier, obsolete attempt, stale sequence and duplicate on each trial. Only the local observer can send trusted packets. This is a test harness with a trusted channel assumption.

Run the 18 predefined modes in selective/observe_run.py six times in shuffled blocks, seed 405. Include four separate 120 ms delay controls. Require zero false completion claims and exact state classification with a matching Korean message. Measure elapsed time with the supervisor's monotonic clock from the start of verification after evidence becomes available to receipt of the browser acknowledgment. Include evidence checks, local transport, Korean rendering, layout, two successive animation-frame visibility checks and the return trip. Time from launching a worker and browser-only time are secondary. Exclude startup of Chrome. Screen scanout and real client scheduling are not measured.

Report every 100 ms miss, nearest-rank p50, p95 and maximum. Primary target is at least 95% correct and visible within 100 ms with no false completion. A strict all-trials target is reported separately. Delayed controls are excluded from the speed result and should all miss. Do not silently rerun slow trials.

## Direct bilingual test

For 16 new source messages (8 Chinese and 8 Japanese), compare direct single-pass Korean translation using the same frozen local NLLB weights as 4D with Korean wording produced from the matching full structured facts. The structured method has additional information and must not be described as recovering missing facts from free prose. No translation arm sees the other output, the gold verdicts or the evaluator. Do not run a reverse model.

Randomize 32 candidates plus 12 independent controls (4 faithful and 8 with material meaning changes). A separate blinded evaluator receives only source, Korean output and a randomized item number. Mark as faithful only if the action, agent, object, source/destination, counts, scope, timing, status, polarity, modality and qualifiers agree. Allow natural paraphrases. Count uncertainty as a miss, and flag failures by category. The review is model-based, without a human reference panel. Require at least 11/12 control decisions correct and at least 7/8 deliberate errors detected to rely on the review. Record controls separately.

For each synthetic event, independently require the same multiplicity of each literal field and Arabic numeral, ignoring attached Korean particles. Match Latin identifiers including file extensions and punctuation, without counting digits inside identifiers again. Compare multisets because natural Korean word order can change. The combined outcome requires a faithful bilingual judgment and the literal check. Never substitute a short interim status for full semantic recovery. Results apply to the tested domains only.
