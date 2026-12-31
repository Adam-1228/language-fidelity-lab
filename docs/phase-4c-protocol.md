# 4C · Free prose and the truth of a status

Can a model recover the intended message in a requested language using only text? Separately, can a client avoid certifying an action that never succeeded? Freeze the fixtures, prompt arms, scoring criteria and policies before live generation. No change to the actual Codex client or external publication.

## Free text

Use one example of each of 16 distinct out-of-grammar phrases from [4B](phase-4b.md), plus 24 new natural progress messages in Japanese and Simplified Chinese. Each of six source → other target directions (Korean, English, Japanese or Simplified Chinese) has four new messages. Include numbers, unaltered literals, qualifications, conditions, time order, uncertainty, permissions, cancellations and negation. Include one checkable completion claim in each direction. Labels and expected facts never reach the translator. Test the frozen 4B parser as a control.

Compare a short translation prompt with an explicit fidelity prompt on the same cases. No retries for quality. Keep six matched singleton requests (one per direction) separate from five matched batches of 6 or 8 items. Alternate prompt order within each block. Use fresh temporary isolated read-only Codex desktop App Server threads with no tools, no prior context, low effort, GPT-6.3 Astra and default tier. Store only synthetic inputs, measured outputs and timing/usage summaries. Limit generation and assessment to 30 turns, 100,000 reported tokens and at most five percentage points of additional observed primary usage at turn checks. Stop on unexpected tools, account warning or repeated failure. No purchased credits. Use real time to first delta and complete reply in singleton runs. A batch duration is never a per-message latency. Reuse the 100 ms target as a benchmark for whole-message availability. No physical-screen claim.

A separate fresh context of the same model will assess each distinct candidate without its arm label. Mix 16 authored quality controls (eight valid and eight flawed) into 8 shuffled batches. Identical outputs for one item receive the same decision. Reject changed meaning, polarity, uncertainty, tense, quantities, object, requested language, permission or relevant omissions. Independently verify verbatim protected tokens and digits. Report literal-policy failures separately from semantic judgments and manually inspect disagreements. No independent native-speaker validation. Do not treat these data as production prevalence or inference about general model rankings.

## Work state

Run a local worker over synthetic input in fresh temporary directories. Record process result, ordered observations and independently inspected output content. Include true success, receipt alone, partial output, nonzero exits, interrupted work, zero exit with missing, incomplete or wrong output and a stale artifact. No system or account changes. Compare trusting a status, binding it to a receipt, checking the process and independently verifying the resulting content. Check late, duplicated and out-of-order notifications, changed attempt identifiers, and subsequent invalidation. Separate false confirmations from truthful completions withheld. Count both time-to-proof and unavailable evidence. No action should be retried to repair prose.

Separately pair translated completion claims with real positive and negative outcomes under the same apparent status. Ask whether a truthful rendering can convey a false state. The client must not turn an unsupported completion into a claim of failure. Preserve access to the original separately. This is an experimental local channel with an assumed trusted observer, not a production authenticity guarantee.

[Plan](research-plan.md)
