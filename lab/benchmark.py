"""Paired event-level scoring and deterministic phase 2 aggregates."""

import argparse
import hashlib
import json
from dataclasses import dataclass
from math import ceil
from statistics import median

from lab.corpus import CORPUS, DATA, LANGS, build, dump, read_cases
from lab.stream import MODES, POLICIES, Observation, observe

RESULTS = DATA / "results.json"


@dataclass
class Trial:
    row: dict
    mode: str
    arms: dict[str, Observation]


def compare(rows):
    for row in rows:
        for mode in MODES:
            arms = {policy: observe(row, mode, policy) for policy in POLICIES}
            if len({arm.offered for arm in arms.values()}) != 1:
                raise ValueError("Delivery differs across policies")
            yield Trial(row, mode, arms)


def summarize(trials, policy):
    if any(t.mode == "cancel" for t in trials):
        raise ValueError("Separate cancellation denominators")
    bad = [t for t in trials if t.row["drift"]]
    valid = [t for t in trials if not t.row["drift"]]
    shown = [t for t in bad if t.arms[policy].exposed]
    delays = sorted(t.arms[policy].first_tick - t.arms["eager"].first_tick
                    for t in valid if not t.arms[policy].lost)
    return dict(
        items=len({t.row["id"] for t in trials}),
        bad_items=len({t.row["id"] for t in bad}),
        exposed_items=len({t.row["id"] for t in shown}),
        bad=len(bad), exposed=len(shown),
        transient=sum(not t.arms[policy].final_bad for t in shown),
        valid=len(valid), lost=sum(t.arms[policy].lost for t in valid),
        protected=sum(bool(t.row["protected"]) for t in valid),
        protected_lost=sum(t.arms[policy].protected_lost for t in valid),
        timed=len(delays), ticks_median=median(delays) if delays else None,
        ticks_p95=delays[ceil(len(delays) * .95) - 1] if delays else None,
    )


def cancel_summary(trials, policy):
    bad = [t.arms[policy] for t in trials if t.row["drift"]]
    return dict(total=len(trials), invalid=len(bad), offered=sum(a.offered for a in bad),
                exposed=sum(a.exposed for a in bad), stale_visible=sum(a.final_bad for a in bad))


def breakdown(trials):
    return {p: summarize(trials, p) for p in POLICIES}


def evaluate(rows):
    primary, cancel = [], []
    for trial in compare(rows):
        group = cancel if trial.mode == "cancel" else primary
        group.append(trial)
    return dict(
        primary=breakdown(primary),
        cancel={p: cancel_summary(cancel, p) for p in POLICIES},
        by_target={lang: breakdown([t for t in primary if t.row["target"] == lang])
                   for lang in LANGS},
        by_mode={m: breakdown([t for t in primary if t.mode == m]) for m in MODES if m != "cancel"},
        by_kind={kind: breakdown([t for t in primary if t.row["kind"] == kind])
                 for kind in sorted({r["kind"] for r in rows})},
        by_pair={f"{a}<-{b}": breakdown([t for t in primary if t.row["target"] == a
                                        and t.row["other"] == b])
                 for a in LANGS for b in LANGS if b != a},
    )


def run():
    rows = read_cases()
    if dump(build()).encode() != CORPUS.read_bytes():
        raise ValueError("Rebuild the corpus or check for version drift")
    return {
        "schema": 1,
        "cases_sha256": hashlib.sha256(CORPUS.read_bytes()).hexdigest(),
        "traces": len(rows) * len(MODES),
        "policy_runs": len(rows) * len(MODES) * len(POLICIES),
        **{s: evaluate([row for row in rows if row["split"] == s]) for s in ("dev", "test")},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result = run()
    text = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.check:
        if RESULTS.read_bytes() != text.encode():
            raise SystemExit("Saved values differ from recomputed results")
    else:
        RESULTS.write_text(text, encoding="utf-8", newline="\n")
    print(json.dumps({k: result[k] for k in ("cases_sha256", "traces", "policy_runs")}))
    for policy, row in result["test"]["primary"].items():
        print(policy, row)
    print("Cancel", result["test"]["cancel"])


if __name__ == "__main__":
    main()
