# Phase 4D · Preventing exposure and recovering Korean progress messages

[Protocol](phase-4d-protocol.md) · [한국어 보고서](phase-4d.ko.md) · [Observations](../data/phase4d/observations.json) · [Post hoc synthetic check](../data/phase4d/synthetic-check.json)

**The guard withheld Han characters in 16 of 16 historical incidents, but the final guard-only view was empty in every case.** A separate offline translator produced 11 candidates meeting Korean script requirements in 12 attempts. None met all the prespecified criteria for release. The semantic fidelity of the translations remains unverified.

## Frozen design

Commit `0f355c5` pinned the guard at `6eaa78a`, the local model files, the protocol and the evaluation code before the new replay. The 16 additions were previously characterized, selected for an explicit acknowledgment in the next Korean progress update, and matched to their source and follow-up records by digest and adjacency. Only the source entered translation. The original three screen-confirmed regression examples were excluded. The operating system, source paths and case links are private. The test does not establish historical UI exposure, population frequency or installed product behavior.

## Results

| Unit | n | Strict prevention | Attempted | Korean script | Accepted |
| --- | ---: | ---: | ---: | ---: | ---: |
| Full Chinese update | 8 | 8 | 8 | 7 | 0 |
| Mixed Korean and Han | 4 | 4 | 4 | 4 | 0 |
| Two to five Han characters | 3 | 3 | 0 | — | 0 |
| Single Han | 1 | 1 | 0 | — | 0 |

No Han character appeared in any of 1,127 nonterminal code point prefixes or 16 terminal views. Fifteen first vetoes coincided with the first Han character. One veto came earlier and that case also showed a visible rollback. The old closed parser recovered 0/16. In a separate paired diagnostic 13/16 following Korean updates passed unchanged. Three were partially suppressed and involved rollbacks. The paired controls contain no Han characters and cannot estimate general specificity.

| Cost | n | Nearest-rank p50 | p95 |
| --- | ---: | ---: | ---: |
| First Han prefix, one guard call | 16 | 0.3 µs | 1.0 µs |
| Full source, one guard call | 16 | 1.8 µs | 3.7 µs |
| Forward translation | 12 | 4.851 s | 20.151 s |
| Translation plus back-translation and proxy checks | 12 | 9.883 s | 22.648 s |
| Historical gap between logged messages | 16 | 1.957 s | 70.901 s |

Guard timings are within-case medians of 31 calls after warm-up. Translation used one measured CPU run per source, after warm-up. Excludes waiting for original text, process startup, model loading, transport and rendering. The fastest candidate took about 454 ms. No release met the 100 ms target. Time to an accepted repair is undefined. The recorded follow-up gaps are separate historical observations.

## Why no repair passed

[Meta NLLB-200 distilled 600M](https://huggingface.co/facebook/nllb-200-distilled-600M) ran offline in a separate noncommercial research arm. We abstained on four fragments. Among 12 attempts, 11 met the script test, six preserved ordered numeric and Latin tokens, six matched the fixed state cues and eight passed the final guard intact. Five future markers and one negation marker differed. Only two candidates passed the script, literal and cue checks together. The highest reverse overlap was 0.34029, below the frozen 0.45 threshold. None qualified. A changed marker does not itself prove a false claim. No historical job was re-executed or certified.

In the prespecified synthetic stress test, the remaining rules passed all four valid examples and two of six invalid examples given perfect reverse strings. They missed an action reversal and a direction reversal. A **post hoc** diagnostic ran only the reverse direction on all six previously approved 4C faithful Chinese-to-Korean synthetic translations. One met the same threshold. In synthetic L06, the reverse translation changed a failed read into a successful one. This exposes a failure mode of the evaluator. Neither the previous model verdicts nor the round trip substitute for independent bilingual review. No threshold change or second natural replay was used.

Future experiments should separate interim status backed by trusted events from complete recovery. Check action, direction, entity binding, polarity, numbers and temporal scope directly, with blinded bilingual judgments and fresh held-out cases. Report rollbacks, suppression of acceptable spans and time to useful display.

## Verification

Use Python 3.11 or later and Node.js 24 from the extracted package or repository. The checks require no private data, weights, internet or external Python packages.

```sh
python -B -m lab.phase4d_report
python -B -m unittest discover -s tests -p "test_phase4d*.py" -v
```

The checker verifies frozen file digests, cohort membership, case-level invariants, summary counts and quantiles. It recomputes the synthetic diagnostic scores from saved synthetic text. Exact historical timestamps, individual follow-up gaps and raw event streams stay private, so the public artifact cannot independently verify the original gaps, string labels, semantic quality or clocks. The private runner requires the original local links, versions and model files. It refuses to overwrite the result. The model is available under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) and is omitted from the bundle.
