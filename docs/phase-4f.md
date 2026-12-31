# Phase 4F · How much survives selective filtering?

[한국어 보고서](phase-4f.ko.md) · [Frozen protocol](phase-4f-protocol.md) · [Additional position check](phase-4f-supplement.md) · [Results](../data/phase4f/summary.json) · [Position results](../data/phase4f/positions.json)

The primary protocol and 19 files were fixed at 63cde12. Commit d113fdf recorded primary outcomes and specified a secondary sensitivity test. The guard stayed fixed throughout. Inputs are synthetic, including regression items. We did not sample private conversations, modify Codex or time its UI.

## English in Korean

An isolated generation context created 32 frames without seeing the implementation. Each contains a necessary English span and another position for a disruptive insertion. Every code point prefix and flush is scored by original index. Exact repair requires zero inserted code points in any projection and final identity including spaces. Literal location, value, role, message and revision come from a simulated trusted channel. Its availability even after an insertion favors the bound arms. The contextual arm considers Korean neighbors, punctuation and token form. It can defer an English run until its boundary and following context are available.

| Arm | Clean intact | Zero exposure | All original characters kept | Exact repair |
|---|---:|---:|---:|---:|
| 4E unbound | 5/32 | 14/32 | 4/32 | 1/32 |
| 4E bound | 32/32 | 12/32 | 32/32 | 12/32 |
| 4F context alone | 27/32 | 27/32 | 24/32 | 20/32 |
| 4F context and origin | 32/32 | 29/32 | 32/32 | 29/32 |
| 4F bound English only | 32/32 | 30/32 | 32/32 | 30/32 |

Context and origin missed two copied paths and one misplaced HTTP before Korean text about an error. Restricted mode left the path punctuation ./ twice. Switching the proof to a stale revision or a model claim in the same clean bytes left zero Latin letters and five path prefixes in each set of 32. Under a legitimate intent interpretation of those same bytes, zero of 32 stayed intact. The strict arm depends on complete metadata. On the separate 4E regression frames, the contextual bound arm improved intact clean projections from 28/32 to 30/32 and exact repairs from 42/64 to 50/64.

## Marks and other residues

On eight controls crossed with 12 injected strings, both new bound modes exactly repaired 95/96. A variation selector after an emoji remained. The old guard exposed zero inserted letters yet retained marks in 88 trials and zero-width spaces in eight. All three preserved all eight controls. A retained code point counts even if there is no separate glyph.

## Time, action order, retry bounds and conditional negation

Sixteen new Chinese and Japanese messages were paired with structured facts. Two actions, a time offset with tense, a retry count and its exact or upper-bound meaning, a conditional prohibition and the file were separately supplied. A restricted projection of the corresponding Korean rendering after a combined English and mark insertion passed all 16 direct comparisons, literal checks, field checks and zero-exposure checks at the predefined positions. The unchanged local NLLB reference translated the original prose in one pass without supplied facts or additional corruption. Two of 16 passed direct review, eight preserved numeral and identifier multisets, and two passed both. These are different information conditions. This experiment does not infer facts from prose.

One model, GPT-6.3 Astra, reviewed randomized pairs in four isolated sessions with no method labels, answer key or reverse translation. Candidates sharing a source were separated. Twelve controls passed, including all eight altered meanings. No human panel was used. A narrow Korean recognizer distinguished 96 controlled changes, and the renderer refused all 112 missing-field variants.

## Secondary position sweep

At 1,149 boundaries in those same messages, insert OK with an acute combining mark before or after it. Zero injected code points survived across 2,298 variants. Exact output and field checks passed on 2,054. All 218 filename-interior insertions broke the binding, and 26 of 52 insertions before digits consumed a digit in the Latin token. All 2,028 other cases passed. Every message had a vulnerable position. The final field check flagged all 244 mismatches after projection. This secondary check involved no new independent messages or model review. It neither prevented exposure of damaged content nor measured live recovery.

## Offline verification

Use Python 3.13 and Node 24. The bundle includes the frozen guard, synthetic inputs, raw projections, blinded judgments and the recorded translation candidates. These checks need no weights, account or network. They replay both suites and recompute judgments from the saved decisions, without running a new model review.

```sh
python -B -m precision.check
python -B -m unittest discover -s tests -p "test_phase4f*.py" -q
node --test tests/test_phase4f.mjs
```
