"""Build a local interactive review of the evaluation split using recorded frame lengths."""

import argparse
from collections import Counter
import json
from pathlib import Path

from lab.benchmark import RESULTS, run
from lab.corpus import read_cases
from lab.stream import Client, LANGS, MODES, POLICIES, schedule


def trace(row, mode):
    target = row["target"]
    initial = LANGS[(LANGS.index(target) + 1) % len(LANGS)] if mode == "locale" else target
    clients = [Client(initial, p, row["protected"]) for p in POLICIES]
    frames = []
    for event in schedule(row["text"], target, mode):
        views = [c.accept(event) for c in clients]
        if not all(row["text"].startswith(view) for view in views):
            raise ValueError("Dashboard supports prefix views only")
        frames.append([event.tick, event.kind, *map(len, views)])
    return frames


def materialize():
    result = json.loads(RESULTS.read_bytes())
    if run() != result:
        raise ValueError("Check the result version first")
    rows = [r for r in read_cases() if r["split"] == "test"]
    lengths = Counter()
    p = POLICIES.index("scoped_prefix") + 2
    for row in rows:
        row["frames"] = {mode: trace(row, mode) for mode in MODES}
        if row["drift"]:
            a, b = row["drift"]
            for mode, timeline in row["frames"].items():
                if mode != "cancel" and timeline[-1][p] <= a:
                    visible = min(b, max(f[p] for f in timeline)) - a
                    if visible > 0:
                        lengths[visible] += 1
    if sum(lengths.values()) != result["test"]["primary"]["scoped_prefix"]["transient"]:
        raise ValueError("Timing cross-check failed")
    return dict(rows=rows, result=result["test"], transient=dict(lengths),
                policies=POLICIES, modes=MODES, version=result["cases_sha256"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    data = materialize()
    template = Path(__file__).with_name("viewer.html").read_text(encoding="utf-8")
    content = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    args.output.write_text(template.replace("__PAYLOAD__", content), encoding="utf-8", newline="\n")
    print("Evaluation items", len(data["rows"]), "Transient spans by length", data["transient"])


if __name__ == "__main__":
    main()
