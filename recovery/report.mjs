import fs from "node:fs";
import path from "node:path";
import assert from "node:assert/strict";
import {cases} from "./scenarios.mjs";
import {analyzeRun} from "./score.mjs";

const data=name=>JSON.parse(fs.readFileSync(new URL("../data/phase4b/"+name+".json",import.meta.url)));
const results=data("results");
const primary=data("measured");
assert.deepEqual(analyzeRun(primary),results.first);
const asMap=Object.fromEntries(primary.records.filter(r=>r.mode==="point").map(r=>[r.id,r]));
const demo=cases().filter(r=>r.id.endsWith("-1")).map(({id,target,from,raw,truth})=>{
  const sample=asMap[id];
  return {target,from,raw,kind:truth.kind,react:sample.arms.react,event:sample.arms.event,
    late:sample.arms.late,text:sample.arms.text};
});
const input=JSON.stringify({demo,results,classification:data("classification")}).replaceAll("<","\\u003c");
const html=fs.readFileSync(new URL("report.html",import.meta.url),"utf8").replace("/*DATA*/",()=>"const db="+input+";");
const out=path.resolve(process.argv[2]??"work/phase4b-dashboard.html");
fs.mkdirSync(path.dirname(out),{recursive:true});
fs.writeFileSync(out,html,{flag:"wx"});
console.log(out);
