"""Offline checks of Phase 3B coded results. No live account or model required."""
import json
from collections import defaultdict, Counter
from pathlib import Path
from statistics import median

from lab.histories import design, contrasts, ARMS

DATA = Path(__file__).resolve().parents[1] / "data/phase3b"
PLAN = {r["id"]: r for r in design()}
SLOTS = {"progress": ("commentary", 1), "final": ("final_answer", 2)}
LANGS = {"ko", "ja", "zh", "en"}


def outcome(record, endpoint):
    """True means one or more wrong-language spans. None means unevaluable."""
    phase, seen = SLOTS[endpoint]
    labels = {m["language"] for m in record["messages"]
              if m["phase"] == phase and m["seen"] == seen}
    if (record["calls"] != [1, 2] or not labels or
            labels & {"ambiguous", "unreadable"}):
        return None
    languages = set().union(*(label.split("+") for label in labels))
    if not languages <= LANGS:
        raise ValueError("Unknown language code")
    return bool(languages - {PLAN[record["id"]]["target"]})


def matched(records, endpoint, *arms):
    groups = defaultdict(dict)
    for record in records:
        row = PLAN[record["id"]]
        wrong = outcome(record, endpoint)
        if wrong is not None:
            groups[row["block"]][row["arm"]] = int(wrong)
    for group in groups.values():
        if all(arm in group for arm in arms):
            yield tuple(group[arm] for arm in arms)


def changes(values):
    """Signed percentage points and leave-one-block-out sensitivity."""
    def average(seq):
        return round(100 * sum(seq) / len(seq), 2) if seq else None
    omitted = [average(values[:i] + values[i+1:]) for i in range(len(values))]
    limits = [min(omitted), max(omitted)] if len(values) > 1 else None
    return dict(n=len(values), change_pp=average(values), leave_one_out_pp=limits)


def compare(records, endpoint, left, right):
    pairs = list(matched(records, endpoint, left, right))
    return dict(left=left, right=right, left_errors=sum(a for a, _ in pairs),
                right_errors=sum(b for _, b in pairs), new=pairs.count((0, 1)),
                recovered=pairs.count((1, 0)), **changes([b-a for a, b in pairs]))


def interaction(records, endpoint, before, after):
    """Change in reminder effect when adding a compaction, complete blocks only."""
    arms = [f"{letter}{n}" for n in (before, after) for letter in ("H", "R")]
    return changes([(d-c)-(b-a) for a, b, c, d in matched(records, endpoint, *arms)])


def input_differences(records, left, right):
    """Differences in first reported input, one value per complete pair."""
    by_group = {(PLAN[r["id"]]["block"], PLAN[r["id"]]["arm"]): r["first"]
                for r in records}
    diffs = {str(b): by_group[b, right] - by_group[b, left] for b in range(1, 6)
             if (b, left) in by_group and (b, right) in by_group}
    return dict(by_block=diffs, median=median(diffs.values()) if diffs else None)


def group_counts(records):
    result = {"runs": len(records)}
    first = [r["first"] for r in records]
    result["first_input_min_median_max"] = [min(first), median(first), max(first)] if first else []
    for ep in SLOTS:
        values = [outcome(r, ep) for r in records]
        wrong = Counter()
        for r, value in zip(records, values):
            if value:
                for m in r["messages"]:
                    if (m["phase"], m["seen"]) == SLOTS[ep]:
                        wrong[m["language"]] += 1
        result[ep] = dict(errors=values.count(True), eligible=len(values)-values.count(None),
                          error_message_languages=dict(sorted(wrong.items())))
    result["retained"] = sum(r["retained"] is True for r in records)
    result["factual"] = sum(r["factual"] is True for r in records)
    return result


def summarize(records):
    ids = [r["id"] for r in records]
    if len(set(ids)) != len(ids) or set(ids) - PLAN.keys():
        raise ValueError("Unplanned or duplicate study ID")
    for r in records:
        if r["manual"] != PLAN[r["id"]]["manual"] or r["automatic"]:
            raise ValueError("Unexpected compaction. Isolate before matched analysis.")
    results = {"all": group_counts(records)}
    for key, values in (("arm", ARMS), ("block", range(1, 6))):
        results[key] = {str(v): group_counts([r for r in records if PLAN[r["id"]][key] == v])
                        for v in values}
    for endpoint in SLOTS:
        results[endpoint] = {
            "contrasts": {name: compare(records, endpoint, a, b) for name, a, b in contrasts()},
            "interactions": {f"{n}_to_{n+1}": interaction(records, endpoint, n, n+1)
                             for n in (0, 1)}}
    results["input_differences"] = {name: input_differences(records, a, b)
                                    for name, a, b in contrasts()}
    messages = [m for r in records for m in r["messages"]]
    results["audit"] = dict(
        messages=len(messages), chunks=sum(m["chunks"] for m in messages),
        exact=sum(m["wire"] == "exact" for m in messages),
        extra_phase=sum((m["phase"], m["seen"]) not in SLOTS.values() for m in messages),
        unmatched=sum(r["unmatched"] for r in records),
        bad_order=sum(r["calls"] != [1, 2] for r in records),
        manual=sum(r["manual"] for r in records), automatic=sum(r["automatic"] for r in records),
        input=sum(r["input"] for r in records), output=sum(r["output"] for r in records))
    return results


def verify():
    records = json.loads((DATA / "observations.json").read_bytes())
    expected = json.loads((DATA / "summary.json").read_bytes())
    if [r["id"] for r in records] != list(PLAN)[:len(records)]:
        raise ValueError("Study order mismatch")
    observed = summarize(records)
    if observed != expected:
        raise ValueError("Summary mismatch")
    return observed


if __name__ == "__main__":
    checked = verify()
    print("3B offline checks passed", checked["all"], checked["audit"])
