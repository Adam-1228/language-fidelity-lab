# Phase 4E · Selective display, verified status and direct semantic review

[Protocol](phase-4e-protocol.md) · [Korean report](phase-4e.ko.md) · [Aggregate results](../data/phase4e/summary.json)

Commit `a89fbf9` fixed the protocol, inputs, implementations and 24 content digests before measurement. The three experiments answer distinct questions. The only private data were the existing local 4D regression pairs.

## Preserving necessary text

Each of 32 new Korean messages had one non-Latin and one English intrusion in separate trials. We inspected every code point prefix and the terminal view. Exact restoration requires no transient injected letter and a final string identical to the clean counterpart, including whitespace.

| Arm | Clean intact | No injected letters | All clean characters retained | Exact restoration |
| --- | ---: | ---: | ---: | ---: |
| 4D baseline | 12/32 | 55/64 | 7/64 | 2/64 |
| Selective, no span data | 16/32 | 58/64 | 27/64 | 23/64 |
| Selective, trusted spans | 28/32 | 57/64 | 51/64 | 42/64 |

The last arm preserved all 12 tagged clean messages. Missing metadata hurt Kubernetes, Dark Mode, VS Code and Build42. Exact restoration was 25/32 for non-Latin intrusions and 17/32 for English ones. All seven letter leaks involved API or OK. Compared with the unbound arm, metadata improved exact restoration but one more intrusion leaked letters. In a separate post hoc inspection, four Thai injections left combining marks. With every injected code point counted, 53/64 had no visible residue. No change was made to the primary scores.

On 16 earlier matched real cases, unbound local replay exposed no Han, rolled back no prefix, kept the Hangul sequence in all four mixed cases and passed 13/16 Korean follow-ups unchanged. Fifteen terminal views had some non-whitespace content. Punctuation and digits alone would qualify. This measures neither semantic preservation nor product behavior. Private text never entered translation or external review.

## Verified Korean status

The local supervisor checked job and attempt identity, process evidence and fresh expected output in temporary directories. Chrome received verified state through a separate trusted channel. The text channel could give absent, stale or inaccurate notices. Six shuffled passes over 18 modes yielded 108 main trials and 102 worker starts, including six no-start cases. Four additional delay controls were excluded from the primary results.

| Clock | p50 ms | p95 ms | Max ms | Correct and ≤100 ms |
| --- | ---: | ---: | ---: | ---: |
| Start of verification to browser acknowledgment | 16.103 | 35.685 | 37.417 | 108/108 |
| Browser receipt to second frame | 13.100 | 32.400 | 33.300 | 108/108 |
| Immediately before worker launch to acknowledgment | 65.620 | 98.626 | 164.919 | 105/108 |

All 18 true completions were recognized, with no false completion among 90 other trials. Six were in progress with a live checkpoint, six canceled, 12 failed, six never started and 60 returned unknown. The browser ignored 432 deliberately mismatched, stale or duplicate packets. All four delay controls exceeded 100 ms. The main clock uses one monotonic source, includes loopback transport and waits for two consecutive visible layout checks. It excludes the wait for evidence. This headless Chrome test cannot measure panel scanout, perception, deployment in Codex or remote latency.

## Direct comparison

We paired 16 new messages, eight Chinese and eight Japanese, with direct local [NLLB-200](https://huggingface.co/facebook/nllb-200-distilled-600M) output and a Korean rendering of separately supplied structured facts. The comparison is conditional on access to those facts. No reverse translations were generated.

After an independent review agent could not start, the same blinded protocol ran through the 4C desktop transport. Four ephemeral, tool-free GPT-6.3 Astra contexts received only randomly numbered synthetic pairs. No context saw both renderings of any source. The evaluator saw neither generation labels nor expected verdicts. It passed 12/12 controls, detecting all eight altered meanings. Its judgments are model assessments, with no independent human reference panel. See [prompt and decisions](../data/phase4e/review.json).

| Arm | Meaning | Exact literal multiset | Both | Chinese | Japanese |
| --- | ---: | ---: | ---: | ---: | ---: |
| Direct translation | 3/16 | 8/16 | 3/16 | 3/8 | 0/8 |
| Structured rendering | 15/16 | 16/16 | 15/16 | 7/8 | 8/8 |

Structured M01 retained 8 and 17 but lost the recent timing and ordered position of the eighth record. Direct M07 lost the one-retry limit. The sample is small. Do not infer a general language ranking. Forward translation took 1.912 s at p50. Short status delivery and full meaning preservation were not measured as one 100 ms operation.

## Verification

Use Python 3.11+ and Node.js 24 in the repository or the extracted verification bundle. No external packages or private source records are needed for these checks.

```sh
python -B -m selective.check
python -B -m unittest discover -s tests -p "test_phase4e*.py" -v
node --test tests/test_phase4e.mjs
```

These commands replay synthetic text boundaries, verify frozen hashes, check structured outputs, reconstruct the blind assignments and recalculate clocks, control accuracy and scores. They do not repeat the live browser measurements, translation, model review or private regression. Fresh runs require separate output paths. The original Windows run used Chrome 159.0.8154.113, Python 3.13.13, Node 24.14.0 and the existing 4D CPU model. Model weights, original transcripts and private linkage are excluded.
