# Language Fidelity Lab

**Can a multilingual agent keep its progress updates in the language the reader chose?**

[한국어 연구 개요](docs/overview.ko.md) · [Phase 1 results](docs/phase-1.md) · [Research plan](docs/research-plan.md) · [Official Codex repository](https://github.com/openai/codex) · [Feature request #71863](https://github.com/openai/codex/issues/71863)

An independent study of language consistency during long-running AI tasks. A reader might ask an agent to consult Japanese documentation, quote an English error and write a report in English while discussing its work in Korean. We want to preserve all four choices.

## The observation

Two progress updates in a Korean conversation appeared entirely in Chinese. Each was followed by a Korean restatement without a new user request. A reader checking just the last message would have missed both incidents.

| Phase 1 evidence | Result | Interpretation |
| --- | --- | --- |
| One selected window of 230 progress messages | 2 full switches and 3 ambiguous fragments | A case description with a deliberately selected endpoint |
| Time to the next Korean message | 1.37 s and 1.61 s | Gaps in recorded timestamps |
| Four synthetic messages across 60 delivery schedules | 21 transient exposures missed by a final-screen check | A test of display timing with fixed labels |

[Read the case report](docs/phase-1.md) for denominators, the token bands and the limits of this observation. The data do not establish that longer conversations or context compaction cause language switches.

## Reproduce the public checks

Use Python 3.11 or newer from the repository root. The checks use the standard library and run offline.

```sh
python -m unittest discover -s tests -v
python -m lab.report --check
python -m lab.replay
```

- [Aggregate counts](data/phase1.json) and [reviewed positions](data/review.json) contain the published measurements. Run `python -m lab.report` to rebuild the Markdown report from those counts and the replay.
- [Synthetic replay](lab/replay.py) shows how a correct final state can conceal an earlier language switch. It includes a valid filename containing Han characters.
- [Local audit](lab/audit.py) is a retrospective check for this case. It reads one explicitly provided JSONL stream and checks human annotations against the recorded sequence. The source conversation is private. Public readers can verify the calculations and exercise the parser on [test fixtures](tests/test_audit.py). Independent verification of the original text requires access to the private source.

For a separate Korean-language case, review your own data locally, supply a matching annotation file and use an even-length window. The included script checks for Han candidates in Korean prose and intentionally rejects mismatched labels. Its assumptions are specific to this case.

```sh
python -m lab.audit --source /path/to/private/session.jsonl --review /path/to/private/review.json
```

Keep real transcripts, screenshots, account details and raw tool output out of commits and public issues. Use synthetic examples when reporting a new failure.

## What comes next

The [six-stage protocol](docs/research-plan.md) separates initial generation quality, display behavior and regression monitoring. The next step is an independently labeled streaming benchmark. Controlled Codex trials and open-weight interventions remain prospective.

This project is independent of OpenAI. The [Codex App Server documentation](https://learn.chatgpt.com/docs/app-server) describes an interface for future experiments. The replay here is a small simulation.
