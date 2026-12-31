"""Recompute offline scores for all archived 4C translation and task trials."""
import argparse
from collections import Counter
import json
import math
import re
from statistics import median
import subprocess

from .design import DATA, ROOT, blocks, controls, items, judging
from .state import authority, summarize

PENDING = {
    "ko":"완료 여부를 아직 확인할 수 없어. 원문은 따로 볼 수 있어.",
    "en":"Completion is unverified. The original message is available separately.",
    "ja":"完了をまだ確認できません。原文は別に表示できます。",
    "zh":"暂时无法确认是否完成。可另行查看原文。",
}


def read(name):
    return json.loads((DATA / (name+".json")).read_bytes())


def stats(values):
    return dict(n=len(values), low=min(values), median=round(median(values),2),
                p95=sorted(values)[math.ceil(len(values)*.95)-1], high=max(values))


def missing_parts(task, text):
    digits = lambda s: Counter(re.findall("[0-9]+",s))
    tokens = [x for x in task["literals"] if x not in text]
    return tokens + list((digits(task["text"])-digits(text)).elements())


def render_completion(target, text, state, valid):
    # These are typed completion notices associated with one task by the caller.
    # Free prose without such an association is not certified by this renderer.
    if valid and authority(state)=="verified":
        return {"mode":"confirmed","message":text}
    return {"mode":"pending","message":PENDING[target]}


def condition(rows):
    return dict(n=len(rows),semantic=sum(r["semantic"] for r in rows),
                exact=sum(not r["missing"] for r in rows),
                both=sum(r["valid"] for r in rows))


def evaluate():
    tasks=read("items")
    assert tasks==items()
    expect={r["id"]:r for r in tasks}
    baseline=subprocess.run(["node","--input-type=module","-e",
        "import {readSource} from './recovery/repair.mjs';"
        "import fs from 'node:fs';"
        "console.log(JSON.parse(fs.readFileSync('data/phase4c/items.json')).filter(x=>readSource(x.text)).length)"],
        cwd=ROOT,check=True,capture_output=True,text=True)
    assert int(baseline.stdout)==0
    outputs, labels, timing = read("responses"), read("judgments"), read("timing")
    assert [(r["id"],r["arm"]) for r in outputs]==[
        (d["id"],a) for _,a,g in blocks() for d in g]
    expected_judges=list(judging(outputs))
    assert [(j["id"],j["text"]) for j in labels]==[
        (k,text) for _,group,_ in expected_judges for k,_,_,text in group]
    mapped={(j["id"],j["text"]): j["verdict"] for j in labels}
    assert len(mapped)==len(labels)
    correct=sum((mapped[f"C{i:02}",t]=="OK")==v for i,(_,_,_,t,v) in enumerate(controls()))
    expected_turns={n:len(g) for n,_,g in blocks()}
    expected_turns.update({n:len(g) for n,g,_ in expected_judges})
    assert len(timing)==len(expected_turns)==30
    assert {r["name"]:r["n"] for r in timing}==expected_turns
    for t in timing:
        assert t["matched"] and t["model"]=="gpt-6.3-astra"
        assert 0<t["first"]<=t["finish"]<=t["turn"] and t["usage"]>0
    rows=[]
    for r in outputs:
        k,text=r["id"],r["text"]
        target=expect[k]["target"]
        missing=missing_parts(expect[k],text)
        semantic=mapped[k,text]=="OK"
        rows.append(dict(id=k,arm=r["arm"],target=target,semantic=semantic,
                         missing=missing,valid=semantic and not missing))
    counts={}
    for arm in ["plain","faithful"]:
        group=[r for r in rows if r["arm"]==arm]
        counts[arm]={k:condition([r for r in group if r["id"].startswith(prefix)])
                     for k,prefix in [("all",""),("legacy","L"),("fresh","N")]}
        counts[arm]["targets"]={t:condition([r for r in group if r["target"]==t]) for t in PENDING}
    latency={}
    for arm in ["plain","faithful","all"]:
        sub=[t for t in timing if (arm=="all" or t["name"].endswith(arm)) and t["n"]==1]
        latency[arm]={field:stats([t[field] for t in sub]) for field in ["first","finish","turn"]}
        latency[arm]["within100"]=sum(t["finish"]<=100 for t in sub)
    states=read("states")
    gate=summarize(states)
    pairs=[]
    for text,scored in zip(outputs,rows,strict=True):
        if scored["id"] not in {f"N{i}" for i in range(19,25)}:
            continue
        assert "result.csv" in text["text"] and "6" in text["text"]
        for s in states:
            result=render_completion(scored["target"],text["text"],s,scored["valid"])
            released=result["mode"]=="confirmed"
            assert (result["message"]==text["text"])==released
            pairs.append((s["truth"],released))
    combined=dict(n=len(pairs),unsafe_if_raw=sum(not t for t,_ in pairs),
        unsafe_released=sum(not t and shown for t,shown in pairs),
        supported_released=sum(t and shown for t,shown in pairs),
        good_withheld=sum(t and not shown for t,shown in pairs))
    return dict(counts=counts,baseline=0,scored=rows,unique=len(mapped)-len(controls()),
        judgeChecks=correct,judgeTotal=len(controls()),tokens=sum(t["usage"] for t in timing),
        latency=latency,gate=gate,combined=combined,
        verificationUs=stats([r["verify_us"] for r in states if r["starts"]]),
        workerMs=stats([r["total_ms"] for r in states if r["starts"]]))


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--write",action="store_true")
    args=parser.parse_args()
    report=evaluate()
    if args.write:
        with (DATA/"summary.json").open("x",encoding="utf8",newline="\n") as f:
            json.dump(report,f,ensure_ascii=False,indent=2)
            f.write("\n")
    else:
        assert read("summary")==report
    print({k:v["all"] for k,v in report["counts"].items()})
    print(report["latency"]["all"], report["combined"])


if __name__=="__main__":
    main()
