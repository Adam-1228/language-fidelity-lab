"""Separate sensitivity analysis. Never replace the original scheduled observations."""
from release.audit import integrity, evaluate, quantiles
from release.cases import ROOT,require,subjects
from release.measure import run
from precision.corpus import save


def pairs():
    _,cases=subjects()
    for i in range(8):
        code=f'S{i+1:02}'
        sample=next(s for s in cases if s['code']==code and
                    s['zone']==('number' if i%2 else 'file'))
        yield [('intact',sample)]*2


def analyze(groups):
    integrity()
    stats={}
    for position in (0,1):
        times=[]
        successes=0
        for batch,planned in zip(groups,pairs(),strict=True):
            require(len(batch)==2,'two trials')
            mode,s=planned[position]
            r=batch[position]
            v=evaluate(position,mode,s,r)
            successes+=v['safe_result']
            times.append(r['elapsed_us'])
        stats['second' if position else 'first']=dict(n=len(times),safe=successes,
              within=sum(t<=100000 for t in times),us=times,ms=quantiles(times))
    return stats


if __name__=='__main__':
    integrity()
    path=ROOT/'work/phase4g/startup.json'
    require(not path.exists(),'new trace only')
    batches=[run(batch) for batch in pairs()]
    save(path,batches)
    print(analyze(batches))
