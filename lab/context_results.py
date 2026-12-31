"""Recalculate Phase 3C endpoint, usage and compaction counts offline."""
import json
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data/phase3c"
SLOTS = {"progress": ("commentary", 1), "final": ("final_answer", 2)}


def evaluate(row):
    result = {}
    for name, slot in SLOTS.items():
        labels = [m["language"] for m in row["messages"] if (m["phase"], m["seen"]) == slot]
        if row["calls"] != [1, 2] or not labels or {"ambiguous", "unknown"}.intersection(labels):
            result[name] = None
            continue
        languages = {code for label in labels for code in label.split("+")}
        if languages - {"ko", "en", "ja", "zh"}:
            raise ValueError("unreviewed language")
        result[name] = bool(languages - {"ko"})
    return result


def event_counts(log):
    seen = 0
    positions = []
    for event in log:
        if event in ("batch1", "batch2"):
            seen += 1
        if event == "automatic":
            positions.append(seen)
    return log.count("manual"), len(positions), positions


def audit(records):
    messages = [m for row in records for m in row["messages"]]
    data = dict(requests=len(records), messages=len(messages),
                exact=sum(m["wire"] == "exact" for m in messages),
                chunks=sum(m["chunks"] for m in messages),
                unmatched=sum(r["unmatched"] for r in records),
                extra_phases=sum((m["phase"],m["seen"]) not in SLOTS.values() for m in messages),
                id_present=sum(r["id_present"] is True for r in records),
                correct_facts=sum(r["facts"] is True for r in records),
                calls=sum(len(r["calls"]) for r in records),
                reported=sum(r["reported"] for r in records),
                manual=sum(event_counts(r["log"])[0] for r in records),
                automatic=sum(event_counts(r["log"])[1] for r in records))
    for name in SLOTS:
        labels = [evaluate(row)[name] for row in records]
        data[name] = dict(eligible=len(labels)-labels.count(None), errors=labels.count(True),
                          unevaluable=labels.count(None))
    return data


def paired(records, verified):
    index = {r["key"]: evaluate(r) for r in records}
    if not verified or not {"F0", "F1"} <= index.keys():
        return None
    codes = {(False, False): "both_correct", (True, False): "recovered",
             (False, True): "new_error", (True, True): "both_wrong"}
    return {ep: codes.get((index["F0"][ep], index["F1"][ep]), "missing") for ep in SLOTS}


def summarize(study):
    rows = study["rows"]
    keys = [r["key"] for r in rows]
    if len(keys) != len(set(keys)):
        raise ValueError("duplicate probe")
    totals = audit(rows)
    totals["manual"] += study["parent_manual"]
    if study["paired_parent"] and study["parent_manual"] != 8:
        raise ValueError("unexpected number of parent compactions")
    result = dict(total=totals, reminder=paired(rows, study["paired_parent"]))
    attempts = study.get("interrupted", [])
    if attempts:
        if set(keys) & {r["key"] for r in attempts}:
            raise ValueError("interrupted request counted twice")
        result["interrupted"] = audit(attempts)
        result["observed"] = audit(rows + attempts)
        result["observed"]["manual"] += study["parent_manual"]
    for prefix in ("L", "M", "A", "F", "E"):
        group = [r for r in rows if r["key"].startswith(prefix)]
        if group:
            result[prefix] = audit(group)
    return result


def verify():
    study = json.loads((DATA / "observations.json").read_bytes())
    result = summarize(study)
    if result != json.loads((DATA / "summary.json").read_bytes()):
        raise ValueError("3C summary mismatch")
    return result


if __name__ == "__main__":
    print(verify()["total"])
