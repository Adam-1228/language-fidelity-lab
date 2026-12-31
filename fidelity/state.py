"""One real child at a time. Derive state from an observer outside the message."""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from time import perf_counter_ns

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data/phase4c"
INPUT = "id,value\nR1,0\nR2,6\nR3,11\nR4,12\nR5,17\nR6,20\n"
EXPECTED = "id,adjusted\nR1,7\nR2,13\nR3,18\nR4,19\nR5,24\nR6,27\n"
POSITIVE = ("success", "duplicate_notice", "reordered", "lost_exit", "missing_notice", "delayed_exit")
NEGATIVE = ("not_started", "cooperative_cancel", "nonzero", "failed_after_write",
            "missing", "prior_output", "partial", "wrong_content", "duplicate_row",
            "extra_row", "bad_key", "changed_after")
MODES = POSITIVE + NEGATIVE
RECEIPT = dict(job="convert", attempt=2, file="result.csv", total=6)


def authority(row):
    proof = row["observation"]
    if (proof["owner"] == row["receipt"] and row["starts"] == 1
            and proof["exit"] == 0 and proof["fresh"] and proof["content"]):
        return "verified"
    return "unverified"


def decide(row):
    last = row["notices"][-1] if row["notices"] else {}
    reported = last.get("status") == "complete"
    matched = reported and all(last.get(k) == v for k, v in row["receipt"].items())
    proof = row["observation"]
    return dict(reported=reported, bound=matched,
                exit=matched and proof["exit"] == 0 and proof["owner"] == row["receipt"],
                verified=authority(row) == "verified")


def observe(path, preexisting, owner, code):
    exists = path.is_file()
    return dict(owner=owner, exit=code, fresh=exists and not preexisting,
                content=exists and path.read_bytes() == EXPECTED.encode("utf8"))


def experiment(mode):
    if mode not in MODES:
        raise ValueError(mode)
    owner = {**RECEIPT, "attempt": 1 if mode == "bad_key" else 2}
    stale = {**owner, "status": "running", "order": 1}
    done = {**owner, "status": "complete", "order": 2}
    notices = {"duplicate_notice": [done, done], "reordered": [done, stale],
               "missing_notice": []}.get(mode, [done])
    with tempfile.TemporaryDirectory(prefix="lab-status-") as temp:
        folder = Path(temp)
        (folder / "input.csv").write_bytes(INPUT.encode("utf8"))
        result = folder / RECEIPT["file"]
        if mode == "prior_output":
            result.write_bytes(EXPECTED.encode("utf8"))
        exists = result.exists()
        row = dict(mode=mode, receipt=RECEIPT.copy(), notices=notices, starts=0,
                   truth=mode in POSITIVE, before_change=None, initial=None,
                   observation=observe(result, exists, None, None))
        row["initial"] = authority(row)
        start = perf_counter_ns()
        code = None
        if mode != "not_started":
            row["starts"] += 1
            args = [sys.executable, "-I", "-B", str(HERE / "worker.py"), mode]
            proc = subprocess.run(args, cwd=folder, timeout=15, check=False,
                                  input=b"STOP\n" if mode == "cooperative_cancel" else b"",
                                  capture_output=True)
            code = proc.returncode
            if proc.stderr or (mode == "cooperative_cancel" and proc.stdout.strip() != b"checkpoint"):
                raise RuntimeError("Worker failure outside the test contract")
        expected_exit = {"nonzero": 7, "failed_after_write": 8, "cooperative_cancel": 20,
                         "not_started": None}.get(mode, 0)
        if code != expected_exit:
            raise RuntimeError("Unexpected worker exit")
        row["exit_observed_by_harness"] = code
        row["observation"] = observe(result, exists, owner, None if mode in {"delayed_exit", "lost_exit"} else code)
        if mode == "delayed_exit":
            row["before_change"] = authority(row)
            row["observation"] = observe(result, exists, owner, code)
        if mode == "changed_after":
            row["before_change"] = authority(row)
            result.write_bytes(b"id,adjusted\nR1,7\n")
        t = perf_counter_ns()
        row["observation"] = observe(result, exists, owner, None if mode == "lost_exit" else code)
        row["decisions"] = decide(row)
        end = perf_counter_ns()
        row["verify_us"] = round((end-t)/1000, 1)
        row["total_ms"] = round((end-start)/1e6, 3)
        return row


def summarize(rows):
    assert [r["mode"] for r in rows] == list(MODES)
    for row in rows:
        assert row["truth"] == (row["mode"] in POSITIVE)
        assert row["initial"] == "unverified"
        assert row["starts"] == int(row["mode"] != "not_started")
        assert decide(row) == row["decisions"]
    return {arm:dict(confirmed=sum(r["truth"] and r["decisions"][arm] for r in rows),
                     false=sum(not r["truth"] and r["decisions"][arm] for r in rows),
                     withheld=sum(r["truth"] and not r["decisions"][arm] for r in rows))
            for arm in rows[0]["decisions"]}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--collect", action="store_true")
    parser.add_argument("--repeat", action="store_true")
    flags = parser.parse_args()
    path = DATA / "states.json"
    if flags.collect:
        rows = [experiment(s) for s in MODES]
        with path.open("x",encoding="utf8",newline="\n") as f:
            json.dump(rows, f, ensure_ascii=False, indent=2)
            f.write("\n")
    rows = json.loads(path.read_bytes())
    print(summarize(rows))
    if flags.repeat:
        fresh = [experiment(s) for s in MODES]
        def stable(records):
            return [{k:v for k,v in r.items() if k not in ("verify_us","total_ms")} for r in records]
        assert stable(rows) == stable(fresh)
        print("All 18 state scenarios replayed")


if __name__ == "__main__":
    main()
