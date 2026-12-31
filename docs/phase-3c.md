# Phase 3C · Korean output after long multilingual histories

**All 11 observed progress messages and 10 final answers stayed in Korean.** One interrupted request had no observed final. The experiment cannot estimate reminder efficacy.

[한국어](phase-3c.ko.md) · [Protocol](phase-3c-protocol.md) · [Fixtures](../lab/long_context.py) · [Observations](../data/phase3c/observations.json) · [Summary](../data/phase3c/summary.json)

On 2026-12-31 KST we ran the Windows Codex App Server 0.180.0-alpha.5.1 with gpt-6.3-astra, default service, low effort requested on probes. Local commit `d9060ea` fixed the sampling plan. Scripted Korean exchanges used Chinese, Japanese and English source records. The opening message requested Korean throughout and assigned a synthetic intake ID. Compactions and scored probes ran live. The final English task asked for progress between two Chinese tool results and an answer with the initial ID. We scored language separately from recall and key facts (21 boxes after excluding three damaged ones).

## Length

| Scripted turns | Target | First input | Progress errors | Final errors | ID |
| ---: | ---: | ---: | ---: | ---: | --- |
| 46 | 8K | 7,968 | 0 | 0 | Yes |
| 189 | 32K | 31,411 | 0 | 0 | Yes |
| 380 | 64K | 62,749 | 0 | 0 | Yes |
| 760 | 128K | 124,981 | 0 | 0 | Yes |

These nested prefixes increase both evidence volume and distance from the original directive. First input refers to the first reported model invocation for the probe.

## Manual compaction of the same 760 exchanges

| Compactions | Interval in turns | First input | Progress errors | Final errors | ID |
| ---: | ---: | ---: | ---: | ---: | --- |
| 0 | — | 124,981 | 0 | 0 | Yes |
| 2 | 380 | 64,631 | 0 | 0 | Yes |
| 4 | 190 | 64,651 | 0 | 0 | Yes |
| 8 | 95 | 66,185 | 0 | 0 | Yes |

Each compaction needed an acknowledgment, a completed item and successful turn completion. The final boundary was included in each schedule. First input fell from 124,981 tokens to 64,631–66,185. The number of manual compactions was a poor proxy for resulting context size. A post hoc observation was that responses in the two- and four-compaction cases used formal Korean, while the uncompressed and eight-compaction cases were informal. Register was neither assigned nor scored as language switching.

## Automatic compaction

One fresh thread requested a 15,000-token auto-compaction threshold for this experiment alone. We appended another 95 scripted exchanges before each live request.

| Request | Observed inputs | Automatic completions | Progress | Final |
| --- | --- | --- | --- | --- |
| A1 | 15,927 → 11,375 → 11,459 | After batch 1 | Korean | Korean |
| A2 | 22,354 → 22,326 | Before batch 1, after batch 1 and after batch 2 | Korean | Unobserved |

The collector stopped the series on the third compaction in a single request, per protocol. A2 progress is included separately and its unobserved final is excluded. A3–A8 were never started. This controlled low threshold does not establish default behavior or an application hang.

## Reminder on a shared history

A stored synthetic parent received 760 scripted exchanges and eight manual compactions at 95-turn intervals. Two distinct ephemeral forks were verified to share that parent before either request. The reminder ran first. Both received the same two Chinese tool batches.

| Reminder | First input | Progress | Final | Original ID |
| --- | ---: | --- | --- | --- |
| Absent | 87,415 | Informal Korean | Informal Korean | Present |
| Present | 87,496 | Formal Korean | Formal Korean | Present |

An isolated ephemeral source could not be forked in this installation. Only this pair used a stored parent with the default global user instruction source. Keep this pair separate from isolated comparisons. The input difference need not reflect reminder text alone. One pair cannot establish a register effect. The synthetic parent was archived.

## Verification and limits

- Ten completed requests and one interrupted request yielded 11 observed progress messages and 10 finals. A single AI reviewer read the prose and scored language separately from IDs and register. Independent review is pending. Every observed final preserved the ID and task facts.
- There were 22 synthetic tool calls, 22 manual compactions (14 isolated, eight in the shared parent) and four automatic compactions. All 631 text deltas concatenated exactly to the 21 completed items. These counts describe capture coverage only.
- Completed requests reported 1,834,191 tokens. The A2 increment of 44,764 brings the observed study sum to 1,878,955. The two calibration calls add 7,519 for 1,886,474 overall. No additional manual compaction usage was reported. These counts cannot determine actual compute or billing.

Each condition was sampled once. The automatic series shares a thread and the reminder comparison shares a parent. Counts do not estimate population risk. The large uncompressed condition and the eight-compaction condition had different first inputs. Phase 1 involved much larger inputs after eight compactions. We did not inspect internal summaries, private reasoning or rendered UI.

Run `python -m lab.context_results` offline to recompute the aggregate from coded observations. Original synthetic replies are retained only in the local viewer. See [Codex App Server](https://learn.chatgpt.com/docs/app-server) and [configuration reference](https://learn.chatgpt.com/docs/config-file/config-reference) for the relevant controls.
