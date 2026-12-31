import assert from "node:assert/strict";
import {policies,createClient} from "./guard.mjs";
import {fixtures,schedules,events,lengthOf} from "./fixtures.mjs";

export function stats(values){
  const clean=values.filter(Number.isFinite).sort((a,b)=>a-b);
  const n=clean.length;
  if(!n)return {n,p50:null,p95:null};
  return {n,p50:(clean[Math.floor((n-1)/2)]+clean[Math.floor(n/2)])/2,
          p95:clean[Math.ceil(.95*n)-1]};
}
export function summarize(trials){
  const bad=trials.filter(t=>t.drift).map(t=>t.metrics);
  const valid=trials.filter(t=>!t.drift).map(t=>t.metrics);
  const protectedRows=trials.filter(t=>!t.drift&&t.ranges.length);
  const leaks=bad.filter(m=>m.peak>0);
  return {
    faults:bad.length,prevented:bad.length-leaks.length,exposed:leaks.length,
    preventedEmpty:bad.filter(m=>!m.peak&&m.finalEmpty).length,
    transient:leaks.filter(m=>m.final===0).length,
    exposedCharacters:leaks.reduce((sum,m)=>sum+m.peak,0),
    finalLeaks:bad.filter(m=>m.final>0).length,
    neverRejected:bad.filter(m=>!m.rejected).length,
    clean:valid.length,cleanLost:valid.filter(m=>!m.exact).length,
    protected:protectedRows.length,protectedLost:protectedRows.filter(t=>t.metrics.literalLost).length,
    delay:stats(valid.filter(m=>m.exact).map(m=>m.firstMs)),
    decision:stats(bad.filter(m=>m.rejected).map(m=>m.decisionMs)),
    firstExposure:stats(leaks.map(m=>m.firstExposureMs))
  };
}

export function byPolicy(rows){
  return Object.fromEntries(policies.map(p=>[p,summarize(rows.map(r=>({...r,metrics:r.arms[p]})))]));
}
export function byField(rows,key){
  return Object.fromEntries([...new Set(rows.map(r=>r[key]))].map(k=>[k,byPolicy(rows.filter(r=>r[key]===k))]));
}

// Check all frame-independent measurements by replaying the exact same input in Node.
export function replay(row,steps,policy){
  const c=createClient(policy,{target:row.target,ranges:row.ranges});
  let peak=0,final=0,body="",rejected=false;
  for(const [kind,text] of steps){
    const d=c.accept(kind,text);
    body=d.text;
    assert.ok(row.text.startsWith(body));
    rejected||=d.blocked;
    if(row.drift){
      const [a,b]=row.drift;
      final=Math.max(0,Math.min(lengthOf(body),b)-a);
      peak=Math.max(peak,final);
    }
  }
  assert.equal(c.raw,row.text);
  return {finalEmpty:body.length===0,peak,final,exact:body===row.text,rejected,
          literalLost:row.ranges.some(([a,b])=>lengthOf(body)<b)};
}

export function analyze(report){
  const mapping=new Map(fixtures().map(row=>[row.id,row]));
  const ids=new Set();
  const trials=report.records.map(record=>{
    const row=mapping.get(record.id),mode=record.mode;
    const id=record.id+"@"+mode;
    assert.ok(row && Object.hasOwn(schedules,mode) && !ids.has(id));
    ids.add(id);
    const arms={};
    for(const p of policies){
      const m=record.arms[p];
      const check=replay(row,events(row.text,mode),p);
      for(const key of ["peak","final","exact","rejected","literalLost"])assert.equal(m[key],check[key],id+" "+p+" "+key);
      // Empty final output is reconstructed from the matching deterministic policy.
      arms[p]={...m,finalEmpty:check.finalEmpty};
      if(row.drift && m.rejected)assert.ok(Number.isFinite(m.decisionMs)&&m.decisionMs>=0);
      if(m.exact && !row.drift)assert.ok(Number.isFinite(m.firstMs) && m.firstMs>=0);
      if(m.peak)assert.ok(Number.isFinite(m.firstExposureMs));
    }
    return {...row,...record,arms};
  });
  assert.equal(ids.size,mapping.size*Object.keys(schedules).length);
  assert.ok(report.meta.controlsIntact && report.meta.originalsIntact);
  assert.equal(report.meta.frames,report.meta.periods.length);
  assert.ok(report.meta.periods.every(n=>n>0));
  assert.equal(report.corrections.length,2);
  for(const [i,c] of report.corrections.entries()){
    assert.deepEqual(c.order,policies);
    assert.equal(c.wait,[1370,1610][i]);
    assert.equal(c.append,i===1);
    assert.deepEqual(c.first,[true,false,false,false]);
    assert.deepEqual(c.remains,[c.append,false,false,false]);
    assert.ok(Number.isFinite(c.elapsed)&&c.elapsed>=c.wait-1);
  }
  const summary={
    all:byPolicy(trials),byMode:byField(trials,"mode"),byTarget:byField(trials,"target"),
    byKind:byField(trials,"kind"),
    cpuUs:Object.fromEntries(policies.map(p=>[p,stats(report.compute[p].times)])),
    frameMs:stats(report.meta.periods),corrections:report.corrections
  };
  return summary;
}
