// Build a portable viewer with no network dependencies.
import fs from "node:fs";
import path from "node:path";
import {analyze} from "./score.mjs";
import {fixtures} from "./fixtures.mjs";
import assert from "node:assert/strict";

const read=name=>fs.readFileSync(new URL(name,import.meta.url),"utf8");
const data=name=>JSON.parse(read("../data/phase4a/"+name+".json"));
const summary=data("summary");
const records=data("measured");
const first=analyze(records);
for(const k of ["all","byMode","byKind","byTarget"])assert.deepEqual(summary[k],first[k]);
const cases=new Map(fixtures().map(row=>[row.id,row]));
const groups={};
for(const mode of Object.keys(summary.byMode)){
  const trials=records.records.filter(t=>t.mode===mode);
  const jp=trials.filter(t=>{
    const x=cases.get(t.id);
    return ["zhja","jazh"].includes(x.source+x.target);
  });
  const inline=jp.filter(t=>cases.get(t.id).kind==="inline");
  const count=rr=>[rr.filter(t=>!t.arms.window.peak).length,rr.length];
  groups[mode]={pair:count(jp),nouns:count(inline)};
}
const client=["guard","fixtures","viewer"].map(n=>read(n+".mjs")
  .replace(/^import .*$/gm,"").replace(/^export /gm,"")).join("\n");
const payload=JSON.stringify({summary,groups}).replaceAll("<","\\u003c");
assert.ok(!/<\/script/i.test(client));
const html=read("viewer.html").replace("/*LAB*/",()=>"const study="+payload+";\n"+client);
const out=path.resolve(process.argv[2]??"work/phase4a-report.html");
fs.mkdirSync(path.dirname(out),{recursive:true});
fs.writeFileSync(out,html,{flag:"wx"});
console.log("Wrote",out);
