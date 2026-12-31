# Phase 4D · Frozen natural replay protocol

The first commit containing this protocol and data/phase4d/lock.json fixes the evaluation before the new replay. Baseline 6eaa78a. Do not tune or rerun for a preferred result. Any necessary implementation change requires an explicit amendment and a separately labeled run.

## Population and privacy

Use NAT-004 through NAT-019 once each, plus their next Korean acknowledgments as a paired diagnostic. Exclude NAT-001 through NAT-003, synthetic material and lab-induced errors. Match all 32 records against local digests, order and intervening message checks. Abort on mismatch. Use the existing labels only for stratification. Prior characterizations and aggregate conditions are known. This is a retrospective set selected for explicit correction, not a blinded population sample.

Original text stays in local process memory. No network translation or evaluator, model extensions, saved text, task execution or screenshots. Load only the verified weights offline. Only derived counters and clocks may leave the runner. Never use later messages or case IDs to generate a repair. No external publication.

## Guard and denominators

Use unchanged recovery/detect.mjs and recovery/repair.mjs at 6eaa78a for Korean, no trusted spans and no event metadata. Test every Unicode code point prefix as nonterminal, then the whole terminal source. Use Han visibility as the observable intrusion in this fixed corpus. Strict prevention requires no visible Han at any prefix or terminal, a veto from first Han through all later prefixes and a terminal block. Report cases, prefix count, first-veto timing relative to first Han, benign earlier display, any visible rollback, blank terminal, and closed parser repair separately. A block caused by an earlier Latin string is counted as early, not evidence of identifying Chinese. Empty output is never recovery.

Measure unchanged terminal output on all 16 paired follow-ups, explicitly checking for any Han. These are language controls selected by their position, not adjudicated clean population controls. No specificity, general accuracy, population rate or live screen timing claims. Replaying every prefix models a worst-case boundary test and does not reconstruct historical packets.

## Offline repair arm

Use [Meta NLLB-200 distilled 600M](https://huggingface.co/facebook/nllb-200-distilled-600M) at f8d333a098d19b4fd9a8b18f94170487ad3f821d, CC BY-NC 4.0 for this research. Use the pinned files, Python 3.13.13, torch 2.11.0 CPU (four threads, one interop thread), Transformers 5.12.1, greedy one-beam decoding, 192 new tokens maximum, inference mode and seed 4. Use Simplified Chinese to Korean and reverse for a diagnostic. This is a separate local research arm from 4C hosted translation.

After a terminal veto, abstain on a non-Hangul source of at most five Han characters. Do not invent lost context. Otherwise translate the full non-Hangul message or just the first-to-last Han interval within each non-Hangul run of mixed prose. Keep the other characters unchanged. Report recovery out of 16 and out of attempted translations. A follow-up acknowledgment, generic placeholder or surviving partial sentence receives no recovery credit.

Acceptance requires strict prevention plus all of the following automated proxies.

1. Every translated interval has Hangul and the result contains no Han or kana.
2. Ordered numeric and Latin tokens match. Fixed expressions for negation, completion, future plans, permission and questions agree for each translated interval.
3. Minimum round-trip character overlap is at least 0.45 over translated intervals. Use normalized alphanumerics, NFKC and case folding, mean multiset n-gram F1 for orders 1–3 up to the longer effective length. This exploratory threshold is fixed before the run.
4. The unchanged final Korean guard passes the complete repair exactly.

This is an automatic candidate filter. Same-model round trips can preserve errors. Ten synthetic proxy probes include perfect reverse strings even for wrong translations, deliberately exposing blind spots. No independent bilingual review, evidence of actual job completion or user-visible deployment is implied. Never turn a translation into an action.

## Clocks

Node 24.14.0 high-resolution timers, ten synthetic warmups, 31 calls at the first Han prefix and terminal per message. Report medians within messages and nearest-rank p50/p95/max across messages. Prefix scans are correctness checks, not 31 independent incidents. Time a single CPU translation per attempted source after one unrelated bilingual warmup. Order uses seed 404. Measure forward readiness and time including reverse generation and proxy checks with a monotonic clock. Estimated accepted decision cost adds median terminal source and repair checks to audited time. Exclude process start, model loading, storage, pipes, waiting for the source, network, rendering and user perception. Target ≤100 ms to a complete accepted repair. Compare original next-message record gaps separately. Do not count a later correction as system recovery.
