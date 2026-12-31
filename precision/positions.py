"""Additional position sweep. No change to the preregistered filter or scores."""
import json
import subprocess
from collections import Counter
from precision.corpus import ROOT, DATA, load, save
from precision.events import render, extract
from precision.study import freeze_check, require


def sweep():
    freeze_check()
    facts={m["id"]:m["record"] for m in load("design")["messages"]}
    inputs=[dict(id=code,file=rec['file'],line=render(rec)) for code,rec in facts.items()]
    rows=json.loads(subprocess.check_output(["node","precision/positions.mjs"],cwd=ROOT,
                    input=json.dumps(inputs).encode()))
    expected={(r["id"],kind,p) for r in inputs for kind in ("mark-first","mark-last")
              for p in range(len(r["line"])+1)}
    require(len(expected)==len(rows) and expected=={(r['id'],r['kind'],r['gap']) for r in rows},
            'missing insertion point')
    stats={}
    failed=[]
    for row in rows:
        code=row["id"]
        record=facts[code]
        line=render(record)
        index=line.index(record['file'])
        gap=row["gap"]
        zone=('file' if index<gap<index+len(record['file']) else
              'number' if line[gap:gap+1].isdigit() else 'other')
        require(row['zone']==zone,'zone')
        ok=row["shown"]==line and not row["leaked"]
        matches=extract(row["shown"])==record
        if not ok:
            failed.append([code,row["kind"],gap,zone,row["shown"]])
        for key in ['total',row['kind'],zone,row['kind']+'/'+zone,code]:
            bucket=stats.setdefault(key,Counter())
            bucket.update(dict(n=1,pass_exact=int(ok),leak=int(row["leaked"]),
                               retract=int(row['drops']>0),fields_match=int(matches),
                               missed_by_fields=int(not ok and matches)))
    return dict(conditions=stats,failures=failed)


if __name__=='__main__':
    res=sweep()
    save(DATA/'positions.json',res)
    for k,v in res["conditions"].items():
        if not k.startswith("S"):
            print(k,dict(v))
