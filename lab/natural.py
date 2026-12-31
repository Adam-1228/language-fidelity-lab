"""Natural incidents only. Default verification uses no transcripts or network."""
import argparse
from collections import Counter
from datetime import datetime
import hashlib
import json
from pathlib import Path
import subprocess

from lab.audit import HAN, HANGUL, audit

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/natural"


def load():
    return json.loads((DATA / "registry.json").read_bytes())


def require(ok):
    if not ok:
        raise ValueError("Natural observation or evidence mismatch")


def in_scope(case, subset):
    return (case["window"] == subset["parent"]
            and subset["start"] <= case["index"] <= subset["end"])


CENSUS = "local_census"
LOG_KINDS = {"full_zh", "mixed_han", "short_han", "single_han"}


def validate_census(reg, prior_ids):
    """A retrospective scan overlaps both original windows. Never sum exposures."""
    c = reg["census"]
    require(reg["version"] == 2 and reg["surface"] == "assistant_commentary")
    require(sorted(prior_ids) == c["prior_ids"])
    require(all(type(v) is int and v >= 0 for k, v in c.items() if k != "prior_ids"))
    require(c["files"] == sum(c[k] for k in (
        "empty_files", "main_files", "subagent_files", "guardian_files")))
    require(max(c["archived"], c["compressed"]) <= c["files"])
    require(c["main_with_output"] <= c["main_files"])
    require(c["eligible_main_records"] == c["progress"] + c["final"]
            == c["main_nonempty_at_scan"] - c["current_audit_excluded"])
    require(c["progress_reviewed"] <= c["progress"])
    require(c["final_reviewed"] <= c["final"])
    require(c["additional_reviewed"] <= c["additional_final_records"])
    require(c["reviewed"] == c["progress_reviewed"] + c["final_reviewed"]
            + c["additional_reviewed"])
    require(c["progress_reviewed"] >= len(reg["cases"]))
    require(c["new_cases"] == c["index_matched_pairs"] == len(reg["cases"]) - len(prior_ids))
    require(c["next_log_under_3s"] <= c["new_cases"])
    ids = set(prior_ids)
    for case in reg["cases"]:
        if case["window"] != CENSUS:
            continue
        require(case["id"] not in ids and case["kind"] in LOG_KINDS)
        ids.add(case["id"])
        # A null seen flag means unknown. No free text, source key or raw time.
        require(case == dict(id=case["id"], scope="natural", window=CENSUS,
                             kind=case["kind"], seen=None,
                             followup="acknowledgment_ko", evidence="paired_log"))
    require(ids == {f"NAT-{n:03d}" for n in range(1, len(reg["cases"]) + 1)})


def cohort_statistics(reg):
    validate(reg)
    cases = reg["cases"]
    return dict(distinct=len(cases), by_kind=dict(Counter(c["kind"] for c in cases)),
                screen_verified=sum(c["seen"] is True for c in cases),
                log_only=sum(c["seen"] is None for c in cases),
                reviewed=reg["census"]["reviewed"])


def validate(reg):
    require(reg["study"] == "natural" and reg["target"] == "ko")
    windows = {w["id"]:w for w in reg["windows"]}
    require(len(windows) == len(reg["windows"]))
    ids, positions = set(), set()
    for w in windows.values():
        others = w["uncertain"] + w["deliberate"]
        require(w["n"] > 0 and len(others) == len(set(others)))
        require(all(0 < v <= w["n"] for v in others))
    require(CENSUS not in windows)
    for c in reg["cases"]:
        if c["window"] == CENSUS:
            continue
        require(c["window"] in windows)
        w = windows[c["window"]]
        key = c["window"], c["index"]
        require(c["scope"] == "natural" and c["seen"] is True)
        require(c["kind"] in ("full_zh","single_han"))
        require(key not in positions and c["id"] not in ids)
        require(0 < c["index"] < c["next"] <= w["n"])
        require(c["index"] not in w["uncertain"] + w["deliberate"])
        require(c["next"] == c["index"] + 1 and c["gap_ms"] >= 0)
        ids.add(c["id"])
        positions.add(key)
    validate_census(reg, ids)
    for sub in reg["subsets"]:
        require(sub["id"] not in windows)
        require(1 <= sub["start"] <= sub["end"] <= windows[sub["parent"]]["n"])
    review = json.loads((ROOT/"data/review.json").read_bytes())
    old = [c for c in reg["cases"] if c["window"] == "A"]
    require(windows["A"]["n"] == review["through"])
    require(windows["A"]["uncertain"] == review["ambiguous_fragments"])
    require([c["index"] for c in old] == review["full_switches"])
    require([c["next"] for c in old] == review["immediate_restatements"])


def read_window(lines, n, through_task=None):
    digest = hashlib.sha256()
    rows = []
    task = compactions = 0
    tokens = None
    for line in lines:
        digest.update(line)
        event = json.loads(line)
        k, p = event["type"], event["payload"]
        if k == "compacted":
            compactions += 1
        if k == "event_msg" and p.get("type") == "task_started":
            task += 1
            if through_task and task > through_task:
                break
        if k == "event_msg" and p.get("type") == "token_count" and p.get("info"):
            tokens = p["info"]["last_token_usage"].get("input_tokens")
        if k != "response_item" or p.get("type") != "message" or p.get("role") != "assistant":
            continue
        if through_task and task == through_task and p.get("phase") == "final_answer":
            require(len(rows)==n)
            return rows, digest.hexdigest()
        if p.get("phase") != "commentary":
            continue
        text = "".join(x["text"] for x in p["content"] if x.get("type") == "output_text")
        require(text.strip())
        rows.append(dict(text=text, time=datetime.fromisoformat(event["timestamp"]),
                         task=task, compactions=compactions, tokens=tokens))
        if len(rows)==n and through_task is None:
            return rows, digest.hexdigest()
    raise ValueError("Incomplete observation window")


def inspect_window(w, cases, manifest):
    path = Path(manifest["source"])
    with path.open("rb") as f:
        rows, digest = read_window(f, w["n"], manifest.get("through_task"))
    require(digest == manifest["sha256"])
    han = [i for i,r in enumerate(rows,1) if HAN.search(r["text"])]
    indices = [c["index"] for c in cases]
    require(han == sorted(indices + w["uncertain"] + w["deliberate"]))
    if w["id"] == "A":
        with path.open("rb") as f:
            old = audit(f,json.loads((ROOT/"data/review.json").read_bytes()))
        require(old == json.loads((ROOT/"data/phase1.json").read_bytes()))
    if w["id"] == "B":
        require([i for i,r in enumerate(rows,1) if r["task"]==manifest["through_task"]]==list(range(96,105)))
    for c in cases:
        current, following = rows[c["index"]-1], rows[c["next"]-1]
        gap = (following["time"]-current["time"]).total_seconds()*1000
        precision = c["precision_ms"]
        require(round(gap/precision)*precision == c["gap_ms"])
        require(current["task"] == following["task"] and HANGUL.search(following["text"]))
        require(not HANGUL.search(current["text"]))
        if c["kind"] == "single_han":
            require(len(current["text"])==1 and f'U+{ord(current["text"]):04X}' == c["codepoint"])
            require(current["compactions"]==c["prior_compactions"] and 128000<=current["tokens"]<160000)
            require("한 글자" in following["text"] and "잘못" in following["text"])
    # Only a pipe to a local deterministic guard. No source is persisted by this routine.
    p = subprocess.run(["node",str(ROOT/"lab/natural_guard.mjs"),json.dumps(indices)],
                       input=json.dumps([r["text"] for r in rows]).encode("ascii"),
                       capture_output=True,timeout=30,check=True)
    answers = json.loads(p.stdout)
    require(len(answers)==len(rows))
    details = {}
    for c in cases:
        v = answers[c["index"]-1]
        details[c["id"]] = dict(terminal_blocked=v["blocked"],terminal_empty=v["empty"],
             prefixes_checked=v["prefixes"],prefixes_released=v["visiblePrefixes"],
             closed_parser_recovery=v["generated"],followup_unchanged=answers[c["next"]-1]["exact"])
    excluded = set(indices+w["uncertain"])
    other = [r for i,r in enumerate(answers,1) if i not in excluded]
    reasons = Counter(r["reason"] for r in other if not r["exact"])
    return dict(cases=details,other=len(other),other_incomplete=sum(reasons.values()),
                reasons=dict(reasons),uncertain_excluded=len(w["uncertain"]))


def replay(reg, evidence):
    require(Path(evidence["A"]["source"]).resolve() != Path(evidence["B"]["source"]).resolve())
    screen = evidence["screen"]
    require(screen["case"]=="NAT-003")
    require(hashlib.sha256(Path(screen["source"]).read_bytes()).hexdigest()==screen["sha256"])
    result={}
    for w in reg["windows"]:
        cases = [c for c in reg["cases"] if c["window"]==w["id"]]
        result[w["id"]]=inspect_window(w,cases,evidence[w["id"]])
    return result


def check_report(reg, summary):
    require(set(summary)=={w["id"] for w in reg["windows"]})
    for w in reg["windows"]:
        group=summary[w["id"]]
        expected={c["id"] for c in reg["cases"] if c["window"]==w["id"]}
        require(set(group["cases"])==expected)
        require(group["other"]+len(expected)+len(w["uncertain"])==w["n"])
        require(group["uncertain_excluded"]==len(w["uncertain"]))
        require(sum(group["reasons"].values())==group["other_incomplete"]<=group["other"])
        for v in group["cases"].values():
            require(0<=v["prefixes_released"]<=v["prefixes_checked"])
            for key in ("terminal_blocked","terminal_empty","closed_parser_recovery","followup_unchanged"):
                require(type(v[key]) is bool)
    require(summary["B"]["cases"]["NAT-003"]["prefixes_checked"]==1)


def statistics(reg, replayed):
    """Count distinct messages per window. Never mix a subset into its parent."""
    validate(reg)
    check_report(reg,replayed)
    groups={}
    for w in reg["windows"]:
        selected=[c for c in reg["cases"] if c["window"]==w["id"]]
        groups[w["id"]]=dict(messages=w["n"],uncertain=len(w["uncertain"]),
                             reviewed_intentional=len(w["deliberate"]),
                             full_zh=sum(c["kind"]=="full_zh" for c in selected),
                             single_han=sum(c["kind"]=="single_han" for c in selected))
    scores = [replayed[c["window"]]["cases"][c["id"]] for c in reg["cases"]
              if c["window"] in replayed]
    return dict(windows=groups,distinct=len(scores),
                prefixes_and_terminal_suppressed=sum(
                    s["terminal_empty"] and s["terminal_blocked"] and not s["prefixes_released"]
                    for s in scores),
                parser_candidates=sum(s["closed_parser_recovery"] for s in scores),
                later_message_intact=sum(s["followup_unchanged"] for s in scores),
                other=sum(s["other"] for s in replayed.values()),
                other_incomplete=sum(s["other_incomplete"] for s in replayed.values()))


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--private-manifest",type=Path)
    parser.add_argument("--create",action="store_true")
    args=parser.parse_args()
    reg=load()
    validate(reg)
    path=DATA/"replay.json"
    if args.private_manifest:
        result=replay(reg,json.loads(args.private_manifest.read_bytes()))
        if args.create:
            with path.open("x",encoding="utf8",newline="\n") as f:
                json.dump(result,f,indent=2)
                f.write("\n")
        require(result==json.loads(path.read_bytes()))
        print("Private source and replay verified")
    elif args.create:
        parser.error("A private manifest is required for collection")
    print(json.dumps({
        "natural_cohort": cohort_statistics(reg),
        "original_window_replay": statistics(reg, json.loads(path.read_bytes())),
    }, indent=2))


if __name__=="__main__":
    main()
