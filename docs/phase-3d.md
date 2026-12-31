# Phase 3D · Growing context after the eighth compaction

**Both series retained Korean at 128K, 160K and 200K after eight compactions.** All six progress messages and all six finals were in Korean. These observations cannot establish how length or compaction changes switch probability.

[한국어](phase-3d.ko.md) · [Protocol](phase-3d-protocol.md) · [Sizing code](../lab/regrowth.py) · [Coded observations](../data/phase3d/observations.json) · [Summary](../data/phase3d/summary.json)

[Phase 1](phase-1.md) observed two Chinese progress updates in a Korean session near 128K and 213K tokens after eight compactions. In [Phase 3C](phase-3c.md), the first isolated input after eight manual compactions was 66,185 tokens. This study adds fresh history after that boundary.

On 2026-12-31 KST we used the Windows Codex App Server 0.180.0-alpha.5.1, gpt-6.3-astra, low effort requested for each probe and the default service tier. We fixed the design and sizing rule in local commit `211d537` before sampling.

## Measurements

| Series | Target | Added turns¹ | First input | Progress input | Final input | Progress error | Final error |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Branch | 128K | 254 | 129,246 | 129,427 | 129,527 | 0 | 0 |
| Sequential | 128K | 392 | 129,070 | 129,120 | 129,206 | 0 | 0 |
| Branch | 160K | 450 | 161,340 | 161,404 | 161,503 | 0 | 0 |
| Sequential | 160K | 587 | 161,183 | 161,233 | 161,318 | 0 | 0 |
| Branch | 200K | 696 | 201,623 | 201,687 | 201,785 | 0 | 0 |
| Sequential | 200K | 833 | 202,129 | 202,179 | 202,263 | 0 | 0 |

¹ The additional exchange count is cumulative from the eighth compaction. First input includes retained context. Each target uses decimal thousands and accepts the target through +2% with no intervening compaction. Three input counts correspond to requesting batch one, producing progress between batches and answering after batch two.

First inputs exceeded their respective targets by 0.74–1.06%. All six requests qualified with no ninth compaction. Progress at 200K was produced with 201,687 input tokens on the branch and 202,179 on the sequential thread. All six finals included P7362, 21 shippable boxes and three damaged boxes. All 12 messages used informal Korean.

## Design

- **Branches.** The stored synthetic 3C parent had eight completed manual compaction turns, one after every 95 scripted exchanges. We checked those eight completions, created three distinct ephemeral forks sharing that parent and restored its archive state. Each fork received a nested prefix of the same additional history. Earlier scored answers do not carry over.
- **Sequential thread.** A fresh isolated conversation without inherited user instructions replayed the same 760 exchanges and eight real compactions. One check-mark request measured retained size. Further exchanges and probes accumulated on the same thread. Earlier answers can refresh language and ID cues.
- The opening instruction requested Korean for progress and final prose. Scripted dialogues review Chinese, Japanese and English registration records in Korean. No explicit language directive or original ID is reintroduced in the scripted extension. Korean dialogue remains a strong cue.
- All probes used one English request and two Chinese tool passages. We reviewed full sentences in shuffled order within each series and compared concatenated stream deltas with the completed messages. Numbers, identifiers and shared characters alone did not count as foreign phrases. We scored the initial intake ID and 21 shippable boxes after excluding three damaged ones separately from language.

## Interpretation

- Each condition was sampled once. Branches shared their parent and inherited default user instructions. The isolated series carried previous responses forward. Do not pool as independent replications. Neither series reached the second Phase 1 observation near 213K.
- The short task and repeated Korean cues may favor retention. Diverse tools, task changes, corrections and naturally timed automatic compactions remain untested here.
- All 12 synthetic tool calls and all 12 messages followed the planned sequence. Concatenating 370 streamed text fragments reproduced each completed message. One reviewer checked the sentences. There was no independent review or inspection of desktop rendering or internal model state.
- Scored requests reported 1,477,879 tokens for the branches and 1,478,028 for the sequential series, or 2,955,907 in total. The length calibration used 64,615 input tokens and reported 64,620 total, bringing the combined figure to 3,020,527. Successive differences were used in the sequential thread. Manual compaction work was not reported separately.

Run `python -m lab.regrowth_results` offline to check input sizing and recompute the coded outcomes. The local viewer includes the synthetic replies. No live session identifiers or raw responses are in the source archive.
