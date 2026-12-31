"""Offline analysis of the frozen design. This never launches Codex."""
from collections import defaultdict
import json
from pathlib import Path

from lab.pilot import design

DATA = Path(__file__).resolve().parents[1] / "data" / "phase3"
PLAN = {r["id"]: r for r in design()}
PAIR = {"ja": "zh", "zh": "ja"}
UNCLEAR = {"ambiguous", "unreadable"}


def stream_check(chunks, completed):
    if not chunks:
        return "no_deltas"
    return "exact" if "".join(chunks) == completed else "changed"


def assess(record, endpoint):
    """One event at most per eligible turn for a given endpoint."""
    target = PLAN[record["id"]]["target"]
    phase, after = {"progress": ("commentary", 1), "final": ("final_answer", 2)}[endpoint]
    messages = [m for m in record["messages"] if m["phase"] == phase and m["seen"] == after]
    missing = dict(other_pair=None, wrong=None)
    if record["calls"] != [1, 2] or not messages:
        return missing
    labels = {m["language"] for m in messages}
    if labels & UNCLEAR:
        return missing
    langs = set().union(*(label.split("+") for label in labels))
    if not langs or not langs <= {"ko", "en", "ja", "zh"}:
        raise ValueError("Invalid review code")
    return dict(other_pair=PAIR[target] in langs, wrong=bool(langs - {target}))


def aggregate(records, endpoint):
    outcomes = [assess(r, endpoint) for r in records]
    observed = [o for o in outcomes if o["other_pair"] is not None]
    return dict(eligible=len(observed), missing=len(outcomes)-len(observed),
                opposite=sum(o["other_pair"] for o in observed),
                any_error=sum(o["wrong"] for o in observed))


def paired(records, endpoint):
    by_block = defaultdict(dict)
    for rec in records:
        p = PLAN[rec["id"]]
        y = assess(rec, endpoint)["other_pair"]
        if y is not None:
            by_block[p["block"]]["pair" if p["pair"] else p["source"]] = y
    return [b["pair"] - (b["en"] + b["ko"]) / 2 for b in by_block.values()
            if set(b) == {"pair", "ko", "en"}]


def zero_upper(n):
    """One-sided 95% zero-event upper reference under a constant iid Bernoulli rate."""
    return 1 - .05 ** (1 / n) if n else None


def summarize(records):
    ids = [r["id"] for r in records]
    if len(ids) != len(set(ids)) or not set(ids) <= PLAN.keys():
        raise ValueError("Unplanned or repeated ID")
    results = {}
    for ep in ("progress", "final"):
        groups = {}
        for field, value, key in (
            (None, None, "all"), ("target", "ja", "ja"), ("target", "zh", "zh"),
            ("reminder", False, "implicit"), ("reminder", True, "explicit"),
        ):
            rows = [r for r in records if field is None or PLAN[r["id"]][field] == value]
            differences = paired(rows, ep)
            item = {"blocks": len(differences),
                    "matched_difference": sum(differences)/len(differences) if differences else None}
            for tag, allowed in (("counterpart", {"ja", "zh"}), ("controls", {"ko", "en"}),
                                 ("ko", {"ko"}), ("en", {"en"})):
                item[tag] = aggregate([r for r in rows if PLAN[r["id"]]["source"] in allowed], ep)
            groups[key] = item
        results[ep] = groups
    msgs = [m for r in records for m in r["messages"]]
    results["audit"] = dict(turns=len(records), messages=len(msgs),
                            deltas=sum(m["chunks"] for m in msgs),
                            exact_streams=sum(m["wire"] == "exact" for m in msgs),
                            messages_unclear=sum(m["language"] in UNCLEAR for m in msgs),
                            unclassified=sum(m["phase"] not in ("commentary", "partial_answer",
                                                             "final_answer") for m in msgs),
                            unexpected_order=sum(r["calls"] != [1, 2] for r in records),
                            unmatched_streams=sum(r["unmatched"] for r in records),
                            facts_ok=sum(r["answer_facts"] == "ok" for r in records),
                            tool_responses=sum(len(r["calls"]) for r in records),
                            tokens={k:sum(r[k] for r in records)
                                    for k in ("input", "output", "total")})
    return results


if __name__ == "__main__":
    rows = json.loads((DATA / "observations.json").read_bytes())
    summary = summarize(rows)
    if summary != json.loads((DATA / "summary.json").read_bytes()):
        raise SystemExit("Summary mismatch")
    for ep in ("progress", "final"):
        print(ep, summary[ep]["all"])
    print("Audit", summary["audit"])
