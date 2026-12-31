"""Private, read-only loader. Send original pairs only to a local child-process pipe."""
from datetime import datetime
import json
from pathlib import Path
import sys

from lab.provenance_scan import file_lines, fingerprint
from lab.phase4d import ROOT


def check(value):
    if not value:
        raise ValueError("Unverified private linkage")


def pairs(index, home):
    refs = json.loads((index/"private_locators.json").read_bytes())
    decisions = json.loads((index/"private_decisions.json").read_bytes())["decisions"]
    registry = json.loads((ROOT/"data/natural/registry.json").read_bytes())
    cohort = {c["id"]:c["kind"] for c in registry["cases"] if c["window"] == "local_census"}
    check(len(decisions) == len(cohort) == 16)
    paths = {fingerprint(p.name.split(".")[0][-36:]): p
             for name in ("sessions", "archived_sessions")
             for p in (home/name).rglob("rollout-*.jsonl*")}
    positions = {}
    results = {}
    for key, case in decisions.items():
        alias, index1 = key.split("-")
        alias2, index2 = case["next"].split("-")
        check(alias == alias2 and int(index1) < int(index2))
        check(cohort[case["id"]] == case["kind"])
        group = positions.setdefault(refs[alias], {})
        group[int(index1)] = (case["id"], False, case["source"])
        group[int(index2)] = (case["id"], True, case["followup"])
    for ref, requests in positions.items():
        path = paths[ref]
        stop = max(requests)
        pending = None
        for i, line in enumerate(file_lines(path, path.stat().st_size)):
            if pending and (b'"type":"task_started"' in line[:180] or b'"role":"user"' in line[:240]):
                raise ValueError("Unexpected intervening user event")
            if i not in requests:
                if pending and all(t in line[:240] for t in
                                   [b'"type":"response_item"', b'"type":"message"', b'"role":"assistant"']):
                    raise ValueError("Intervening output")
                continue
            name, is_next, digest = requests[i]
            e = json.loads(line)
            b = e["payload"]
            check(b["type"] == "message" and b["role"] == "assistant" and b["phase"] == "commentary")
            s = "".join(c["text"] for c in b["content"] if c["type"] == "output_text")
            s = s.split("<oai-mem-citation>")[0].strip()
            check(fingerprint(s) == digest)
            stamp = datetime.fromisoformat(e["timestamp"])
            if not is_next:
                check(pending is None)
                pending = name, s, stamp
            else:
                check(pending and pending[0] == name)
                gap = round((stamp-pending[2]).total_seconds()*1000)
                check(gap > 0 and name not in results)
                results[name] = (pending[1], s, gap)
                pending = None
            if i == stop:
                break
        check(pending is None)
    check(set(results) == set(cohort))
    return results


if __name__ == "__main__":
    import os
    import stat
    check(os.environ.get("PHASE4D_LOCAL_PIPE") == "1" and
          stat.S_ISFIFO(os.fstat(sys.stdout.fileno()).st_mode))
    bundle = pairs(ROOT/"work/census", Path.home()/".codex")
    sys.stdout.buffer.write(json.dumps(bundle).encode("ascii"))
