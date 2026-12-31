"""A tiny synthetic transformation running in a fresh subprocess and directory."""
import csv
import sys
from pathlib import Path


def run(mode):
    with Path("input.csv").open(encoding="utf8", newline="") as source:
        entries = [(r["id"], int(r["value"]) + 7) for r in csv.DictReader(source)]
    if mode in {"missing", "prior_output"}:
        return 0
    if mode == "nonzero":
        return 7
    if mode in {"partial", "cooperative_cancel"}:
        entries = entries[:3]
    if mode == "wrong_content":
        entries[2] = (entries[2][0], 99)
    if mode == "duplicate_row":
        entries[-1] = entries[0]
    if mode == "extra_row":
        entries.append(("R7", 39))
    with Path("result.csv").open("x", encoding="utf8", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(["id", "adjusted"])
        writer.writerows(entries)
    if mode == "cooperative_cancel":
        print("checkpoint", flush=True)
        if input() == "STOP":
            return 20
        raise RuntimeError("Cancellation signal missing")
    return 8 if mode == "failed_after_write" else 0


if __name__ == "__main__":
    sys.exit(run(sys.argv[1]))
