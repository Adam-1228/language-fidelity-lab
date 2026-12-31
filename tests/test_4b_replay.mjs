import assert from "node:assert/strict";
import {test} from "node:test";
import fs from "node:fs";
import {cases} from "../recovery/scenarios.mjs";
import {localize,readSource,output} from "../recovery/repair.mjs";
import {decode,diagnostics} from "../recovery/audit.mjs";
import {analyzeRun} from "../recovery/score.mjs";

const load=()=>JSON.parse(fs.readFileSync(new URL("../data/phase4b/measured.json",import.meta.url)));
test("check target meaning and reject changes to status, counts, polarity or filename",()=>{
  const rows=cases();
  assert.equal(rows.length,128);
  assert.equal(new Set(rows.map(r=>r.id)).size,128);
  assert.equal(diagnostics(rows).mutations,512);
  const row=rows.find(r=>r.target==="en"&&r.truth.kind==="permission");
  const text=localize("en",row.truth);
  assert.equal(decode("en",text.replace("Nothing has been saved","Everything has been saved")),null);
  assert.equal(decode("ja",text),null);
  assert.equal(readSource(row.raw+"｜additional"),null);
});
test("unrecognized prose cannot claim a structured event, and a revision change invalidates one",()=>{
  const r=cases()[0];
  const failed={blocked:true,text:""};
  const arg=["event",r.target,failed,true,JSON.stringify(r.event)];
  assert.equal(output(...arg,null,r.binding).recovered,false);
  assert.equal(output(...arg,r.event,{...r.binding,revision:3}).recovered,false);
  const a=output(...arg,r.event,r.binding);
  assert.deepEqual(decode(r.target,a.body),r.truth);
  assert.deepEqual(output(...arg,r.event,r.binding),a);
});
test("replay identifies missed cancellation and late exposures",()=>{
  const a=analyzeRun(load());
  assert.equal(a.all.react.faithfulUnexposed,372);
  assert.equal(a.byKind.cancelled.react.exposed,12);
  assert.equal(a.all.text.exposed,8);
  assert.equal(a.all.event.faithfulUnexposed,384);
});
test("reject a changed screen record or a missing action",()=>{
  const input=load();
  input.records[0].arms.react.body+="!";
  assert.throws(()=>analyzeRun(input));
  const other=load();
  other.surface.buttons.pop();
  assert.throws(()=>analyzeRun(other));
});
