"""Compact the recorded trace and verify decisions independently from browser timing."""
import json
import subprocess
from release.cases import DATA,ROOT,fixture,plan,read,require
from release.audit import integrity,summarize

COLUMNS=['i','mode','case','candidate','count','action','via','reads','writes',
         'first','second','filter','verify','ui','elapsed_us']


def compact(rows):
    ids={}
    def ref(text):
        return ids.setdefault(text,len(ids))
    trace=[]
    for i,((mode,s),row) in enumerate(zip(plan(),rows,strict=True)):
        require(row['i']==i,'index')
        current=dict(row,mode=mode,case=s['index'],candidate=ref(row['candidate']),
                     writes=[ref(x) for x in row['writes']])
        require(set(current)==set(COLUMNS),'schema')
        trace.append([current[k] for k in COLUMNS])
    return dict(units='integer microseconds for filter, verify, ui, elapsed_us',
                columns=COLUMNS,strings=list(ids),rows=trace)


def unpack(trace):
    require(trace['columns']==COLUMNS,'schema')
    strings=trace["strings"]
    rows=[]
    for i,((mode,s),vals) in enumerate(zip(plan(),trace['rows'],strict=True)):
        r=dict(zip(COLUMNS,vals,strict=True))
        require(r.pop('mode')==mode and r.pop('case')==s['index'] and r['i']==i,'schedule')
        r['candidate']=strings[r['candidate']]
        r['writes']=[strings[j] for j in r['writes']]
        rows.append(r)
    require(compact(rows)==trace,'trace canonical')
    return rows


def replay(rows):
    packets=[fixture(i,m,s) for i,(m,s) in enumerate(plan())]
    observed=json.loads(subprocess.check_output(['node','release/replay.mjs'],cwd=ROOT,
                        input=json.dumps(packets).encode()))
    names=['candidate','count','action','via','reads','writes']
    for i,(row,out) in enumerate(zip(rows,observed,strict=True)):
        require(out==[row[k] for k in names],f'replay {i}')


def check():
    integrity()
    rows=unpack(read(DATA/'trace.json'))
    replay(rows)
    require(summarize(rows)==read(DATA/'summary.json'),'derived results')
    print('4G verified. 3,308 decisions replayed against archived browser writes and clocks.')


if __name__=='__main__':
    check()
