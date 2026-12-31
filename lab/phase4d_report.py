"""Recompute replay counts, latency percentiles and grouping without private data."""
from collections import Counter
import json
import math

from lab.phase4d import DATA, ROOT, CUES
from lab.phase4d_run import require, summary, verify_lock

SCREEN = {"has_han","leaked","prior_visible","retracted","blocked","empty",
          "exact","safe","on_time","earlier","generated"}
RECOVERY = {"korean","literals_ok","cues_ok","back_ok","proxy",
            "display_exact","accepted","under_100ms"}


def nonnegative(x):
    return type(x) in (int,float) and math.isfinite(x) and x >= 0


def check_screen(screen):
    require(set(screen) == SCREEN | {"prefixes","on_us","final_us"})
    require(all(type(screen[k]) is bool for k in SCREEN))
    require(type(screen["prefixes"]) is int and screen["prefixes"] > 0)
    require(nonnegative(screen["on_us"]) and nonnegative(screen["final_us"]))
    if screen["safe"]:
        require(screen["has_han"] and not screen["leaked"] and screen["blocked"])
        require(screen["on_time"] and not screen["exact"])


def check_recovery(result, screen):
    require(set(result) == RECOVERY | {"cue_changes","roundtrip","forward_ms",
                                       "audited_ms","decision_ms"})
    require(all(type(result[k]) is bool for k in RECOVERY))
    require(all(nonnegative(result[k]) for k in
                ["forward_ms","audited_ms","decision_ms","roundtrip"]))
    require(result["forward_ms"] <= result["audited_ms"] <= result["decision_ms"])
    require(result["roundtrip"] <= 1 and abs(result["roundtrip"]-.45) > .000005)
    require(result["back_ok"] == (result["roundtrip"] >= .45))
    require(set(result["cue_changes"]) <= CUES.keys())
    require(result["cues_ok"] == (not result["cue_changes"]))
    require(result["proxy"] == all(result[k] for k in
                                  ["korean","literals_ok","cues_ok","back_ok"]))
    require(result["accepted"] == (screen["safe"] and result["proxy"] and result["display_exact"]))
    require(result["under_100ms"] == (result["accepted"] and result["decision_ms"] <= 100))


def verify(observed):
    verify_lock()
    require(set(observed) == {"rows", "summary"})
    registry = json.loads((ROOT/"data/natural/registry.json").read_bytes())
    subset = {c["id"]:c["kind"] for c in registry["cases"] if c["window"] == "local_census"}
    rows = observed["rows"]
    require(sorted(row["id"] for row in rows) == sorted(subset) and len(rows) == 16)
    counts = {}
    for row in rows:
        require(set(row) == {"id","guard","followup","repair"})
        kind = subset[row["id"]]
        group = counts.setdefault(kind, Counter())
        group["cases"] += 1
        check_screen(row["guard"])
        check_screen(row["followup"])
        require(row["guard"]["has_han"])
        for key in ["safe","retracted","empty","prior_visible"]:
            group[key] += row["guard"][key]
        group["followup_exact"] += row["followup"]["exact"]
        if row["repair"] is None:
            require(kind in ("short_han","single_han") or not row["guard"]["blocked"])
            continue
        check_recovery(row["repair"], row["guard"])
        group["attempted"] += 1
        for key in ["korean","accepted","proxy","under_100ms"]:
            group[key] += row["repair"][key]
    # The individual original timestamps and gaps remain private.
    computed = summary(rows, [])
    supplied = observed["summary"]
    gap = supplied["original_followup_gap_ms"]
    require(set(gap)=={"p50","p95","max"})
    require(all(nonnegative(v) for v in gap.values()) and 0 < gap["p50"] <= gap["p95"] <= gap["max"])
    computed["original_followup_gap_ms"] = gap
    computed["under_3s"] = registry["census"]["next_log_under_3s"]
    require(computed == supplied)
    return counts


if __name__ == "__main__":
    print(json.dumps(verify(json.loads((DATA/"observations.json").read_bytes())),indent=2))
