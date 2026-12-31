// Rerun from the repository root. No browser or model needed to check archived data.
import assert from "node:assert/strict";
import fs from "node:fs";
import {spawnSync} from "node:child_process";
import {fileURLToPath} from "node:url";
import {analyze,byPolicy,replay} from "./score.mjs";
import {policies} from "./guard.mjs";

const folder=new URL("../data/phase4a/",import.meta.url);
const read=name=>JSON.parse(fs.readFileSync(new URL(name,folder),"utf8"));
function compatibility(){
  const code=`
import json
from lab.corpus import read_cases
from lab.stream import MODES, schedule
for row in read_cases():
    if row["split"] != "test":
        continue
    for mode in MODES:
        if mode == "cancel":
            continue
        stream = schedule(row["text"], row["target"], mode)
        steps = [[e.kind, e.text] for e in stream if e.kind != "locale"]
        print(json.dumps([row, steps]))
`;
  const result=spawnSync(process.env.PYTHON??"python",["-B","-c",code],
    {cwd:fileURLToPath(new URL("../",import.meta.url)),encoding:"utf8",maxBuffer:32*1024*1024});
  if(result.error)throw result.error;
  assert.equal(result.status,0,result.stderr);
  const trials=result.stdout.trim().split(/\r?\n/).map(line=>{
    const [row,steps]=JSON.parse(line);
    row.ranges=row.protected;
    row.arms=Object.fromEntries(policies.map(p=>[p,replay(row,steps,p)]));
    return row;
  });
  const totals=byPolicy(trials);
  assert.equal(totals.eager.exposed,2160);
  assert.equal(totals.eager.clean,2448);
  assert.equal(totals.prefix.exposed,253);
  assert.equal(totals.prefix.transient,64);
  assert.equal(totals.prefix.cleanLost,108);
  return totals;
}

const primary=analyze(read("measured.json"));
const repeat=analyze(read("repeat.json"));
const {all,byMode,byKind,byTarget}=primary;
const replay2=compatibility();
const timing={};
for(const [mode,o] of Object.entries(repeat.byMode)){
  timing[mode]={};
  for(const [p,m] of Object.entries(o)){
    const {delay,decision,firstExposure,...counters}=m;
    for(const [key,n] of Object.entries(counters))assert.equal(n,byMode[mode][p][key]);
    timing[mode][p]={delay,decision,firstExposure};
  }
}
const summary={all,byMode,byTarget,byKind,frameMs:primary.frameMs,cpuUs:primary.cpuUs,
  corrections:primary.corrections,compatibility:replay2,
  repeat:{timing,frameMs:repeat.frameMs,cpuUs:repeat.cpuUs,corrections:repeat.corrections}};
if(process.argv[2]==="--write"){
  fs.writeFileSync(new URL("summary.json",folder),JSON.stringify(summary,null,2)+"\n",{flag:"wx"});
}else{
  assert.deepEqual(read("summary.json"),summary);
}
console.log("Two full measurements verified, 3,840 policy runs each. Phase 2 compatibility traces per policy: 4,608.");
for(const p of policies){
  const a=all[p],c=replay2[p];
  console.log(p,"prevented / empty / lost",a.prevented,a.preventedEmpty,a.cleanLost,
    "Phase 2 exposed / transient / lost",c.exposed,c.transient,c.cleanLost);
}
