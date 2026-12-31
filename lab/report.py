"""Rebuild the public case report from the disclosed aggregate only."""

import argparse
import json
from pathlib import Path

from lab.replay import replay

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "phase1.json"
REPORT = ROOT / "docs" / "phase-1.md"
FIELDS = ("messages", "switches", "ambiguous")


def validate(data):
    partitions = ("halves", "preceding_input", "compaction_groups")
    totals = []
    for name in partitions:
        rows = data[name].values()
        for row in rows:
            if any(type(row[k]) is not int or row[k] < 0 for k in FIELDS):
                raise ValueError("Invalid count")
            if row["switches"] + row["ambiguous"] > row["messages"]:
                raise ValueError("Categories exceed sample size")
        totals.append(tuple(sum(row[k] for row in rows) for k in FIELDS))
    if len(set(totals)) != 1 or not totals[0][0]:
        raise ValueError("Partitions disagree")
    before = data["compaction_groups"]["before_last"]
    high = data["preceding_input"]["ge_200k"]
    subset = data["high_before_last"]
    if any(not 0 <= subset[k] <= min(before[k], high[k]) for k in FIELDS):
        raise ValueError("Invalid intersection")
    if len(data["restatement_gaps_cs"]) != totals[0][1]:
        raise ValueError("Check reviewed correction pairs for this case")
    return totals[0]


def build(data):
    n, switches, ambiguous = validate(data)
    h, p, c = (data[key] for key in ("halves", "preceding_input", "compaction_groups"))
    high = data["high_before_last"]
    gaps = " and ".join(f"{cs / 100:.2f} s" for cs in data["restatement_gaps_cs"])
    rows = [
        ("First half", h["first"]), ("Second half", h["second"]),
        ("Prior input below 200k", p["lt_200k"]),
        ("Prior input at least 200k", p["ge_200k"]),
        ("Prior input unknown", p["unknown"]),
        ("Before the last compaction", c["before_last"]),
        ("After the last compaction", c["after_last"]),
    ]
    table = "\n".join(
        f"| {name} | {r['messages']} | {r['switches']} | {r['ambiguous']} |"
        for name, r in rows
    )
    sim = replay()
    return f"""# Phase 1 · When a correction comes too late

In one Korean-language Codex desktop conversation using GPT-6.3 Astra, **{switches} of {n}** recorded progress messages switched entirely to Chinese ({switches/n:.2%} of this window). Both were seen on screen and followed immediately by Korean restatements. The gaps between message records were **{gaps}**. Screen exposure duration was not measured.

## What we counted

We stopped at the second correction. Each assistant message marked `commentary` counts once, including corrections. User messages, final answers, tool output and duplicate event notifications are excluded. The two complete switches were reviewed against the visible conversation. A separate screen for Han characters flagged {ambiguous} short spans in otherwise Korean updates. They remain ambiguous because script alone cannot identify the intended language.

| Partition of this window | Updates | Full switches | Ambiguous fragments |
| --- | ---: | ---: | ---: |
{table}

The rows show three ways to group the same updates. Add only within a partition. The token band uses the latest preceding recorded input count. Missing or zero counts are unknown. This is a proxy for context size, even when a previous usage record crosses a compaction boundary.

The window contains {data['compactions']} compaction records. Both switches occurred after the last one. Among the {high['messages']} earlier updates preceded by at least 200k input tokens, {high['switches']} switched in full. The two observed switches fell in different token bands.

## What the observation supports

The two corrections demonstrate why a check of only the final visible message can miss a language problem. The sample was selected because an incident occurred. Its endpoint and grouping were chosen after observing the events. One thread supplies no independent replication, and tool mix, history and task stage change together. These proportions cannot establish a causal effect, a context threshold or a population rate.

## Separate timing check with synthetic messages

[Replay code](../lab/replay.py) uses known labels for two invalid and two valid Korean-target fixtures. Each fixture runs as a single chunk, every possible two-chunk split at Unicode code point boundaries, one code point per chunk, a completion without deltas and a restored item. A Korean correction follows each invalid fixture.

| Observable result | Cases |
| --- | ---: |
| Delivery schedules | {sim['schedules']} |
| Schedules with an invalid message | {sim['invalid']} |
| Wrong text visible with immediate delta rendering | {sim['immediate_exposures']} |
| Exposures missed by checking only the last frame | {sim['final_screen_misses']} |
| Wrong text visible when held for the fixture label | {sim['held_exposures']} |
| Valid messages lost across {sim['valid']} valid schedules | {sim['valid_lost']} |

Both renderers check complete and restored items. Only the immediate renderer shows raw deltas. The filename control contains Han characters that must survive verbatim. Fixtures with more characters have more schedules. The counts measure display timing under a fixed lookup table. They say nothing about the accuracy of a real detector or the behavior of the desktop renderer.

## Evidence and next test

The [public aggregate](../data/phase1.json) and [ordinal review](../data/review.json) allow independent arithmetic checks. The source conversation stays private. The [earlier public observation](https://github.com/openai/codex/issues/71863#issuecomment-8242355177) records the original case. The [prospective protocol](research-plan.md) describes how to vary compaction and language reminders independently.

[Project overview](../README.md) · [한국어 안내](overview.ko.md)
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    report = build(json.loads(DATA.read_text(encoding="utf-8")))
    if args.check:
        if REPORT.read_text(encoding="utf-8") != report:
            raise SystemExit("Report differs from the aggregate")
        print("Report matches the aggregate and synthetic replay.")
    else:
        REPORT.write_text(report, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
