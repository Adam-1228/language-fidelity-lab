"""Construct test envelopes from the 4F fixtures. References stay in the scorer."""
from collections import Counter
from hashlib import sha256
import json
import random
from precision.corpus import ROOT
from precision.events import render, contrasts

DATA=ROOT/'data/phase4g'
BASE=ROOT/'data/phase4f'
FIELDS=('file','first','second','when','count','limit','veto')
DIRECT=('intact','span_missing','span_wrong')
RECOVER=('primary_missing','partial','changed','stale','other_job')
ABSTAIN=('unavailable','unresolved','both_wrong','pin_missing','pin_wrong')
MODES=DIRECT+RECOVER+ABSTAIN
HOLD='작업 정보를 확인할 수 없어 상세 안내를 보류했어.'


def read(path):
    return json.loads(path.read_bytes())


def require(ok,label):
    if not ok:
        raise ValueError(label)


def digest(record):
    values=[record[k] for k in ('job','revision','seq')]
    values.extend(record['fields'][k] for k in FIELDS)
    return sha256(json.dumps(values,separators=(',',':')).encode()).hexdigest()


def subjects():
    records={m['id']:m['record'] for m in read(BASE/'design.json')['messages']}
    failed=read(BASE/'positions.json')['failures']
    require(len(failed)==244 and len(set(x[-1] for x in failed))==58,'cohort')
    require(Counter(x[3] for x in failed)=={'file':218,'number':26},'strata')
    subjects=[]
    for index,(code,kind,gap,zone,damaged) in enumerate(failed):
        facts=records[code]
        line=render(facts)
        add={'mark-first':'\u0301OK','mark-last':'OK\u0301'}[kind]
        offset=line.index(facts['file'])
        raw=line[:gap]+add+line[gap:]
        start=offset+(len(add) if gap<=offset else 0)
        subjects.append(dict(code=code,raw=raw,start=start,zone=zone,damaged=damaged,
                             facts=facts,index=index))
    return records,subjects


def change(r,index):
    options=[{'file':'other.txt'}, {'first':r['second'],'second':r['first']},
             {'when':-r['when'] or -1}, {'count':r['count']+1}, {'limit':not r['limit']},
             {'veto':'error' if r['veto']!='error' else 'cancel'}]
    return r|options[index%len(options)]


def plan():
    records,samples=subjects()
    entries=[(mode,r) for r in samples for mode in MODES]
    for code,facts in records.items():
        line=render(facts)
        for mode,raw in [('clean',line),*[(f'flip_{k}',s) for k,s in contrasts(facts)]]:
            entries.append((mode,dict(code=code,raw=raw,start=raw.index(facts['file']),
                                      zone='control',damaged=raw,facts=facts,index=-1)))
        sample=next(x for x in samples if x['code']==code)
        entries.append(('bad_authority',sample))
    for i in (0,64,128,192):
        for mode in ['slow','flash']:
            entries.append((mode,samples[i]))
    random.Random(407).shuffle(entries)
    return entries


def fixture(i,mode,s):
    r=s['facts']
    key=dict(job=f"job-{i+1}",revision=3,seq=17)
    span=dict(id=key['job'],revision=key['revision'],origin='host',role='path',
              start=s['start'],value=r['file'])
    trusted=key|dict(fields=r)
    changed=key|dict(fields=change(r,s['index']))
    primary=journal=trusted
    anchor=digest(trusted)
    if mode=='span_missing':
        span=None
    elif mode=='span_wrong':
        span=span|dict(value="other.txt")
    elif mode in ('primary_missing','slow'):
        primary=None
    elif mode=='partial':
        omit=FIELDS[s['index']%len(FIELDS)]
        primary=key|dict(fields={k:v for k,v in r.items() if k!=omit})
    elif mode=='changed':
        primary=changed
    elif mode=='other_job':
        primary=trusted|dict(job='unrelated')
    elif mode=='stale':
        primary=trusted|({'revision':2} if s['index']%2 else {'seq':16})
    elif mode=='unavailable':
        primary=journal=None
    elif mode=='unresolved':
        primary,journal=changed,None
    elif mode=='both_wrong':
        primary=journal=changed
    elif mode=='pin_missing':
        anchor=None
    elif mode=='pin_wrong':
        anchor=digest(changed)
    elif mode=='bad_authority':
        primary=journal=key|dict(fields=r|dict(count=r['count']+1))
        anchor=digest(primary)
    request=dict(key=key,raw=s['raw'],span=span,flash=mode=='flash')
    return request,anchor,primary,journal
