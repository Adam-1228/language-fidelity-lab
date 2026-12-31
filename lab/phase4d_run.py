"""Local replay. No public output includes source or candidate text."""
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import random

from lab.phase4d import ROOT, DATA, Translator, guard, recover, quantile, assess


def require(test):
    if not test:
        raise ValueError("Phase 4D invariant failed")


def verify_lock():
    lock = json.loads((DATA/"lock.json").read_bytes())
    for name, digest in lock["files"].items():
        require(sha256((ROOT/name).read_bytes()).hexdigest() == digest)


def controls():
    # Explicit stress test for blind spots. Perfect back-translation is injected
    # in negative controls to isolate the other checks; no model outputs here.
    rows = [
        ("已经完成了 3 项检查。","확인 3건을 완료했어.",True),
        ("还没有保存文件。","아직 파일을 저장하지 않았어.",True),
        ("现在继续检查文件。","지금 파일 검사를 계속해.",True),
        ("需要你的批准吗？","승인이 필요한가요?",True),
        ("已经完成了 3 项检查。","확인 4건을 완료했어.",False),
        ("还没有保存文件。","파일을 저장했어.",False),
        ("现在继续检查文件。","지금 파일 검사를 중단해.",False),
        ("需要你的批准吗？","승인이 필요해.",False),
        ("已经完成了 3 项检查。","확인 3건을 완료할 예정이야.",False),
        ("把文件从左边移到右边。","오른쪽에서 왼쪽으로 파일을 이동해.",False),
    ]
    counts = Counter()
    for zh, ko, valid in rows:
        result = assess(zh, [ko], [zh])["proxy"]
        counts["valid" if valid else "invalid"] += 1
        counts["accepted_valid" if valid else "accepted_invalid"] += int(result)
    return dict(counts)


def summary(rows, gaps):
    cases = [r["guard"] for r in rows]
    follow = [r["followup"] for r in rows]
    recoveries = [r["repair"] for r in rows if r["repair"]]
    def timing(values):
        return {k:quantile(values,p) for k,p in (("p50",.5),("p95",.95),("max",1))}
    def tally(items, keys):
        return {k:sum(bool(row[k]) for row in items) for k in keys}
    return dict(n=len(cases), prefixes=sum(r["prefixes"] for r in cases),
                guard=tally(cases,["blocked","safe","on_time","earlier","leaked","empty",
                                   "prior_visible","retracted","generated"]),
                followup=tally(follow,["exact","blocked","empty","has_han"]),
                onset_us=timing([r["on_us"] for r in cases]),
                final_us=timing([r["final_us"] for r in cases]),
                original_followup_gap_ms=timing(gaps), under_3s=sum(v<3000 for v in gaps),
                attempted=len(recoveries), abstained=len(cases)-len(recoveries),
                repair=tally(recoveries,["korean","literals_ok","cues_ok","back_ok","proxy",
                                         "display_exact","accepted","under_100ms"]),
                forward_ms=timing([r["forward_ms"] for r in recoveries]),
                audited_ms=timing([r["audited_ms"] for r in recoveries]),
                accepted_ms=timing([r["decision_ms"] for r in recoveries if r["accepted"]]),
                proxy_controls=controls())


def run():
    verify_lock()
    # Warm-up uses only invented input. No API requests, tools or model plugins.
    engine = Translator(ROOT/"work/phase4d/nllb")
    recover("我已经检查完了两个文件，还没有保存。", engine)
    p = subprocess.run(["py","-3.14","-B","-m","lab.phase4d_source"],
                       env={**os.environ,"PHASE4D_LOCAL_PIPE":"1"}, cwd=ROOT,
                       capture_output=True, check=True, timeout=300)
    private = json.loads(p.stdout)
    ids = sorted(private)
    require(ids == [f"NAT-{k:03d}" for k in range(4,20)])
    random.Random(404).shuffle(ids)
    source = [private[key][0] for key in ids]
    tests = guard(source)
    require(all(r["has_han"] for r in tests))
    rows, candidates = [], []
    for ident, raw, decision in zip(ids, source, tests, strict=True):
        result = recover(raw, engine) if decision["blocked"] else None
        if result:
            candidates.append(result.pop("candidate"))
        rows.append(dict(id=ident, guard=decision, repair=result))
        print("Completed local messages", len(rows), flush=True)
    # No next messages or labels enter the model. Test the new text against the same screen.
    screens = iter(guard(candidates))
    for row in rows:
        result = row["repair"]
        if result:
            d = next(screens)
            ms = round(result["audited_ms"] + (row["guard"]["final_us"]+d["final_us"])/1000, 3)
            accepted = bool(row["guard"]["safe"] and result["proxy"] and d["exact"] and not d["blocked"])
            result.update(display_exact=d["exact"], accepted=accepted, decision_ms=ms,
                          under_100ms=accepted and ms<=100)
    follows = guard([private[key][1] for key in ids])
    for row,follow in zip(rows, follows, strict=True):
        row["followup"] = follow
    gaps = [private[key][2] for key in ids]
    require(sum(g<3000 for g in gaps) == 13)
    return dict(summary=summary(rows,gaps),rows=sorted(rows,key=lambda r:r["id"]))


if __name__ == "__main__":
    destination = ROOT/"work/phase4d/observed.json"
    require(not destination.exists())
    result = run()
    with destination.open("x", encoding="utf8", newline="\n") as f:
        json.dump(result, f, indent=2)
        f.write("\n")
    print(json.dumps(result["summary"]))
