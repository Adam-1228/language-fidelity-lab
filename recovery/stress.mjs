import fs from "node:fs";
import assert from "node:assert/strict";
import {cases} from "./scenarios.mjs";
import {checkedPacket} from "./binding.mjs";
import {pairs,makeRows} from "./items.mjs";
import {events,schedules} from "../injection/fixtures.mjs";
import {screen} from "./detect.mjs";

// Construct a simulated receipt before injecting faults. Receipts only cover
// request-side information, with no completion count or success flag.
let accepted=0,wrongFile=0,wrongTotal=0,wrongState=0;
for(const r of cases()){
  const receipt=Object.freeze({...r.binding,file:r.event.facts.file,total:r.event.facts.total});
  const check=changed=>checkedPacket(receipt,{...r.event,facts:{...r.event.facts,...changed}})!==null;
  if(check({}))accepted++;
  if(check({file:"other.csv"}))wrongFile++;
  if(check({total:9999}))wrongTotal++;
  const invented=r.event.facts.kind==="complete"?{kind:"failed",done:0}:{kind:"complete",done:receipt.total};
  if(check(invented))wrongState++;
}
const terms=makeRows(pairs).filter(t=>t.kind==="acronym");
let restored=0,controls=0,leaked=0;
for(const row of terms){
  const start=Array.from(row.text.split("DNS")[0]).length;
  // Known typed acronym only. The new foreign text is appended outside its bounds.
  const config={target:row.target,ranges:[[start,start+3,"tool_literal"]]};
  for(const mode of Object.keys(schedules)){
    for(const fault of ["","STOP"]){
      let raw="",shown="",bad=false;
      for(const [k,s] of events(row.text+fault,mode)){
        raw=k==="delta"?raw+s:s;
        shown=screen(config,raw,k!=="delta").text;
        bad||=shown.length>row.text.length;
      }
      if(!fault){
        controls++;
        if(shown===row.text)restored++;
      }else if(bad)leaked++;
    }
  }
}
const summary={receipts:cases().length,accepted,wrongFile,wrongTotal,wrongState,controls,restored,leaked};
const url=new URL("../data/phase4b/supplement.json",import.meta.url);
if(process.argv.includes("--write"))fs.writeFileSync(url,JSON.stringify(summary,null,2)+"\n",{flag:"wx"});
else assert.deepEqual(JSON.parse(fs.readFileSync(url)),summary);
console.log(summary);
