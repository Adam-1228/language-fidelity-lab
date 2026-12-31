import assert from "node:assert/strict";
import {events,schedules} from "../injection/fixtures.mjs";
import {stats} from "../injection/score.mjs";
import {screen} from "./detect.mjs";
import {output,strategies} from "./repair.mjs";
import {cases} from "./scenarios.mjs";
import {diagnostics,decode} from "./audit.mjs";
import {isDeepStrictEqual} from "node:util";

function offline(r,mode){
  let raw="",blocked=false,terminal=false;
  const states=Object.fromEntries(strategies.map(k=>[k,{leak:false,body:""}]));
  for(const [kind,text] of events(r.raw,mode)){
    terminal=kind!=="delta";
    raw=terminal?text:raw+text;
    const d=screen({target:r.target,ranges:r.ranges},raw,terminal);
    if(blocked)assert.ok(d.blocked,"unstable decision");
    blocked||=d.blocked;
    for(const method of strategies){
      // Late arrival changes clocks only for these monotonically rejected messages.
      const v=output(method,r.target,d,terminal,raw,r.event,r.binding);
      states[method].leak||=!!v.body&&!v.recovered;
      states[method].body=v.body;
    }
  }
  assert.equal(raw,r.raw);
  return {blocked,states};
}

function summarize(rows){
  return Object.fromEntries(strategies.map(p=>{
    const items=rows.map(r=>r.arms[p]);
    const exact=items.filter(t=>t.match);
    const measured=exact.filter(t=>t.sinceBlock!==null);
    const safe=exact.filter(t=>!t.leak);
    const onTime=x=>x.nextFrame&&x.sinceBlock<=100;
    return [p,{n:items.length,exposed:items.filter(t=>t.leak).length,
      empty:items.filter(t=>!t.body).length,faithful:exact.length,
      faithfulUnexposed:safe.length,
      immediate:measured.filter(onTime).length,immediateUnexposed:measured.filter(t=>onTime(t)&&!t.leak).length,
      safe100:safe.filter(t=>t.sinceInput<=100).length,
      input:stats(exact.map(t=>t.sinceInput)),blocked:stats(measured.map(t=>t.sinceBlock))}];
  }));
}

export function analyzeRun(report){
  const base=cases();
  const ref=new Map(base.map(r=>[r.id,r]));
  const indices=new Set();
  assert.equal(report.rawRetained,true);
  assert.equal(report.probe.actions,0);
  assert.equal(report.probe.items.length,4);
  assert.deepEqual(report.surface.buttons,report.probe.items.map(v=>v.action));
  assert.deepEqual(report.surface.text,[true,true,true,true]);
  assert.deepEqual(report.surface.fields,[true,true,true,true]);
  for(const sample of report.probe.items){
    const r=ref.get(sample.id);
    assert.deepEqual(decode(r.target,sample.body),r.truth);
  }
  const evaluated=report.records.map(record=>{
    const {id,mode,blockMs}=record;
    assert.ok(!indices.has(id+mode)&&ref.has(id)&&Object.hasOwn(schedules,mode));
    indices.add(id+mode);
    const r=ref.get(id),check=offline(r,mode);
    assert.equal(blockMs!==null,check.blocked);
    if(check.blocked)assert.ok(Number.isFinite(blockMs)&&blockMs>=0);
    const arms={};
    for(const p of strategies){
      const t=record.arms[p];
      assert.equal(t.body,check.states[p].body);
      assert.equal(t.leak,check.states[p].leak);
      const match=isDeepStrictEqual(decode(r.target,t.body),r.truth);
      assert.equal(t.sinceInput!==null,match);
      if(match)assert.ok(Number.isFinite(t.sinceInput)&&t.sinceInput>=0);
      if(t.sinceBlock!==null){
        assert.ok(match&&check.blocked&&p!=="event"&&Number.isFinite(t.sinceBlock)&&t.sinceBlock>=0);
        assert.ok(Math.abs(t.sinceBlock+blockMs-t.sinceInput)<0.003);
        if(p==="late")assert.ok(t.sinceBlock>=119.9);
      }else assert.ok(!(match&&check.blocked&&p!=="event"));
      if(t.nextFrame)assert.ok(t.sinceBlock!==null);
      arms[p]={...t,match};
    }
    return {target:r.target,mode,arms,kind:r.truth.kind,blockMs};
  });
  assert.equal(indices.size,base.length*Object.keys(schedules).length);
  const group=key=>Object.fromEntries([...new Set(evaluated.map(r=>r[key]))].map(k=>[k,summarize(evaluated.filter(r=>r[key]===k))]));
  return {all:summarize(evaluated),byMode:group("mode"),byTarget:group("target"),
    byKind:group("kind"),blocked:stats(evaluated.map(x=>x.blockMs)),frames:stats(report.intervals),
    diagnostics:diagnostics(base),probe:report.surface};
}
