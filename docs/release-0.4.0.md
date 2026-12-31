# Language Fidelity Lab · v0.4.0

[Research library](https://adam-1228.github.io/language-fidelity-lab/) · [한국어 개요](overview.ko.md) · [Release files](https://github.com/Adam-1228/language-fidelity-lab/releases/tag/v0.4.0)

This is a public snapshot of an independent study of user-facing language consistency. The source archive contains the analysis code, pre-measurement protocols, synthetic evaluation inputs, derived measurements, local browser traces from synthetic experiments and offline viewers.

| Evidence | What readers can inspect | What remains outside the release |
| --- | --- | --- |
| [Phase 1](phase-1.md) and [observational cohort](provenance.md) | Counts, coded incidents, timing summaries and caveats | Messages, screenshots, account activity, task contents, original timing logs and linkage keys |
| [Phase 2](phase-2.md) and [3A](phase-3a.md)–[3D](phase-3d.md) | Synthetic fixtures, experimental designs, coded outcomes, interrupted observations | Live conversations, raw model histories and session IDs |
| [4A](phase-4a.md)–[4C](phase-4c.md) | Injection and recovery code, synthetic examples, state checks | User projects and real tool output |
| [4D](phase-4d.md) | Aggregate and de-identified replay measurements | Natural source text, translation candidates and model weights |
| [4E](phase-4e.md)–[4G](phase-4g.md) | Synthetic direct comparisons, position sweeps, DOM observations, controls and anonymous regression counts | Private inputs, model weights, accounts and raw conversation logs |

The retrospective screen covered 29,590 progress messages. Only three observed incidents have direct screen evidence. Historical message gaps do not measure time on display. The 244 failures used in 4G are variants of 16 synthetic messages. The pre-display prototype depends on valid structured evidence.

## Reproduction

Extract the release archive and run these commands from its root with Python 3.13 and Node.js 24. The checks use the standard libraries and local data.

```sh
python -B -m unittest discover -s tests -q
node --test tests/test*.mjs
python -B -m lab.report --check
python -B -m lab.provenance
python -B -m lab.phase4d_report
python -B -m selective.check
python -B -m precision.check
python -B -m release.check
```

Open [the library](index.html) or any page under `reports/` offline. The Korean interactive viewers for Phases 2 and 4A–4G accompany English Markdown reports. The Phase 3 public viewers display coded observations only.

Local checks replay decisions and compare saved observations. They do not reproduce the underlying private interactions, live model calls, model judgments or original clock readings. The archive includes no model weights and requires no downloads for these checks. Do not run private-source collection scripts as part of verification.

## Version and privacy boundaries

The release is a clean export based on the previous public revision. Identifiers in the original study notes and lock manifests refer to the local experiment history. We did not publish that history. File digests in the 4D–4G manifests cover the retained evaluation code and fixtures. Commit timing and the private input sources are not independently attested by this release. The provenance table retains only grouped case counts, and the account calculation tests use invented inputs. The GitHub release includes checksums for the two curated archives and a standalone 4G summary. GitHub's automatically generated source downloads are separate.

The project is independent of OpenAI. Results from the prototype do not describe a deployed Codex feature or imply a production error rate.
