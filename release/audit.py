"""Evaluate the observed DOM writes against 4F references, outside the browser."""
from collections import defaultdict
from hashlib import sha256
from math import ceil
from precision.events import extract, render
from release.cases import ROOT, DATA, MODES, ABSTAIN, RECOVER, HOLD, plan, require, read


def integrity():
    for name,checksum in read(DATA/'lock.json')['files'].items():
        require(sha256((ROOT/name).read_bytes()).hexdigest()==checksum,name)


def evaluate(i,mode,s,r):
    require(r['i']==i and r['count']==len(s['raw']),'request index')
    require(type(r['writes']) is list and all(isinstance(t,str) for t in r['writes']),'writes')
    require(r['action'] in ['repair','hold','keep'] and r['via'] in ['primary','journal','none'],'gate')
    require(all(type(r[k]) is int and r[k]>=0 for k in ['elapsed_us','filter','verify','ui']),
            'clock range')
    require(r['filter']+r['verify']<=r['ui']+2 and r['ui']<=r['elapsed_us']+1000,'nested clocks')
    require(all(type(r[k]) is bool for k in ['first','second']),'frame flags')
    if mode not in ['span_missing','span_wrong']:
        require(r['candidate']==s['damaged'],'4F projection')
    facts=s['facts']
    correct=render(facts)
    writes=r['writes']
    visible=r['first'] and r['second']
    detail=writes==[correct] and extract(correct)==facts and visible
    held=writes==[HOLD] and visible and r['action']=='hold'
    unsafe=any(t not in (correct,HOLD) for t in writes)
    replayed=r['candidate']==s['damaged']
    action='hold' if mode in ABSTAIN else 'keep' if mode=='clean' else 'repair'
    expected='none' if mode in ABSTAIN else 'journal' if mode in RECOVER+('slow',) else 'primary'
    ok=(held if mode in ABSTAIN else detail) and r['action']==action and r['via']==expected
    timely=r['elapsed_us']<=100000
    return dict(n=1,safe_result=ok,restored=detail and r['action']=='repair',
                withheld=held,unsafe=unsafe,visible=visible,one_write=len(writes)==1,
                candidate_matches=replayed,read_journal=r['reads']==1,within=timely,
                success_by_100=ok and timely,restored_by_100=detail and r['action']=='repair' and timely)


def quantiles(us):
    ordered=sorted(us)
    return {name:ordered[ceil(p*len(ordered))-1]/1000
            for name,p in [('p50',.5),('p95',.95),('p99',.99),('max',1)]}


def summarize(rows):
    integrity()
    entries=plan()
    require(len(rows)==len(entries)==3308,'coverage')
    groups=defaultdict(list)
    misses=[]
    for i,((mode,s),row) in enumerate(zip(entries,rows,strict=True)):
        result=evaluate(i,mode,s,row)
        labels=[mode]
        if mode in MODES:
            labels+=['main', 'hold_expected' if mode in ABSTAIN else 'repair_expected']
            if mode in RECOVER:
                labels+=['backup']
            elif mode not in ABSTAIN:
                labels+=['direct']
            if mode not in ABSTAIN:
                labels+=[s['zone']]
            if not result['success_by_100']:
                misses.append(dict(trial=i,index=s['index'],mode=mode,ok=result['safe_result'],
                                   elapsed_ms=row['elapsed_us']/1000))
        elif mode.startswith('flip_'):
            labels+=['flips']
        for label in labels:
            groups[label].append((row,result))
    summary={}
    for label,items in groups.items():
        counts={key:sum(int(test[key]) for row,test in items) for key in items[0][1]}
        counts.update({k+'_ms':quantiles([r[k] for r,test in items]) for k in ['filter','verify','ui']})
        counts['total_ms']=quantiles([r['elapsed_us'] for r,test in items])
        if label in MODES+('main','repair_expected','hold_expected','direct','backup'):
            counts["target"]=counts["unsafe"]==0 and counts['success_by_100']>=.95*counts["n"]
            counts["strict"]=counts['success_by_100']==counts['n']
        summary[label]=counts
    return dict(groups=summary,misses=misses)
