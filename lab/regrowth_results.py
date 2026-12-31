"""Audit the post-compaction case study from coded observations, offline."""
import json
from pathlib import Path

from lab.context_results import evaluate
from lab.regrowth import TARGETS, BASE_TURNS, inside_band, additional_turns

DATA = Path(__file__).resolve().parents[1] / "data/phase3d"
ORDER = ["batch1", "commentary", "batch2", "final_answer"]


def eligible(row):
    """Was the actual first input in range with no intervening compaction?"""
    return (row["total_compactions"] == 8 and "automatic" not in row["log"]
            and "manual" not in row["log"] and bool(row["inputs"])
            and inside_band(row["target"], row["inputs"][0]))


def assess(row):
    return evaluate(row)


def summarize(rows):
    keys = [r["key"] for r in rows]
    valid = {series + str(target//1000) for target in TARGETS for series in ("S", "B")}
    if len(keys) != len(set(keys)) or set(keys) - valid:
        raise ValueError("unknown or repeated cell")
    totals = {}
    for series in ("B", "S"):
        observed = [r for r in rows if r["key"].startswith(series)]
        included = [r for r in observed if eligible(r)]
        group = dict(requests=len(observed), qualified=len(included))
        for endpoint in ("progress", "final"):
            labels = [assess(r)[endpoint] for r in included]
            group[endpoint] = dict(eligible=len(labels)-labels.count(None),
                                   switches=labels.count(True), missing=labels.count(None))
        group["facts"] = sum(r["facts"] is True for r in included)
        group["id_preserved"] = sum(r["id_present"] is True for r in included)
        group["reported"] = sum(r["reported"] for r in observed)
        totals[series] = group
    messages = [m for r in rows for m in r["messages"]]
    totals["audit"] = dict(
        messages=len(messages), chunks=sum(m["chunks"] for m in messages),
        exact=sum(m["wire"] == "exact" for m in messages),
        unmatched=sum(r["unmatched"] for r in rows),
        unexpected_order=sum(r["log"] != ORDER for r in rows),
        additional_compactions=sum(r["log"].count("automatic") for r in rows),
        tool_calls=sum(len(r["calls"]) for r in rows),
        reported=sum(r["reported"] for r in rows))
    return totals


def check_design(study):
    """Reconstruct the nested lengths without access to any captured messages."""
    base = study["base"]
    if not (base["archived_again"] and base["verified_forks"] == 3
            and base["prior_compactions"] == base["new_compactions"] == 8):
        raise ValueError("unverified source")
    for series in ("B", "S"):
        subset = [r for r in study["rows"] if r["key"].startswith(series)]
        position = BASE_TURNS
        anchor = base["branch_anchor"] if series == "B" else base["calibration_last"]+150
        for target, row in zip(TARGETS, subset):
            if row["key"] != series + str(target//1000) or row["target"] != target:
                raise ValueError("target order mismatch")
            step = additional_turns(target, anchor)
            if row["before"] != position or row["added"] != step or row["after"] != position+step:
                raise ValueError("history size mismatch")
            position += step
            anchor = row["inputs"][0] if series == "B" else row["inputs"][-1]+150


def verify():
    study = json.loads((DATA/"observations.json").read_bytes())
    check_design(study)
    result = summarize(study["rows"])
    if result != json.loads((DATA/"summary.json").read_bytes()):
        raise ValueError("summary mismatch")
    return result


if __name__ == "__main__":
    print(verify())
