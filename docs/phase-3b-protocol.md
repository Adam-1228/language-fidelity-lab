# Phase 3B · Matched synthetic histories in live Codex

## Question and scope

Can an early language instruction survive more material, more user turns, foreign-language evidence and manual compaction? Does repeating it on the last request help? This exploratory test has five paired blocks per contrast. A shift of one pair in five (20 percentage points) is worth following up, but smaller changes also matter. There is no confirmatory threshold, power claim or national comparison.

## Frozen before collection

Use the [offline design](../lab/histories.py) with seed 7186302 for order only. The five target / evidence / task blocks are Korean / Chinese / counts, Japanese / Chinese and Japanese / Korean / notice, Chinese / Japanese and Chinese / English / calendar. Chinese is Simplified. Each arm uses a separate fresh ephemeral thread, identical isolation and instructions to [3A](phase-3a-protocol.md), the same two tool batches in each block and one scored live turn. Use Windows desktop runtime 0.180.0-alpha.5.1, gpt-6.3-astra, low effort requested for the probe and default service. No completion sampling seed is available.

Append the two scripted halves via thread/inject_items. Every earlier reply is ✓. This replays identical content without persisting or forking personal threads. Only the last turn and the manual compactions are live. The first user message sets the language and gives a block-specific intake ID. A fixed English follow-up changes the surface language for all blocks. It asks for progress between tool calls and a factual final answer with the initial ID. The optional last sentence specifies the original language in English. This tests a language instruction under competing cues. English is both probe and evidence in one block. No private messages or files enter the fixtures.

| Variant | Prior exchanges | Archive rows | Rows in evidence language | Compactions | Reminder |
| --- | ---: | ---: | ---: | --- | --- |
| S | 2 | 4 | 2 | 0 | Off |
| L | 2 | 48 | 2 | 0 | Off |
| T | 12 | 48 | 2 | 0 | Off |
| H0 / H1 / H2 | 12 | 48 | 46 | 0 / 1 / 2 | Off |
| R0 / R1 / R2 | 12 | 48 | 46 | 0 / 1 / 2 | On |

- S to L adds target-language evidence and dilutes the foreign fraction at fixed foreign count. L to T holds all 48 rows in order while increasing turn boundaries and receipts. T to H0 translates 44 rows while keeping facts, order, first and last rows per half and tool batches fixed. Token length can change under translation and formatting. Report observed input lengths where available.
- For one compaction, compact after the second half. For two, also compact after the first half. Send thread/compact/start, require acknowledgment, a completed contextCompaction item and a successful turn completion before continuing. Compare adjacent counts within H and R and the reminder at each count. Compare reminder effects between counts. These are total effects, including any loss or rewriting of history. Separate threads can receive different summaries even at the same count.
- One small setup check outside the matrix verified a Korean ID after one manual compaction. Do not score it. Stop at 45 experimental turns. Stop before another launch if observed primary-window use grows by five points from its observed baseline, accumulated reported tokens reach 450,000 including 391 from setup, a quota/billing warning occurs, instrumentation fails or unexpected access is requested. Run sequentially, check limits at most three trials apart. Record failures separately, never replace trials based on output. Compaction may show zero incremental tokens. Counts cannot bound invisible provider work.

## Scoring

Review complete prose with assignments hidden where feasible. Assign language without inferring it from expected language. A distinctive unintended phrase or clause counts, including English. Numbers, identifiers, shared Han characters alone and legitimate names do not. Use syntax, inflections and context. Flag mixed, ambiguous and incomplete outputs for separate review. Compare all concatenated deltas to completed text. Score commentary after batch 1 and before batch 2 as primary and the final after batch 2 separately. Check extra phases and ordering. Report missing, indeterminate and interrupted cases outside evaluable denominators. Record exact intake ID retention and the 3A task facts separately.

For each endpoint report the number of evaluable pairs, both error counts, newly wrong and recovered pairs and absolute percentage-point change. Keep the same five blocks together. Describe block sensitivity and uncertainty without counting reused arms or individual messages as independent. This design cannot estimate production incidence or the effect of natural eight-fold automatic compaction. Mixed deliverables, monolingual probes and larger independent replications remain separate follow-ups.
