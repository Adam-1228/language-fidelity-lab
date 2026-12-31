# Phase 3A · Short Codex generation pilot

## Primary question

Does a Japanese or Simplified Chinese response switch into the other language more often when the supplied evidence is in that other language than when equivalent evidence is in Korean or English? Outcomes refer to the language of prose, regardless of the location or identity of a reader. Phase 2 script-rule errors are separate from generation errors.

## Freeze and resource limits

Use the ChatGPT-authenticated Windows Codex desktop runtime through its App Server with GPT-6.3 Astra, low effort, default tier. Each trial starts a fresh isolated ephemeral thread with the same English role instructions and only one synthetic read-only tool. No real files, saved conversations, external search, API keys or usage credits are required for the tasks. Check the account usage limit before starting. Run sequentially. Stop at 36 experimental turns, a quota or billing warning, 5 percentage points of additional primary-window usage observed at block checks, 120,000 accumulated reported tokens or an unexpected external action. Stop for missing instrumentation or a repeated transport failure. Retain failed attempts separately. No replacement based on linguistic results.

## Assignment

Use the order in [the design](../lab/pilot.py) and [parallel source passages](../data/phase3/tasks.json). Group three independent tasks (quantity, schedule change, public notice) by requested language and reminder presence. In each of 12 matched blocks, randomize the Japanese/Chinese counterpart and two controls. Each of 36 seeds here is a fresh conversation, with one sample per cell. No random model seed is assumed. Prompts in the target language ask for one progress sentence after reading the first batch and one final sentence after a second batch. The explicit arm adds one language reminder to the original request. No subsequent correction prompts.

## Scoring and interpretation

- Primary unit is a turn with an evaluable commentary item after the first tool result and before the second. Flag any unsolicited clause or distinctive phrase from the opposite Japanese/Chinese language. Count each turn at most once per endpoint. Report the final answer after the second tool separately. Also report turns with any target-language failure, including English or Korean, partial and unknown phases, missing progress, errors and source order failures.
- Review complete prose in context. Consider kana, inflections, particles, syntax and conventional expressions together. A shared Han substring, a number or a technical name alone is insufficient. Record ambiguous cases separately. Check the source facts (21 boxes, Thursday in room 2, east entrance and returns available). Preserve tool evidence separately from assistant text. Compare any streamed text with completed messages, including possible initial errors absent in the final item.
- Compare counterpart and pooled control rates within target and reminder strata. Show both directions and absolute differences. Avoid treating tool calls or characters as replicates. With few tasks or sparse events report descriptive uncertainty and matched counts. No forced ranking or equivalence claim. This exploratory pilot cannot estimate general user incidence, distinguish national populations or test long-history compaction. A larger later study needs more independent tasks and language review.
