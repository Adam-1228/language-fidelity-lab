"""Frozen pre-measurement definitions for Phase 4F."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from math import ceil
import random
import re
import subprocess
from precision.corpus import ROOT, DATA, dataset, load
from precision.events import render, extract, contrasts

PROMPT = """Compare the source directly to the Korean candidate, without reverse translation. Evaluate meaning, not politeness or style. Preserve all facts, action order, exact timing and tense, quantities, retry limits (at most vs exactly), names, scope, status, negation and its condition. Missing or added material meaning is changed. If unsure choose uncertain. Return only one JSON array of STRINGS in order, one per item. Exactly three pipe-separated fields per string: id|verdict|concise specific Korean reason. verdict must be faithful, changed or uncertain. No other pipe symbols. Data follows.
"""


def require(value, name):
    if not value:
        raise ValueError(name)


def freeze_check():
    lock=load('lock')
    for path, digest in lock['files'].items():
        require(sha256((ROOT/path).read_bytes()).hexdigest()==digest,path)
    require(dataset()==load("design"), "input")
    english=load("english")
    require(len(english)==len({r["frame"] for r in english})==32,"size")
    for i,r in enumerate(english):
        require(r['frame'].count('|')==r['frame'].count('{}')==1 and r["term"].isascii()
                and r["role"]==["tech","label","path","citation"][i//8]
                and (i%8<2)==(r["term"]==r["intrusion"]),str(i))


def run():
    freeze_check()
    lines={m["id"]:render(m["record"]) for m in dataset()["messages"]}
    return json.loads(subprocess.check_output(["node","precision/replay.mjs"],cwd=ROOT,
                      input=json.dumps(lines).encode()))


def totals(rows):
    groups=defaultdict(list)
    for r in rows:
        groups[r["group"],r["arm"]].append(r)
    result=defaultdict(dict)
    for (group,arm),rs in groups.items():
        require(len({r["id"] for r in rs})==len(rs),"duplicate")
        result[group][arm]=dict(n=len(rs),unexposed=sum(not r['leak'] for r in rs),
              exact=sum(r['exact'] for r in rs),kept=sum(r['kept'] for r in rs),
              mark_leaks=sum(r['marks'] for r in rs),
              letter_leaks=sum(r['letters'] for r in rs),
              passed=sum(r['exact'] and not r['leak'] for r in rs),
              retracted=sum(r['drops']>0 for r in rs))
    return dict(result)


def numeric(text):
    return Counter(re.findall(r'[a-zA-Z]+(?:[._-][a-zA-Z]+)*|\d+',text))


def blind(rows, machine):
    # The final Korean text from the streaming arm is the candidate under review.
    candidates={r["id"]:r["shown"] for r in rows if r["group"]=="compound" and r["arm"]=="strict"}
    tests=[]
    for m in dataset()["messages"]:
        code=m["id"]
        tests.append((code,"event",m["source"],candidates[code]))
        tests.append((code,"free",m["source"],machine[code]["ko"]))
    for i,c in enumerate(dataset()["controls"],1):
        tests.append((f"C{i:02}","control",c["source"],c["ko"]))
    random.Random(406).shuffle(tests)
    groups=[[] for _ in range(4)]
    codes={}
    for i,(ident,arm,source,candidate) in enumerate(tests,1):
        key=f"P{i:02}"
        codes[key]=(ident,arm)
        allowed=[g for g in groups if all(t["source"]!=source for t in g)]
        min(allowed,key=len).append(dict(id=key,source=source,korean=candidate))
    return groups,codes


def audit(rows, machine, review):
    groups,codes=blind(rows,machine)
    require(review['batches']==[[r['id'] for r in group] for group in groups],"blind")
    require(review['prompt']==PROMPT,"prompt")
    require(len(review["answers"])==len(codes)==44,"total answers")
    graded={}
    for row in review["answers"]:
        k=codes[row["id"]]
        require(k not in graded and row["verdict"] in ("faithful","changed","uncertain")
                and row["reason"].strip(),"review")
        graded[k]=row
    controls=Counter()
    for i,t in enumerate(dataset()["controls"],1):
        expected="faithful" if t["truth"] else "changed"
        controls[expected]+=int(graded[f"C{i:02}","control"]["verdict"]==expected)
    results={}
    selected={r["id"]:r for r in rows if r["group"]=="compound" and r["arm"]=="strict"}
    changes=Counter()
    accepted=0
    for mid in ("event","free"):
        outcomes=[]
        for m in dataset()["messages"]:
            code=m["id"]
            txt=selected[code]["shown"] if mid=="event" else machine[code]["ko"]
            g=graded[code,mid]
            faithful=g["verdict"]=="faithful"
            lit=numeric(m["source"])==numeric(txt)
            checked=dict(id=code,judge=faithful,literals=lit,passed=faithful and lit)
            if mid=="event":
                rec=m["record"]
                same=extract(txt)==rec
                checked.update(fields=same,full=checked["passed"] and same and not selected[code]["leak"])
                for dim,other in contrasts(rec):
                    require(other!=render(rec),"empty counterfactual")
                    changes[dim]+=int(extract(other)!=rec)
                for field in rec:
                    try:
                        render({k:v for k,v in rec.items() if k!=field})
                        accepted+=1
                    except ValueError:
                        pass
            outcomes.append(checked)
        results[mid]={k:sum(r[k] for r in outcomes) for k in outcomes[0] if k!='id'}
        results[mid]["rows"]=outcomes
    results["controls"]=dict(correct=controls.total(),flips=controls["changed"],
                             usable=controls.total()>=11 and controls["changed"]>=7)
    results["contrasts"]=dict(changes)
    results["incomplete_accepted"]=accepted
    values=sorted(m["ms"] for m in machine.values())
    require(len(values)==16 and all(0<v<1e6 for v in values),"duration")
    results["free_p50_ms"]=values[ceil(len(values)*.5)-1]
    return results
