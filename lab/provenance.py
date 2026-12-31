"""Aggregate the pre-4D workload audit. No network or private files on verification."""
from bisect import bisect_right
from collections import Counter
from datetime import date
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "provenance.json"


def require(condition):
    if not condition:
        raise ValueError("Provenance check failed")


def distribution(numbers):
    values = sorted(numbers)
    n = len(values)
    if not n:
        return {"n": 0}
    result = {"n": n, "min": values[0], "max": values[-1]}
    for p in (50, 90, 95):
        result[f"p{p}"] = values[(n * p + 99) // 100 - 1]
    return result


def account_summary(raw):
    summary, daily = raw["summary"], raw["dailyUsageBuckets"]
    values = {}
    for row in daily:
        key = date.fromisoformat(row["startDate"])
        require(key not in values and type(row["tokens"]) is int and row["tokens"] >= 0)
        values[key] = row["tokens"]
    require(values and sum(values.values()) == summary["lifetimeTokens"])
    peak = max(values.values())
    require(peak == summary["peakDailyTokens"])
    require(type(summary["longestRunningTurnSec"]) is int and summary["longestRunningTurnSec"] > 0)
    return dict(lifetime=summary["lifetimeTokens"], daily_peak=summary["peakDailyTokens"],
                max_turn_seconds=summary["longestRunningTurnSec"], daily_sum=sum(values.values()),
                buckets=len(values), first=min(values).isoformat(), last=max(values).isoformat(),
                peak_days=sum(n == peak for n in values.values()),
                peak_bucket=min(k for k, v in values.items() if v == peak).isoformat(),
                daily_distribution=distribution(values.values()))


def local_summary(records):
    seen, durations = {}, {}
    by_turn, by_root, totals, stats, file_counts = (Counter() for _ in range(5))
    main_tokens, main_compactions, main_turns = [], [], []
    for file_no, item in enumerate(records):
        kind, metrics = item["kind"], Counter(item["stats"])
        # A copied parent header may not describe the actual owner of the file.
        indexed = item.get("indexed_kind")
        if indexed and indexed != kind:
            require(metrics["header_mismatch"] and indexed in ("main", "auxiliary"))
            kind = indexed
            stats["reclassified"] += 1
        if not indexed and kind != "empty":
            stats["fallback_headers"] += 1
        file_counts[kind] += 1
        stats.update(metrics)
        if metrics["snapshots"]:
            file_counts["with_snapshots"] += 1
        if kind == "main" and metrics["starts"]:
            main_compactions.append(metrics["compactions"])
            main_turns.append(metrics["starts"])
        for turn, duration in item["durations"].items():
            durations[turn] = max(durations.get(turn, 0), duration)
        local = 0
        for rid, turn, root, total, prompt, output, cached in item["receipts"]:
            signature = (file_no, turn, root, total, prompt, output, cached)
            if rid in seen:
                require(seen[rid] == signature)
                stats["duplicates"] += 1
                continue
            seen[rid] = signature
            require(total == prompt + output and 0 <= cached <= prompt)
            totals.update(tokens=total, input=prompt, output=output, cached_input=cached)
            totals[kind + "_tokens"] += total
            local += total
            if turn:
                by_turn[turn] += total
            else:
                totals["missing_turn"] += total
            if root:
                by_root[root] += total
            else:
                totals["missing_root"] += total
        if local:
            file_counts[kind + "_metered"] += 1
            if kind == "main":
                main_tokens.append(local)
        elif metrics["snapshots"]:
            file_counts["only_snapshots"] += 1
    return dict(files=dict(file_counts), records=stats["records"], receipts=len(seen),
                duplicates=stats["duplicates"], foreign=stats["foreign"],
                incomplete=stats["incomplete"], inconsistent=stats["inconsistent"],
                header_mismatch=stats["header_mismatch"], reclassified=stats["reclassified"],
                fallback_headers=stats["fallback_headers"], snapshots=stats["snapshots"],
                tokens=totals["tokens"], input=totals["input"], output=totals["output"],
                cached_input=totals["cached_input"], main_tokens=totals["main_tokens"],
                auxiliary_tokens=totals["auxiliary_tokens"],
                missing_turn_tokens=totals["missing_turn"], missing_root_tokens=totals["missing_root"],
                main_file_tokens=distribution(main_tokens), turn_tokens=distribution(by_turn.values()),
                root_tokens=distribution(by_root.values()), duration_ms=distribution(durations.values()),
                main_file_compactions=distribution(main_compactions),
                main_file_starts=distribution(main_turns))


def case_summary(groups, expected):
    rows = [row for group in groups for row in group.values()]
    require(len(rows) == len(expected) and set().union(*groups) == set(expected))
    require(all(row["same_turn"] and row["prior_input"] > 0 for row in rows))
    compactions = [row["compactions"] for row in rows]
    inputs = [row["prior_input"] for row in rows]
    cross = [[0] * 4 for _ in range(4)]
    for comp, size in zip(compactions, inputs, strict=True):
        cross[bisect_right([2, 8, 20], comp)][bisect_right([128000, 160000, 200000], size)] += 1
    return dict(n=len(rows), source_files=len(groups), same_turn_prior_inputs=len(inputs),
                cross_table=cross,
                compactions=distribution(compactions),
                prior_input=distribution(inputs),
                compaction_bands=[sum(a <= n < b for n in compactions)
                                  for a, b in ((0, 2), (2, 8), (8, 20), (20, float("inf")))],
                prior_input_bands=[sum(a <= n < b for n in inputs)
                                   for a, b in ((0, 128000), (128000, 160000),
                                                (160000, 200000), (200000, float("inf")))])


def build_report(raw_account, files, records, expected_ids):
    """Join only aggregates. Never equate a day, file, root or individual turn."""
    groups = []

    def checked_records():
        for record in records:
            if record["cases"]:
                require(record.get("indexed_kind") == "main")
                groups.append(record["cases"])
            yield record

    local = local_summary(checked_records())
    snapshot = dict(files=len(files), archived=sum(x["archived"] for x in files),
                    compressed=sum(x["compressed"] for x in files),
                    size_bytes=sum(x["size"] for x in files))
    return dict(version=1, account=account_summary(raw_account), snapshot=snapshot,
                local=local, natural=case_summary(groups, expected_ids))


def validate_internal(report):
    a, local = report["account"], report["local"]
    require(a["daily_sum"] == a["lifetime"] and a["buckets"] == a["daily_distribution"]["n"])
    require(a["daily_peak"] == a["daily_distribution"]["max"])
    require(a["max_turn_seconds"] > 0 and a["peak_days"] > 0)
    require(a["first"] <= a["peak_bucket"] <= a["last"])
    require(report["snapshot"]["size_bytes"] > 0)
    require(0 <= report["snapshot"]["compressed"] <= report["snapshot"]["files"])
    require(local["reclassified"] <= local["header_mismatch"])
    file_counts = local["files"]
    require(sum(file_counts.get(k, 0) for k in ("main", "auxiliary", "empty"))
            == report["snapshot"]["files"])
    require(local["records"] == sum(local[k] for k in
            ("receipts", "duplicates", "foreign", "incomplete", "inconsistent")))
    require(local["tokens"] == local["input"] + local["output"]
            == local["main_tokens"] + local["auxiliary_tokens"])
    require(0 <= local["cached_input"] <= local["input"])
    require(local["main_file_tokens"]["n"] == file_counts["main_metered"])
    require(local["main_file_compactions"]["n"] == local["main_file_starts"]["n"])
    validate(report)


def validate(report):
    cases = report["natural"]
    table = cases["cross_table"]
    require(len(table) == 4 and all(len(row) == 4 for row in table))
    require(all(type(n) is int and n >= 0 for row in table for n in row))
    require([sum(row) for row in table] == cases["compaction_bands"])
    require([sum(col) for col in zip(*table)] == cases["prior_input_bands"])
    registry = json.loads((ROOT / "data/natural/registry.json").read_bytes())
    require(cases["n"] == len(registry["cases"]) == sum(cases["compaction_bands"])
            == sum(cases["prior_input_bands"]) == cases["same_turn_prior_inputs"])


def validate_profile(report, evidence):
    """Compare the transcribed UI precision with the two usage snapshots."""
    account = report["account"]
    display = evidence["display"]
    compare = evidence["comparison"]
    require(compare["peak_field"] == "peakDailyTokens")
    require(compare["duration_field"] == "longestRunningTurnSec")
    require(compare["earlier_peak"] == account["daily_peak"])
    require(compare["earlier_longest"] == account["max_turn_seconds"])
    require(compare["earlier_peak_bucket"] == account["peak_bucket"])
    # Numeric compatibility at the observed precision does not identify a UI algorithm.
    require(round(account["lifetime"] / 100_000_000, 1) == display["lifetime_100m"])
    require(round(account["daily_peak"] / 100_000_000) == display["peak_100m"])
    days, hours = divmod(account["max_turn_seconds"] // 3600, 24)
    require((days, hours) == (display["longest_days"], display["longest_hours"]))
    require(evidence["single_task_peak_verified"] is False)
    require(evidence["continuous_compute_verified"] is False)
    local = evidence["local_check"]
    require(local["files"] == report["snapshot"]["files"])
    require(local["owned"] == report["local"]["receipts"])
    require(local["summed_max"] == report["local"]["turn_tokens"]["max"])
    require(local["with_counter"] == local["owned"])
    require(local["counter_turns"] == report["local"]["turn_tokens"]["n"])
    require(local["differing_counter"] == 0 and local["max_counter"] == local["summed_max"])
    require(0 < local["numeric_pairs"] <= report["local"]["duration_ms"]["n"])
    require(local["max_elapsed"] < account["max_turn_seconds"])
    require(local["max_counter"] < account["daily_peak"])
    require(local["reaches_peak"] == local["reaches_longest"] == 0)


if __name__ == "__main__":
    result = json.loads(DATA.read_bytes())
    validate(result)
    print("Checked the public case table and marginals offline.")
