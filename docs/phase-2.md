# Phase 2 · What a final-state check misses

[한국어 결과](phase-2.ko.md) · [Protocol](phase-2-protocol.md) · [Fixtures](../data/phase2/cases.json) · [Results](../data/phase2/results.json)

The experiment separates two choices. **Which spans should a language check cover? When should a reader see the result?** Protecting verbatim spans reduced false blocks. Holding the rest of a message until completion prevented short-lived displays of shared Han characters. Both strategies still struggled with complete Han-only passages.

## Dataset and scope

The generator crosses four target languages (Korean, English, Japanese and Simplified Chinese) with all three other languages, eight topics, ten directed scenarios and local controls. The 1,024 cases represent 736 distinct strings. Some pairs intentionally keep the text identical while switching its role. A requested translation may match an unintended progress message exactly.

Development and evaluation each contain 512 cases from four disjoint topics, with 240 invalid and 272 valid labels per split. Templates are shared. Cases, policies and the protocol were frozen locally at `d75f27e` before computing evaluation results. Labels were constructed synthetically and await independent human adjudication. This study made no live model calls.

## Held-out topics

Each policy received the same event sequences. The table counts nine non-cancelled schedules per message. Repeated schedules are paired tests. They should never be interpreted as independent samples of natural model traffic.

| Policy | Exposed / 2,160 invalid | Transient subset | Lost / 2,448 valid | Affected invalid items / 240 | Added ticks, median / p95 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Eager | 2,160 (100%) | 0 | 0 | 240 | 0 / 0 |
| Flat hold | 153 (7.08%) | 0 | 2,160 (88.24%) | 17 | 10 / 35 |
| Scoped prefix | 253 (11.71%) | 64 | 108 (4.41%) | 40 | 0 / 0 |
| Scoped hold | 189 (8.75%) | 0 | 108 (4.41%) | 21 | 15 / 47 |

A transient exposure disappears by the last event. Eager rendering never retracts an invalid completed message in this experiment. The timing proxy measures the first alphabetic character for retained valid items only. Flat hold retained just 288 valid trials, compared with 2,340 under either scoped policy. The simulated clock has no wall-time interpretation.

### Two trade-offs

1. At completion, protecting trusted spans rescued 2,052 valid trials, but 36 additional invalid trials were visible. A Latin code snippet had incidentally caused a flat Japanese script check to reject a following Chinese passage. Protecting the code revealed that blind spot. Both scoped policies retained all 2,160 valid protected controls. Their remaining 108 false blocks came from the legitimate unmarked acronym `API`.
2. With the same protected spans, waiting for completion removed 64 transient exposures. All were Japanese insertions in Chinese-target messages. The longest transient span was one Han character in 32 trials and two in 32. A shared character counts conservatively even if the language is not yet recognizable to a human.

| Target | Invalid schedules | Scoped prefix exposures | Scoped hold exposures |
| --- | ---: | ---: | ---: |
| Korean | 540 | 0 | 0 |
| English | 540 | 0 | 0 |
| Japanese | 540 | 180 | 180 |
| Simplified Chinese | 540 | 73 | 9 |

The 189 residual exposures represent 21 distinct invalid cases across nine modes. All 20 Chinese insertions for Japanese targets passed because the Japanese rule allows Han. In the reverse direction one inline Japanese expression, `在庫一覧`, passed without kana. This is a property of the fixture choices and the limited script rule.

### Interruptions

The cancellation schedule reached an invalid span in 112 of 512 evaluation cases. Eager showed 112, scoped prefix showed 20 and both hold policies showed zero. Both hold policies withheld all pre-completion text. All ignored a late completion after cancellation.

## What the numbers leave open

These counts do not estimate Codex error rates, actual screen duration, or end-to-end detector quality. Scoped policies assume trusted literal boundaries. Future trials should perturb that metadata, include many more scripts and separate useful abbreviations from unwanted prose. They also need human judgments of shared-character cases before a deployable policy is selected.

## Reproduce

Use Python 3.11+ with the standard library. Run from the repository root.

```sh
python -m lab.corpus --check
python -m lab.benchmark --check
python -m unittest discover -s tests -v
python -m lab.dashboard phase2.html
```

Omit `--check` on the first two commands to regenerate their respective files. The last command creates a local Korean-language explorer with 512 evaluation cases and all ten schedules. Review judgments can be downloaded as JSON without changing the labels. The dashboard counts transient lengths from the actual simulated frames. The tests include a second complete-item implementation using Unicode character names.

[Overview](../README.md) · [Research plan](research-plan.md)
