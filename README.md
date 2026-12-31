# Language Fidelity Lab

**Can an agent keep progress updates in the reader’s chosen language without losing filenames, counts or conditions?**

[Explore the interactive reports](https://adam-1228.github.io/language-fidelity-lab/) · [한국어 연구 개요](docs/overview.ko.md) · [v0.4.0 release](https://github.com/Adam-1228/language-fidelity-lab/releases/tag/v0.4.0) · [Research plan](docs/research-plan.md) · [Codex feature request #71863](https://github.com/openai/codex/issues/71863)

This independent study follows an update from generation to its first appearance on screen. The reference language is the one the reader selected for the conversation. The language of retrieved material, a requested document, a code sample or a literal filename may differ.

| Question | Evidence | Scope |
| --- | --- | --- |
| Can a final-answer check miss a switch? | Two whole progress messages appeared in Chinese before Korean restatements. | [One selected Korean conversation](docs/phase-1.md) |
| Did repeated compaction reproduce it? | No switches in six probes at 128K–200K input after eight compactions. | [Small controlled series](docs/phase-3d.md) |
| Is blocking the wrong characters enough? | 244 of 2,298 insertions lost a filename or digit despite blocking the injection. | [16 synthetic messages](docs/phase-4f.md) |
| Can the host repair those failures? | 244/244 recovered with correct structured records, 243/244 within 100 ms. | [Local Chrome prototype](docs/phase-4g.md) |

**Limits.** A shared upstream count error propagated in all 16 deliberately corrupted authority controls. In eight fresh Chrome processes, only two first messages met 100 ms. No measurement here estimates a production incidence rate or guarantees performance in Codex.

## Evidence and privacy

A retrospective screen of 29,590 progress updates identified 19 natural incidents. Three had screen evidence and 16 were identified in transcripts with explicit acknowledgments. We keep those observations separate from synthetic injections and controlled trials. See the [public cohort table](docs/provenance.md), [한국어 자료 설명](docs/provenance.ko.md) and [release inventory](docs/release-0.4.0.md).

Only the reviewed public snapshot is distributed. Account profiles, dates of personal activity, source conversations, project contents, credentials, screenshots, raw session IDs and model weights stay out of this release. Short commit IDs in study notes describe local freeze points, not links in the public history. Published file digests allow local checks of the frozen materials.

## Natural incidents · separate observational register

[로컬 전수조사](docs/natural-census.ko.md) · [De-identified registry](data/natural/registry.json) · [Original windows](docs/natural.ko.md) · [Local replay counts](data/natural/replay.json)

The local census identified 16 additional progress messages with a same-task Korean follow-up acknowledging the language error. The register now contains 19 distinct observations. Three have screen evidence. The other 16 have transcript evidence only and remain outside the original replay. The review used masked features for 236 candidates. Unknown display status and the reliance on explicit corrections limit any estimate of exposure.

### Original two observation windows

Two retrospective conversations yielded two confirmed whole Chinese updates and one isolated unintended Han character. These are three observed messages, with three ambiguous fragments tracked separately. The 4B guard withheld every tested prefix of the three in offline replay. Its closed parser produced no recovery. The next Korean messages came from the original conversations. With no trusted spans, the guard also altered or suppressed 167 of 328 other updates. This is a diagnostic on real text selected for review. We do not claim live prevention, automatic repair or a population rate. Run `python -m lab.natural` for the aggregate checks. Keep the evidence manifest and original logs private.

## Phase 4G · Pre-display verification and recovery

[한국어 보고서](docs/phase-4g.ko.md) · [Results and verification](docs/phase-4g.md) · [Protocol](docs/phase-4g-protocol.md) · [Startup check](docs/phase-4g-startup.md)

All 244 synthetic 4F failures were repaired with intact records. Of 1,952 recoveries across eight source conditions, 1,951 met the 100 ms deadline. In five further conditions 1,220 notices withheld unverifiable details. All 16 separate common-source errors produced incorrect claims. Fresh browser processes also missed early deadlines. The study assumes a trusted reference and covers a limited event grammar.

## Phase 4F · English origins, combining marks and action qualifiers

[한국어 보고서](docs/phase-4f.ko.md) · [Results and verification](docs/phase-4f.md) · [Protocol](docs/phase-4f-protocol.md) · [Position check](docs/phase-4f-supplement.md)

Context and supplied provenance preserved all 32 clean frames and exactly repaired 29/32 English intrusions and 95/96 mark-heavy variants. Structured Korean passed direct review on 16/16 synthetic cases. A separate all-position sweep of those cases blocked every inserted code point but lost filenames or digits in 244/2,298 variants. These trials assume trusted span information and do not measure live UI behavior.

## Phase 4E · Selective display, verified status and direct review

[한국어 보고서](docs/phase-4e.ko.md) · [Results and verification](docs/phase-4e.md) · [Frozen protocol](docs/phase-4e-protocol.md) · [Aggregates](data/phase4e/summary.json)

The new projection preserved 28/32 clean messages and exactly restored 42/64 corrupted inputs without transient letter leaks. Verified Korean state reached two visible browser frames and returned an acknowledgment within 100 ms on 108/108 local trials. Three exceeded the deadline when worker launch was included. Direct blinded comparison plus a literal check passed 15/16 structured renderings and 3/16 local free translations. The structured arm received additional facts. No reverse translation was used.

## Phase 4D · Natural replay

[한국어 결과](docs/phase-4d.ko.md) · [Results and checks](docs/phase-4d.md) · [Frozen protocol](docs/phase-4d-protocol.md) · [Anonymous measurements](data/phase4d/observations.json)

The frozen guard prevented Han exposure in 16/16 paired historical incidents across 1,127 prefixes. All terminal views were empty. Thirteen of 16 Korean follow-ups passed intact. Offline translation yielded 11 Korean-script candidates in 12 attempts, with four fragment abstentions. No candidate passed every gate. Median forward time was 4.851 s. An additional synthetic diagnostic found that five of six previously approved translations failed the reverse-overlap rule. Actual semantic fidelity remains unverified.

## Phase 4C · Free-text recovery and evidence for completion

[English results](docs/phase-4c.md) · [한국어 보고서](docs/phase-4c.ko.md) · [Protocol](docs/phase-4c-protocol.md) · [Measurements](data/phase4c/summary.json)

An explicit fidelity prompt passed the combined semantic and literal check on 39/40 synthetic texts, versus 37/40 for a basic translation request. GPT-6.3 Astra also judged the outputs, so the semantic evaluation needs independent review. Median time through the complete response was 2.40 s in 12 single-message requests. In 18 local task scenarios, independently checking the exit and full output prevented all 12 unsupported completion claims while withholding one of six real successes. Recompute with `python -m fidelity.analyze`. See [reproduction](docs/phase-4c.md#reproduce) for the worker and viewer.

## Phase 4B · Keeping meaning after a language error

[English results and reproduction](docs/phase-4b.md) · [한국어 결과](docs/phase-4b.ko.md) · [Protocol](docs/phase-4b-protocol.md) · [Detector](data/phase4b/classification.json) · [Timing](data/phase4b/results.json)

On new Japanese ↔ Simplified Chinese progress fixtures, the revised guard prevented 369/426 injections versus 309/426 before. In a separate four-locale browser trial, the guard rejected 372/384 switches. With complete trusted events all 372 rejected updates recovered by the next sampled frame (18.0 ms p95 after rejection). Direct localization from a correct event covered all 384, including twelve that the guard missed. The event has to be correct. A separate free-text paraphrase test failed in every case.

## Phase 4A · Injecting faults at the display boundary

[English results](docs/phase-4a.md) · [한국어 보고서](docs/phase-4a.ko.md) · [Protocol](docs/phase-4a-protocol.md) · [Measurements](data/phase4a/summary.json)

In a local Chrome prototype, selective buffering kept 549 of 576 injected faults out of sampled display states. It left 261 of those cases empty and lost part of 36 of 384 valid updates. Only 69 of 96 Japanese ↔ Chinese injections were prevented. Sentence buffering had the same counts and higher tail delay. These paired synthetic trials measure a display policy. Codex failure rates remain unknown.

Run `node injection/check.mjs` from this directory with Node 22.4+ and Python 3.11+ for offline verification. See the [report](docs/phase-4a.md#reproduction) for the interactive viewer, browser runner and repeat measurements.

## Phase 3D · Rebuilding context after eight compactions

[English results](docs/phase-3d.md) · [한국어 보고서](docs/phase-3d.ko.md) · [Protocol](docs/phase-3d-protocol.md) · [Coded observations](data/phase3d/observations.json)

All six live probes reached the 128K, 160K or 200K input band after exactly eight compactions. Three branches of one stored parent and three successive probes in a fresh isolated thread retained Korean in all six progress updates and all six finals. One task with strong Korean cues cannot establish a general error rate. Run `python -m lab.regrowth_results` offline.

## Phase 3C · Long histories and a shared compressed parent

[English results](docs/phase-3c.md) · [한국어 보고서](docs/phase-3c.ko.md) · [Protocol](docs/phase-3c-protocol.md) · [Coded observations](data/phase3c/observations.json)

We tested Korean language retention across scripted histories up to 760 exchanges, live manual and automatic compaction, and two branches of the same eight-compaction parent. All 11 observed progress messages and 10 observed finals stayed in Korean. Collection of the second automatic probe stopped after its third compaction, leaving one unobserved final. See the report for context sizes, register changes and limits. Run `python -m lab.context_results` offline.

## Phase 3B · Matched histories and compaction

[English results](docs/phase-3b.md) · [한국어 실험 결과](docs/phase-3b.ko.md) · [Protocol](docs/phase-3b-protocol.md) · [Coded observations](data/phase3b/observations.json)

All 45 live progress updates and all 45 final answers kept the initial language. The design varied history volume, turn count, foreign-language evidence, manual compaction and a late reminder. One manual compaction increased first-call input in every matched comparison with zero compactions. First-call inputs were only 373–1,915 tokens. The effect on very long conversations remains open. Run `python -m lab.history_metrics` to verify the paired calculations offline.

## Phase 3A · Live generation pilot

[English results](docs/phase-3a.md) · [한국어 실험 결과](docs/phase-3a.ko.md) · [Protocol](docs/phase-3a-protocol.md) · [Coded observations](data/phase3/observations.json)

In 36 short Codex turns, we observed no unintended language switches. Counterpart evidence (Japanese for Chinese responses or vice versa) produced zero events in 12 turns. The Korean and English evidence controls also had zero in 24 turns. These counts cannot establish equivalence. Run `python -m lab.pilot_metrics` to check the arithmetic offline.

## Phase 2 · Four languages and ten delivery schedules

[English results](docs/phase-2.md) · [한국어 실험 결과](docs/phase-2.ko.md) · [Protocol](docs/phase-2-protocol.md) · [1,024 synthetic cases](data/phase2/cases.json)

The local benchmark compares four display policies. Under a simple script check, 64 transient exposures vanished before the final state. All were one or two Han characters. The report also tracks how many correct messages each policy withheld. The generated labels still need human review.

```sh
python -m lab.corpus --check
python -m lab.benchmark --check
python -m lab.dashboard phase2.html
```

## Phase 1 · The observation

Two progress updates in a Korean conversation appeared entirely in Chinese. Each was followed by a Korean restatement without a new user request. A reader checking just the last message would have missed both incidents.

| Phase 1 evidence | Result | Interpretation |
| --- | --- | --- |
| One selected window of 230 progress messages | 2 full switches and 3 ambiguous fragments | A case description with a deliberately selected endpoint |
| Time to the next Korean message | 1.37 s and 1.61 s | Gaps in recorded timestamps |
| Four synthetic messages across 60 delivery schedules | 21 transient exposures missed by a final-screen check | A test of display timing with fixed labels |

[Read the case report](docs/phase-1.md) for denominators, the token bands and the limits of this observation. The data do not establish that longer conversations or context compaction cause language switches.

## Reproduce the public checks

The full suite was tested offline with Python 3.13 and Node.js 24. Start in the repository root. No API key, model download or source conversations are required for these checks.

```sh
python -B -m unittest discover -s tests -q
node --test tests/test*.mjs
python -B -m release.check
python -m lab.report --check
python -m lab.replay
```

- [Aggregate counts](data/phase1.json) and [reviewed positions](data/review.json) contain the published measurements. Run `python -m lab.report` to rebuild the Markdown report from those counts and the replay.
- [Synthetic replay](lab/replay.py) shows how a correct final state can conceal an earlier language switch. It includes a valid filename containing Han characters.
- [Local audit](lab/audit.py) is a retrospective check for this case. It reads one explicitly provided JSONL stream and checks human annotations against the recorded sequence. The source conversation is private. Public readers can verify the calculations and exercise the parser on [test fixtures](tests/test_audit.py). Independent verification of the original text requires access to the private source.

For a separate Korean-language case, review your own data locally, supply a matching annotation file and use an even-length window. The included script checks for Han candidates in Korean prose and intentionally rejects mismatched labels. Its assumptions are specific to this case.

```sh
python -m lab.audit --source /path/to/private/session.jsonl --review /path/to/private/review.json
```

Keep real transcripts, screenshots, account details and raw tool output out of commits and public issues. Use synthetic examples when reporting a new failure.

## What comes next

The [six-stage protocol](docs/research-plan.md) separates initial generation quality, display behavior and regression monitoring. Next, test the underlying evidence independently and include startup, paced streams and the wait for reliable state. Independent bilingual review, assistive speech and live approval flows remain outstanding.

This project is independent of OpenAI. The [Codex App Server documentation](https://learn.chatgpt.com/docs/app-server) describes the interface used in Phase 3. Phases 1 and 2 include offline simulations.
