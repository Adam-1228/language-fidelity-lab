import {test} from "node:test";
import assert from "node:assert/strict";
import {fixtures,events,schedules} from "../injection/fixtures.mjs";
import {policies,createClient} from "../injection/guard.mjs";
import {readFileSync} from "node:fs";
import {summarize,analyze} from "../injection/score.mjs";

test("correct counts, valid spans, every direction and alternate deliveries",()=>{
  const rows=fixtures();
  assert.equal(rows.length,320);
  assert.equal(new Set(rows.map(r=>r.id)).size,320);
  assert.equal(rows.filter(r=>r.drift).length,192);
  const pairs=new Set(rows.filter(r=>r.drift).map(r=>r.target+r.source));
  assert.equal(pairs.size,12);
  for(const row of rows){
    for(const [a,b] of row.ranges){
      assert.ok(b>a && b<=Array.from(row.text).length);
      if(row.drift)assert.ok(b<=row.drift[0]);
    }
    for(const mode of Object.keys(schedules)){
      for(const p of policies){
        const c=createClient(p,{target:row.target,ranges:row.ranges});
        let state;
        for(const [kind,text] of events(row.text,mode)){
          state=c.accept(kind,text);
          assert.ok(row.text.startsWith(state.text));
        }
        assert.equal(c.raw,row.text);
        assert.equal(c.accept("complete","stale").text,state.text);
      }
    }
  }
});
test("transient exposure differs from final-only error, clean refusal excluded from delay",()=>{
  const good={drift:null,ranges:[],metrics:{peak:0,final:0,exact:true,firstMs:5}};
  const lost={drift:null,ranges:[[0,4,"code"]],metrics:{peak:0,final:0,exact:false,literalLost:true,firstMs:90}};
  const error={drift:[1,2],ranges:[],metrics:{peak:1,final:0,exact:false,rejected:true,decisionMs:25}};
  const out=summarize([good,lost,error]);
  assert.equal(out.exposed,1);
  assert.equal(out.transient,1);
  assert.equal(out.cleanLost,1);
  assert.equal(out.protectedLost,1);
  assert.equal(out.delay.p95,5);
  assert.equal(out.decision.p50,25);
});

const archive=()=>JSON.parse(readFileSync(new URL("../data/phase4a/measured.json",import.meta.url),"utf8"));
test("report empty prevention and locate the shared-script failures",()=>{
  const report=archive();
  const s=analyze(report);
  assert.equal(s.all.window.preventedEmpty,261);
  const lookup=new Map(fixtures().map(row=>[row.id,row]));
  const pair=report.records.filter(r=>{
    const row=lookup.get(r.id);
    return ["jazh","zhja"].includes(row.source+row.target);
  });
  assert.equal(pair.length,96);
  assert.equal(pair.filter(r=>r.arms.window.peak>0).length,s.all.window.exposed);
  const nouns=pair.filter(r=>lookup.get(r.id).kind==="inline");
  assert.equal(nouns.length,24);
  assert.ok(nouns.every(r=>r.arms.window.peak>0));
  assert.equal(s.byKind.sdk.window.cleanLost,36);
  assert.equal(s.byKind.sdk.window.cleanLost,s.all.window.cleanLost);
});
test("reject duplicate observations, invalid clocks and a changed approval control",()=>{
  const report=archive();
  const bad=archive();
  bad.records[1]=bad.records[0];
  assert.throws(()=>analyze(bad));
  report.records[0].arms.eager.firstMs=-1;
  assert.throws(()=>analyze(report));
  report.records[0].arms.eager.firstMs=0;
  report.meta.controlsIntact=false;
  assert.throws(()=>analyze(report));
});
