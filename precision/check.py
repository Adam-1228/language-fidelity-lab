"""Offline audit of Phase 4F. No model, network, or transcript access."""
from collections import Counter
from precision.corpus import load, dataset
from precision.study import run, totals, audit, blind, require

SIZES = dict(clean=160, english=160, origin=160, control=24, cluster=288,
             replay=128, compound=48, **{'replay-clean':64})


def english_slices(rows):
    """Paired diagnostics. Score stale bindings under an alternate legitimate intent."""
    out = {}
    clean = {f'E{i:02}':item['frame'].replace('|','').replace('{}',item['term'])
             for i,item in enumerate(load('english'),1)}
    for arm in ('old-bare','old','context','hybrid','strict'):
        cases = [r for r in rows if r['group']=='english' and r['arm']==arm]
        require([r['id'] for r in cases]==list(clean),'arm order')
        scores = [int(r['exact'] and not r['leak']) for r in cases]
        out[arm] = dict(
            by_role=[sum(scores[i:i+8]) for i in range(0,32,8)],
            by_insertion=[sum(x for i,x in enumerate(scores) if i%8//2==j) for j in range(4)])
    for arm in ('stale','forged'):
        cases = [r for r in rows if r['group']=='origin' and r['arm']==arm]
        out[arm] = dict(unchanged_if_legitimate=sum(r['shown']==clean[r['id']] for r in cases),
                        latin_exposed=sum(r['letters'] for r in cases))
    return out


def check():
    rows = run()
    require(Counter(r['group'] for r in rows)==SIZES,'coverage')
    require(rows==load('streams'),'frozen stream replay')
    machine,review = load('machine'),load('review')
    groups,_ = blind(rows,machine)
    require(len(groups)==4 and all(len({r['source'] for r in g})==len(g) for g in groups),
            'blind separation')
    require(set(machine)=={m['id'] for m in dataset()['messages']},'forward set')
    require(len(review['usage'])==len(groups) and all(n>0 for n in review['usage']),'usage')
    return dict(streams=totals(rows),breakdown=english_slices(rows),
                meaning=audit(rows,machine,review))


if __name__=='__main__':
    require(check()==load('summary'),'derived summary')
    print('Phase 4F verified. Replayed 1,032 streams and recomputed semantic checks.')
