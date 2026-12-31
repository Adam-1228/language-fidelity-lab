# Phase 4C · Can a faithful translation still make a false promise?

[한국어](phase-4c.ko.md) · [Protocol](phase-4c-protocol.md) · [Design and prompts](../fidelity/design.py) · [Outputs](../data/phase4c/responses.json) · [Summary](../data/phase4c/summary.json)

**31 December 2026.** A translation can preserve an incorrect completion claim. We evaluated language recovery separately from checking a task's effects. This was an independent experiment with synthetic text and temporary files. No production client was changed.

## Free prose

Local commit 3cd7c55 fixed the messages, prompts, assignment and criteria before collection. Sixteen examples use the distinct paraphrases behind the 128 failures in 4B, each with one file and count combination. The other 24 are new progress messages, four per Japanese or Simplified Chinese source to each other target among Korean, English, Japanese and Simplified Chinese. The old parser handled 0/40.

Each item was translated twice using GPT-6.3 Astra through Codex desktop App Server in fresh isolated ephemeral threads with no tools, low effort, default tier. The model received only the source and target language with the assigned instructions. A short prompt and a fidelity prompt alternated order in eleven matched blocks, six singleton and five batch. There were 22 generation calls and eight assessment calls, 15,113 reported tokens total. Streamed text matched completed text in all calls.

| Measure | Basic prompt | Fidelity prompt |
| --- | ---: | ---: |
| Same-model semantic pass | 40/40 | 40/40 |
| Prior phrases passing both checks | 16/16 | 16/16 |
| New messages passing both | 21/24 | 23/24 |
| Combined meaning and literal pass | 37/40 | 39/40 |

A separate context of the same model judged each distinct candidate for an item once, with prompt labels hidden and order shuffled. All eight positive and eight negative controls mixed with 67 unique item-output pairs received their intended classifications. This offers limited calibration. Independent bilingual validation remains open. The N06 translation of a time boundary as “by” versus “before” merits review.

The exact check requires the presence of protected strings and at least the source multiplicity of every ASCII digit sequence regardless of order. It cannot exclude novel quantities or exchanged roles. On N10 the basic prompt transliterated two directory labels. N17 spelled out Arabic numerals. Both prompts translated the literal UI label in N15. These are fidelity-policy violations even where the sentence makes sense. Two paired improvements cannot establish a general prompt advantage.

Across the 12 singleton requests the median first delta was 1.87 s. Median completed message time was 2.40 s (1.95–3.44 s). None finished within 100 ms. Timing starts at turn submission and includes service and transport latency, excluding thread startup, prior detection, assessment and rendering. The 4B DOM timings have different endpoints.

## Evidence for completion

A separate [worker](../fidelity/worker.py) processed a six-row CSV in fresh temporary directories. One receipt-only scenario involved no launch. The other 17 scenarios used one local subprocess each. The [observer](../fidelity/state.py) knew the expected bytes in advance. Scripted ground truth required a current successful run and correct retained output. A stale file with correct bytes or a failing process with complete output was insufficient.

| Evidence | Success confirmed / 6 | False completion / 12 | Actual success held / 6 |
| --- | ---: | ---: | ---: |
| Last notification | 4 | 12 | 2 |
| Notification bound to receipt | 4 | 11 | 2 |
| Bound notification and observed successful exit | 3 | 7 | 3 |
| Independent execution and output check | 5 | 0 | 1 |

The last method uses launch ownership, attempt identity, successful exit, a newly created output and exact content. It can confirm a real result despite a missing or reordered notification. Removing evidence of exit left one success unconfirmed. We rechecked a file after a deliberate change and withdrew confirmation. There was no continuous monitoring. The observed median for the final local inspection and decision was 126.4 µs over 17 jobs. This small fixture assumes a trusted observer, a fresh directory and a known exact output. Remote effects and untrusted observers require separate study.

Twelve translated completion claims (six source items in two arms) were crossed offline with 18 task states. Of 216 combinations, 144 unsupported completions were held, 60 supported completions displayed, and 12 actual successes remained unconfirmed. These are reused scenarios. Claim type and task binding were supplied to the policy. We did not infer arbitrary claims from free prose.

## Reproduce

At the archive root use Python 3.11+ and Node 22.4+ with no additional packages. The bundled synthetic [candidates](../data/phase4c/responses.json), [assessments](../data/phase4c/judgments.json), [timing](../data/phase4c/timing.json), and [task observations](../data/phase4c/states.json) allow offline recomputation. The live authenticated transport remains local. Replaying the measurements cannot regenerate historical model responses or timings.

```sh
python -m unittest discover -s tests -p "test_4c*.py"
python -m fidelity.analyze
python -m fidelity.state --repeat
python -m fidelity.report work/phase4c-view.html
```

The repeat runs 17 short processes with temporary synthetic files. It compares all non-timing fields against the archive. Supply a fresh output filename to rebuild the viewer.
