# How the observational cohort was assembled

[한국어](provenance.ko.md) · [Data](../data/provenance.json) · [Register](../data/natural/registry.json)

A retrospective screen covered 29,590 progress messages. The selected cases comprise three screen-confirmed incidents plus sixteen cases with explicit Korean acknowledgments in the transcript. The latter establish what was recorded. Screen visibility for those sixteen is unknown. The review may miss unacknowledged errors.

The table counts **cases** by prior compactions and the most recent same-turn input token count. A prior input was available in every case. The denominator of eligible messages per cell is unknown. The counts cannot establish incidence, a dose response or causation.

| Compactions | <128K | 128K–<160K | 160K–<200K | ≥200K | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0–1 | 0 | 0 | 0 | 0 | 0 |
| 2–7 | 4 | 2 | 1 | 0 | 7 |
| 8–19 | 3 | 0 | 0 | 2 | 5 |
| ≥20 | 2 | 2 | 1 | 2 | 7 |
| Total | 9 | 4 | 2 | 4 | 19 |

The local workload audit separated account totals, day-level peaks, elapsed time and observed input events. It excluded inherited parent records, repeated receipts and cached input double counting. Duration alone cannot establish uninterrupted execution. Profile values, account activity dates, exact usage totals and original messages are withheld. The public table contains only binned research counts.

Run `python -B -m lab.provenance` to check marginals against the public registry. The profile test uses invented values. The underlying private observations cannot be verified from these aggregates.
