# Phase 4B · Detecting a switch and recovering the original meaning

[한국어 보고서](phase-4b.ko.md) · [Protocol](phase-4b-protocol.md) · [Detection](../data/phase4b/classification.json) · [Timing and fidelity](../data/phase4b/results.json) · [Exploratory tests](../data/phase4b/supplement.json)

31 December 2026. A local Chrome experiment with synthetic data. We made no live model calls or changes to Codex. The earlier [4A experiment](phase-4a.md) showed that stopping exposure can leave empty updates.

## Detection

We froze the [detector](../recovery/detect.mjs) at 8cbf746 before creating the new cases. It checks differences between the Han character repertoires of Python's ISO-2022-JP and GB2312 codecs, selected phrases, scripts and common technical terms. A pending Han run can trigger a rejection before release. These repertoire differences are fallible evidence about conventional spellings. They do not identify a language with certainty.

| Set | Prior selective hold, prevented | Revised, prevented | Revised, valid losses |
| --- | ---: | ---: | ---: |
| 4A Japanese ↔ Simplified Chinese | 69/96 | 96/96 | 0/192 |
| New progress messages | 309/426 | 369/426 | 144/432 |
| Embedded term subset | 21/138 | 81/138 | — |
| ICU label pairs | 0/78 | 66/78 | 0/192 |
| Phase 2 evaluation replay | 2,097/2,160 | 2,133/2,160 | 0/2,448 |

We used three delivery schedules for each condition and the original nine non-cancelled schedules in Phase 2. Old sets are development checks. Phase 2 protected losses fell from 81 to zero. The new [24 pairs](../recovery/items.mjs) were constructed after the freeze by the same author. They have no independent bilingual review. The Japanese target had 189/213 prevented and the Chinese target 180/213. All 57 misses involved a noun or short term. All 144 normal losses involved DNS, repeated across 48 cases. Both rules had these losses. A name or synonym judged wrong by construction could be acceptable to a speaker.

We used ICU 78.2 via Node Intl.DisplayNames to enumerate region and language codes and supported currencies. The frozen [label data](../data/phase4b/names.json) contain 16 distinct paired labels meeting the two-to-eight Han filter. Three identical pairs were used only as controls. The test measures adherence to locale-specific labels. It cannot estimate confusion rates in natural conversation.

## Recovery

We fixed the [runner](../recovery/run.mjs) and [recovery logic](../recovery/repair.mjs) at ecdb85c. A separate suite used eight kinds of state (running, paused, failed, waiting for permission, clarification, warning, cancelled, complete), four file/count variants and four target locales (Korean, English, Japanese, Simplified Chinese). Source prose used Japanese or Simplified Chinese. The 128 synthetic statuses each ran under single-code-point, six-point and restored snapshot schedules. Each run had 384 input streams and five matched arms. We repeated the run once. The schedules and runs reuse cases.

| Arm | Exposed | Semantics restored | Restored with no exposure | From input, p95 | From rejection, p95 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Guard alone | 12 | 0 | 0 | — | — |
| Recover after rejection | 12 | 372 | 372 | 49.9 ms | 18.0 ms |
| Localize from the event at arrival | 0 | 384 | 384 | 18.2 ms | — |
| Event available 120 ms after rejection | 12 | 372 | 372 | 182.8 ms | 151.3 ms |
| Parse a known complete source form | 8 | 384 | 376 | 614.8 ms | 613.5 ms |

For the reactive policy, all 372 rejections produced faithful text by the next sampled callback within 100 ms. Median time after rejection was 16.8 ms. Twelve cases never triggered this path, all from one Chinese cancellation template targeting Japanese. Proactive localization assumed a matching, correct, exhaustive event available at the first input. The repeat matched all exposure and recovery counts. Reactive p95 was 49.2 ms from input and 18.0 ms from rejection. Nearest-rank timing statistics include successful outputs only, with the corresponding start time available. For a single code point per frame the parser took 717.3 ms p95 from input versus 50.5 ms for reactive recovery.

A separate [inverse grammar](../recovery/audit.mjs) reads the final displayed sentence and checks state including fixed polarity and next action, exact file and counts. It detected 512 deliberate mutations. The source parser recognizes just 16 authored formats. It declined 384 variants with additional or altered material and all 128 post-run natural paraphrase cases. This result supports closed event localization only. No general translation quality or preservation of arbitrary qualifications has been demonstrated.

The prototype rejected all 640 absent, stale, mismatched, incomplete or inconsistent packets. A valid identity and revision carrying the wrong file nevertheless fooled it 128/128 times. In an exploratory check a simulated request receipt caught all 128 filename and 128 total-count mismatches. Incorrect lifecycle claims that matched the receipt still passed in 128/128 cases. Separately, a trusted term span recovered all 144 DNS cases while shielding only the term, leaving appended STOP blocked in 144/144 probes. Both checks used known failures and are excluded from the main benchmark.

Each browser run sampled 902 real-time animation intervals. Visibility is assessed on viewport-checked DOM states, not physical perception. The four synthetic controls yielded the expected names in the Chrome accessibility tree. Re-render and DOM reattachment retained one inert button each with zero activations. Screenshots of the controls had identical hashes across runs. No speech output, live authorization, remote reconnect or human comprehension test was performed. Original text and simulated events remain separate. All measurements use synthetic cases.

## Reproduce

From the repository root, use Python 3.11+ and Node 22.4+ (tested with 3.13 and 24). No external packages are required. Set PYTHON if necessary.

```sh
python recovery/charset.py --check
node --test tests/test_4b_guard.mjs tests/test_4b_repair.mjs tests/test_4b_replay.mjs
node recovery/classify.mjs
node recovery/check.mjs
node recovery/stress.mjs
node recovery/report.mjs work/phase4b-dashboard.html
```

These commands verify saved measurements and reconstruct the dashboard. For new timing runs, use separate new directories and set CHROME_PATH if local Chrome is outside the default Windows location. The runner uses its own profile and loopback connection. Screenshots stay local. A fresh run has different timings.

```sh
node recovery/run.mjs work/retest-b
node --input-type=module -e "import fs from 'node:fs';import {analyzeRun} from './recovery/score.mjs';console.log(analyzeRun(JSON.parse(fs.readFileSync('work/retest-b/measured.json'))).all)"
```
