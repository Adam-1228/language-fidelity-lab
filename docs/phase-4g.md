# Phase 4G · Pre-display repair and the 100 ms deadline

[Korean report](phase-4g.ko.md) · [Protocol](phase-4g-protocol.md) · [Results](../data/phase4g/summary.json) · [Browser trace](../data/phase4g/trace.json) · [Startup check](phase-4g-startup.md)

We reproduced the 244 failures recorded in 4F. These were 218 filename and 26 numeric corruptions in 16 synthetic messages, yielding 58 distinct damaged strings. Commit e899a17 fixed the gate, protocol, inputs and scoring. The main trace and the separate startup design were saved in a0acf2a. No private messages, new model calls, live jobs or installed Codex changes were involved.

## What the host knew

The host pinned a digest of job identity, revision, sequence and seven structured fields. The browser replayed the original injected text one code point at a time with the frozen 4F guard. It kept projections off the DOM and verified the primary record against the pin. If required, it read a second local journal and verified it. The two copies and the pin were simulated from the same original fixture before fault injection. They model trusted storage, with no independent assurance that the original facts were correct.

Before releasing a message the gate checked the filename, ordered actions, time and tense, retry count, exact versus maximum retries and conditional prohibition. For damaged text the gate rendered a replacement from verified fields, then parsed and compared all fields once more. No usable evidence meant a Korean notice withholding details. The browser did not receive a reference sentence for scoring. The Python scorer compared every observed write with the 4F reference and checked visibility at two consecutive frames.

## Paired conditions

| Path | Trials | Exact recovery | Held | Correct within 100 ms | p95 ms | Max ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct, intact | 244 | 244 | 0 | 243 | 32.585 | 165.201 |
| Direct, missing or incorrect span | 488 | 488 | 0 | 488 | — | 38.212 |
| Verified journal | 1,220 | 1,220 | 0 | 1,220 | 32.450 | 49.105 |
| Unverifiable records | 1,220 | 0 | 1,220 | 1,220 | 32.435 | 48.294 |
| Main | 3,172 | 1,952 | 1,220 | 3,171 | 32.476 | 165.201 |

All 13 conditions crossed the prespecified 95% threshold with zero incorrect DOM writes. There was one actual write per trial during observation. In both modified span conditions, 26 pre-release candidates changed relative to the archived 4F projection. The journal recovered omissions, changed facts, obsolete versions or sequences and a foreign job ID. It was insufficient if both copies were absent, neither matched the pinned reference, or the reference itself was absent or inconsistent. A hold does not count toward recovery.

Time from the supervisor's first input read to the browser acknowledgment included local file reads, transport, all prefix projections, evidence checks, on-demand journal lookup, rendering and two animation-frame checks. The stopwatch excludes input production, waiting for the source stream, job execution, pin creation, Chrome launch and physical scanout. Local Chrome ran headless. In 1,952 recovery trials, median time was 31.907 ms, p95 was 32.497 ms, and 1,951 met the deadline. Across the main trials the maximum browser filtering and decision cost combined was 10.200 ms. The first trial took 165.201 ms in total. It stayed in the main results.

## Failure conditions and limits

Sixteen clean messages passed unchanged. All 96 meaning changes were repaired. The monitor detected all four transient-write controls. Four intentionally delayed journal reads missed the deadline. **All 16 common-source faults released the wrong count** when the trusted pin was also based on that same error. These 136 controls are separate from the main trials. An integrity check alone cannot establish the original claim's accuracy.

In a subsequent test of eight fresh Chrome processes, all 16 messages were restored. Only 2/8 first messages and 6/8 second messages met 100 ms. Every pair had one miss. These data show early-session variability. They do not identify a single cause or support a strict deadline guarantee. See [all startup measurements](../data/phase4g/startup.json).

## Offline verification

Use Python 3.13 and Node 24. No packages, credentials or browser session are required to replay the decisions and check saved timing data.

```sh
python -B -m release.check
python -B -m unittest discover -s tests -p "test_phase4g*.py" -q
node --test tests/test_phase4g.mjs
```

The compact trace uses zero-based indices into its string table for candidates and DOM writes. Time columns use microseconds. Trial IDs and failure indices are zero-based, while the interactive report uses one-based numbering. The offline check replays decisions for 3,308 main and control requests. It checks observations from the original capture and does not recreate timing or independently observe a new DOM. The supplemental tests check 16 more stored measurements.
