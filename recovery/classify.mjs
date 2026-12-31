import fs from "node:fs";
import assert from "node:assert/strict";
import {spawnSync} from "node:child_process";
import {fileURLToPath} from "node:url";
import {fixtures,events,schedules} from "../injection/fixtures.mjs";
import {decide} from "../injection/guard.mjs";
import {screen} from "./detect.mjs";
import {makeRows,pairs} from "./items.mjs";

const folder=new URL("../data/phase4b/",import.meta.url);
const {labels}=JSON.parse(fs.readFileSync(new URL("names.json",folder)));
const names=labels.map(({pair:[ja,zh]})=>[["表示名は",ja,"です。"],["显示名称为",zh,"。"]]);
const select=r=>["ja","zh"].includes(r.target)&&(!r.drift||["ja","zh"].includes(r.source??r.other));
const py=`
import json
from lab.corpus import read_cases
from lab.stream import MODES, schedule
for r in read_cases():
    if r["split"] == "test":
        r["ranges"] = r["protected"]
        streams = [[[s.kind, s.text] for s in schedule(r["text"], r["target"], m)
                    if s.kind != "locale"] for m in MODES if m != "cancel"]
        print(json.dumps([r, streams]))
`;
const res=spawnSync(process.env.PYTHON??"python",["-B","-c",py],{encoding:"utf8",
  cwd:fileURLToPath(new URL("../",import.meta.url)),maxBuffer:32*1024*1024});
if(res.error)throw res.error;
assert.equal(res.status,0,res.stderr);
const earlier=res.stdout.trim().split(/\r?\n/).map(line=>JSON.parse(line));
const input=rows=>rows.map(row=>[row,Object.keys(schedules).map(m=>events(row.text,m))]);
const checks={prior:(ctx,t,end)=>decide("window",ctx,t,end),new:screen};
function trial(r,step,policy){
  const config={target:r.target,ranges:r.ranges};
  let visible="",raw="",leaked=false,closed=false,reason="";
  for(const [kind,payload] of step){
    if(closed)continue;
    if(kind==="disconnect"){visible=raw="";continue;}
    closed=kind!=="delta";
    raw=closed?payload:raw+payload;
    const state=checks[policy](config,raw,closed);
    visible=state.text;
    assert.ok(r.text.startsWith(visible));
    if(r.drift&&Array.from(visible).length>r.drift[0])leaked=true;
    if(state.blocked)reason=state.reason||"legacy";
  }
  assert.equal(raw,r.text);
  return {id:r.id,target:r.target,kind:r.kind,bad:!!r.drift,hasSpan:!!r.ranges.length,
    spanLost:r.ranges.some(([,b])=>Array.from(visible).length<b),
    leaked,exact:visible===raw,reason};
}
function count(rows){
  const bad=rows.filter(r=>r.bad),good=rows.filter(r=>!r.bad),protectedGood=good.filter(r=>r.hasSpan);
  return {faults:bad.length,exposed:bad.filter(r=>r.leaked).length,prev:bad.filter(r=>!r.leaked).length,
    clean:good.length,lost:good.filter(r=>!r.exact).length,protected:protectedGood.length,
    spanLost:protectedGood.filter(r=>r.spanLost).length};
}
function summarize(items){
  const results={};
  for(const p of Object.keys(checks)){
    const rows=items.flatMap(([r,steps])=>steps.map(s=>trial(r,s,p)));
    const group=key=>Object.fromEntries(Array.from(new Set(rows.map(r=>r[key])),v=>[v,count(rows.filter(r=>r[key]===v))]));
    results[p]={all:count(rows),byTarget:group("target"),byKind:group("kind"),
      missedIds:[...new Set(rows.filter(r=>r.leaked).map(r=>r.id))],
      lostIds:[...new Set(rows.filter(r=>!r.bad&&!r.exact).map(r=>r.id))]};
  }
  return results;
}
const all=fixtures();
const result={development:summarize(input(all.filter(select))),regression:summarize(input(all)),
  phase2:summarize(earlier),progress:summarize(input(makeRows(pairs))),terms:summarize(input(makeRows(names,true)))};
assert.equal(result.development.prior.all.prev,69);
assert.equal(result.regression.prior.all.lost,36);
assert.equal(result.phase2.prior.all.spanLost,81);
const out=new URL("classification.json",folder);
if(process.argv.includes("--write"))fs.writeFileSync(out,JSON.stringify(result,null,2)+"\n",{flag:"wx"});
else assert.deepEqual(result,JSON.parse(fs.readFileSync(out)));
for(const [k,o] of Object.entries(result)){
  console.log(k,...Object.values(o).map(({all:t})=>[t.prev,t.faults,t.lost,t.clean,t.spanLost,t.protected]));
}
