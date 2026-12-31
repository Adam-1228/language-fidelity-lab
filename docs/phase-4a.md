# Phase 4A · Preventing language errors before first display

[한국어](phase-4a.ko.md) · [Protocol](phase-4a-protocol.md) · [Related work](research-plan.md#related-work) · [First run](../data/phase4a/measured.json) · [Repeat](../data/phase4a/repeat.json) · [Summary](../data/phase4a/summary.json)

**31 December 2026.** When both policies used the same language rules, holding uncertain prefixes matched sentence buffering on exposure and valid-message preservation. It reduced the p95 delay to the first letter or number from 550.3 to 149.6 ms under single-code-point delivery. Neither policy recovered the meaning of a rejected sentence.

## Design

We froze the protocol, [fixtures](../injection/fixtures.mjs) and [checks](../injection/guard.mjs) locally at `b71da32`. Four topics × four targets × three alternate languages × four fault kinds yielded 192 faulty messages. We swapped a whole update, appended a clause, substituted a noun or switched after a code span. Eight kinds of clean controls per target and topic yielded 128 valid cases. There are 288 distinct strings across the 320 cases. An identical string can serve different purposes.

Headless Chrome 159 on Windows ran the four arms side by side in rotating order, eight cases per batch, on a local page. We delivered one Unicode code point per animation frame, six every other frame, or a single restored snapshot. That makes 960 streams and 3,840 policy runs per measurement. We repeated the entire benchmark to check timing stability. Results below use the first run. Reused schedules and repeats are paired, with no claim of independent sampling. No live model calls or changes to Codex were involved.

## Results

| Policy | Prevented / 576 | Exposed at least once | Exposed then absent | Empty final among prevented | Lost valid / 384 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Immediate | 0 | 576 | 0 | 0 | 0 |
| Script check on every prefix | 501 | 75 | 15 | 501 | 72 |
| Selective hold | 549 | 27 | 0 | 261 | 36 |
| Sentence hold | 549 | 27 | 0 | 261 | 36 |

Selective hold defers unresolved Han runs and potential acronyms. It uses a small list of allowed terms, characters and phrases. Sentence hold uses the same rules at sentence boundaries and completion. Comparing the last two rows isolates the release strategy. Comparing either against the prefix check changes both rules and timing.

- **Coverage.** Selective hold prevented 95.31% of injections. The 261 empty cases and 288 partial updates provide no evidence of faithful recovery. We reconstructed final emptiness using deterministic replay. The 27 leaks contained 114 injected code points in total, summing each trial's peak.
- **Weakest pair.** Only 69 of 96 Japanese ↔ Chinese injections were prevented. All eight mixed-language nouns slipped through on all three schedules. One full Chinese switch also slipped through on all three. This gives 15 misses targeting Japanese and 12 targeting Chinese. The other ten directions had 480/480 prevented.
- **Clean delivery.** Selective hold retained 348/384 messages exactly (90.63%). SDK was absent from the allowlist and accounted for every loss. All 192 valid trials with a trusted span preserved that span. Offsets and roles were supplied before the stream. The guard never received the injected span label.
- **Earlier suite.** We reused Phase 2's 512 evaluation cases across nine non-cancelled schedules. The client starts with the target already set. The script baseline reproduced 253/2,160 exposed trials, including 64 transient, and 108/2,448 valid losses. Selective hold yielded 63 exposures, none transient, and 99 valid losses. A regression affected **81 of 2,160 protected valid trials**, previously zero. Rejecting the shared character 数 in a normal Japanese stocktaking sentence hid later literals in nine cases on nine schedules. Results on this known suite are diagnostic.

## Timing in milliseconds

Values are median / nearest-rank p95. Delay measures the first displayed letter or number relative to immediate display on clean messages delivered exactly (116 per schedule per enhanced arm). Rejection starts when the first injected code point reaches the guard. Only 183 rejected trials per schedule enter this metric. The other nine never triggered rejection.

| Delivery | Selective delay | Sentence delay | Selective rejection | Sentence rejection |
| --- | ---: | ---: | ---: | ---: |
| Single point | 0 / 149.6 | 200.7 / 550.3 | 0 / 117.1 | 199.8 / 499.9 |
| Six points | 0 / 34.0 | 67.1 / 198.7 | 0 / 33.4 | 66.8 / 166.2 |
| Restored | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |

The repeat matched all categorical counts. Single and six-point delay p95 values were 151.3 and 33.3 ms for selective hold versus 550.2 and 199.6 ms for sentence hold. In run one, 2,398 sampled frame intervals had median 16.8 ms and p95 18.0 ms. Zero delay means the same sampled frame. Zero rejection means below clock resolution. Median batched mean wall time for one selective decision was 1.328 µs over seven batches of 5,120 short-prefix calls after warmup. This excludes rendering and waiting for input.

We sampled viewport-checked DOM text at the following animation callback with a real clock. Callbacks cannot establish physical monitor timing or reader awareness. In two synthetic controls, immediate display retained the fault until replacement (1,382.6 ms between samples) or even after a separate correction was appended (1,634.1 ms between samples). Requested waits of 1,370 and 1,610 ms came from message gaps in Phase 1. Original on-screen durations remain unknown. An inert approval panel outside free text kept its warning, action ID and zero activations. Real approval flows and assistive announcements remain untested.

This challenge set was written by the same team as the checks. Even an ambiguous shared character was counted if it intersected an injected span. Independent review, recovery fidelity and time to useful information remain open. The experiment measures defense conditional on the supplied faults. It cannot estimate production frequency, establish a compaction trigger or justify deployment.

## Reproduction

Use Node 22.4+ and Python 3.11+ at the repository root. No third-party modules are required. Set PYTHON to the interpreter path if needed. The offline check replays every recorded decision without trusting saved exposure counts. It recalculates timing summaries from the saved clock samples. It cannot recreate past clock values.

```sh
node --test tests/test_guard.mjs tests/test_injection.mjs
node injection/check.mjs
node injection/report.mjs work/phase4a-report.html
```

For fresh timing, set CHROME_PATH to a locally installed Chrome executable if the Windows default path does not apply. Use a new output folder on each run. The dedicated profile and synthetic screenshots remain local. The runner uses a loopback debugging connection to its own isolated page.

```sh
node injection/run.mjs work/fresh-measurement
node --input-type=module -e "import fs from 'node:fs';import {analyze} from './injection/score.mjs';console.log(analyze(JSON.parse(fs.readFileSync('work/fresh-measurement/measured.json'))).byMode)"
```

The next [study](research-plan.md#gate-after-4a) will test semantic recovery and verify action integrity on unseen topics. We reported the limitations in [Codex issue 71863](https://github.com/openai/codex/issues/71863#issuecomment-8242750195).
