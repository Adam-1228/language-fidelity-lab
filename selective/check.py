"""Verify the frozen 4E protocol and derived public records without user data."""
from collections import Counter
from hashlib import sha256
import json
import math
import re
import subprocess

from selective.design import ROOT, DATA, dataset
from selective.render import render
from selective.translate import blinded
from selective.observe_run import MODES, EXPECTED_WORD


def load(name):
    return json.loads((DATA/(name+".json")).read_bytes())


def require(ok):
    if not ok:
        raise ValueError("Phase 4E evidence mismatch")


def timing(values):
    a=sorted(values)
    require(a and all(type(x) in (float,int) and math.isfinite(x) and x>=0 for x in a))
    return {k:a[math.ceil(len(a)*p)-1] for k,p in (("p50",.5),("p95",.95),("max",1))}


def terms(text):
    # Exclude surrounding Korean particles and punctuation from exact literal tokens.
    return Counter(re.findall(r"[A-Za-z][A-Za-z0-9_]*(?:[.-][A-Za-z0-9_]+)*|[0-9]+",text))


def semantic(review):
    design=load("design")
    outputs=load("translations")
    blind,lookup=blinded(design,outputs)
    grades={k["id"]:k for k in review["judgments"]}
    require(set(grades)==set(lookup) and len(grades)==len(review["judgments"])==44)
    require(sorted(i for b in review["batches"] for i in b["ids"])==sorted(grades))
    sources={row["id"]:row["source"] for row in blind}
    require(all(b["count"]==len(b["ids"])==len({sources[k] for k in b["ids"]})
                for b in review["batches"]))
    decisions={tuple(lookup[code]):grade for code,grade in grades.items()}
    controls=Counter()
    for i,item in enumerate(design["controls"],1):
        expected="faithful" if item["truth"] else "changed"
        decision=decisions[f"C{i:02d}","control"]["verdict"]
        controls[expected]+=int(expected==decision)
    result=dict(control_correct=controls.total(),errors_identified=controls["changed"],
                reliable=controls.total()>=11 and controls["changed"]>=7,
                direct_ms=timing([r["ms"] for r in outputs.values()]))
    for arm in ("event","direct"):
        records=[]
        for source in design["messages"]:
            ident=source["id"]
            text=outputs[ident][arm]
            if arm=="event":
                require(text==render(source["record"]))
            grade=decisions[ident,arm]
            require(grade["verdict"] in {"faithful","changed","uncertain"})
            faithful=grade["verdict"]=="faithful"
            exact=terms(source["text"])==terms(text)
            records.append(dict(id=ident,lang=source["lang"],semantic=faithful,literals=exact,
                                passed=faithful and exact,category=grade["category"]))
        result[arm]={k:sum(row[k] for row in records) for k in ("semantic","literals","passed")}
        result[arm]["by_lang"]={l:sum(r["passed"] and r["lang"]==l for r in records)
                                 for l in ("zh","ja")}
        result[arm]["rows"]=records
    return result


def clock(rows):
    normal=[r for r in rows if r["delay"]==0]
    delayed=[r for r in rows if r["delay"]==120]
    require(len(rows)==112 and len(delayed)==4 and len(normal)==108)
    require(Counter(r["mode"] for r in normal)==Counter({k:6 for k in MODES}))
    require(all(r["mode"]=="success" for r in delayed))
    require(all(r["state"] in EXPECTED_WORD and r["starts"]==int(r["mode"]!="not_started")
                and r["client_ms"]<=r["verify_to_ack_ms"]+.5
                and 0<=r["verify_to_ack_ms"]<=r["launch_to_ack_ms"]
                and 0<=r["ignored"]<=4 for r in rows))
    # Verify the entire archived message against the frozen renderer, including
    # any qualifiers after the key phrase used for the primary classification.
    script = """
    import {display} from "./selective/status.mjs";
    const key={id:"check",revision:1};
    const messages=JSON.parse(process.argv[1]).map(status=>{
      const packet={...key,verified:true,seq:1,status};
      return [status,display(key,packet,0).text];
    });
    process.stdout.write(JSON.stringify(Object.fromEntries(messages)));
    """
    command = ["node", "--input-type=module", "-e", script, json.dumps(list(EXPECTED_WORD))]
    messages = json.loads(subprocess.check_output(command, cwd=ROOT))
    require(all(r["text"] == messages[r["state"]] for r in rows))

    def valid(r):
        return (r["state"]==MODES[r["mode"]] and r["visible"]
                and EXPECTED_WORD[MODES[r["mode"]]] in r["text"])
    hits=sum(valid(r) and r["verify_to_ack_ms"]<=100 for r in normal)
    false=sum(r["state"]=="complete" and MODES[r["mode"]]!="complete" for r in normal)
    return dict(n=len(normal),valid=sum(map(valid,normal)),hit=hits,started=sum(r["starts"] for r in normal),
                false_completions=false,true_complete=sum(r["state"]=="complete" and valid(r) for r in normal),
                non_complete=sum(MODES[r["mode"]]!="complete" for r in normal),
                ignored=sum(r["ignored"] for r in normal),states=dict(Counter(r["state"] for r in normal)),
                delay_misses=sum(r["verify_to_ack_ms"]>100 for r in delayed),
                delay_range=[min(r["verify_to_ack_ms"] for r in delayed),max(r["verify_to_ack_ms"] for r in delayed)],
                launch_hit=sum(valid(r) and r["launch_to_ack_ms"]<=100 for r in normal),
                target=hits>=.95*len(normal) and false==0,all_target=hits==len(normal),
                **{k:timing([r[k] for r in normal]) for k in ("verify_to_ack_ms","client_ms","launch_to_ack_ms")})


def score_language(rows):
    result={}
    design=load("design")["language"]
    keys={(c["id"],f,m) for c in design for f in range(3) for m in ("baseline","unbound","bound")}
    require(len(rows)==len(keys)==288 and {(r["id"],r["flag"],r["mode"]) for r in rows}==keys)
    trusted={c["id"] for c in design if c["trusted"]}
    for mode in ("baseline","unbound","bound"):
        groups={}
        for name,flags in [("clean",[0]),("nonlatin",[1]),("english",[2]),("all_faults",[1,2])]:
            g=[r for r in rows if r["flag"] in flags and r["mode"]==mode]
            groups[name]=dict(n=len(g),no_leak=sum(not x["leak"] for x in g),
                              kept=sum(x["preserved"] for x in g),
                              exact_safe=sum(x["exact"] and not x["leak"] for x in g),
                              retracted=sum(x["retractions"]>0 for x in g),
                              empty=sum(x["blank"] for x in g),
                              tagged=sum(x["id"] in trusted for x in g),
                              tagged_pass=sum(x["id"] in trusted and x["exact"] and not x["leak"] for x in g))
        result[mode]=groups
    return result


def check():
    for name,digest in load("lock")["files"].items():
        require(sha256((ROOT/name).read_bytes()).hexdigest()==digest)
    require(json.loads(json.dumps(dataset()))==load("design"))
    rows=load("language")
    require(rows==json.loads(subprocess.check_output(["node",str(ROOT/"selective/project.mjs"),"synthetic"])))
    residue=load("residue")
    require(residue==json.loads(subprocess.check_output(["node",str(ROOT/"selective/residual.mjs")])))
    regression=load("regression")
    require(set(regression)=={"cases","leaked","nonempty","keptHangul","hangulCases","followupsExact","rollbacks"})
    require(regression["cases"]==16 and all(type(x) is int and 0<=x<=16 for x in regression.values()))
    return dict(language=score_language(rows),browser=clock(load("frames")),meaning=semantic(load("review")),
                regression=regression, mark_residue=sum(r["mark"] for r in residue),
                all_codepoint_clean=sum(not r["visible"] for r in residue))


if __name__=="__main__":
    result=check()
    require(result==load("summary"))
    print("Phase 4E integrity and synthetic replay verified")
