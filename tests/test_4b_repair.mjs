import {test} from "node:test";
import assert from "node:assert/strict";
import {readEvent,readSource,localize,validFacts} from "../recovery/repair.mjs";
const facts={kind:"permission",file:"録音-1.csv",done:3,total:10};
const key={item:"m-17",revision:2};
const event={...key,complete:true,facts};

test("reject unbound, incomplete or inconsistent events",()=>{
  assert.deepEqual(readEvent(key,event),facts);
  for(const entry of [null,{...event,complete:false},{...event,item:"m-18"},{...event,revision:1},
    {...event,facts:{...facts,kind:"complete"}},{...event,facts:{...facts,done:22}},
    {...event,facts:{...facts,extra:"other critical detail"}},{...event,facts:{...facts,file:"x｜y"}}])
    assert.equal(readEvent(key,entry),null);
});
test("closed grammar accepts only the entire recognized source",()=>{
  const msg="許可を待っています。まだ保存していません。｜録音-1.csv｜3/10";
  assert.deepEqual(readSource(msg),facts);
  for(const s of [msg+"。",msg+" 重要",msg+"\n","保存しました。｜録音-1.csv｜3/10"])
    assert.equal(readSource(s),null);
  assert.ok(validFacts(facts));
  assert.match(localize("ko",facts),/저장하지/);
  assert.throws(()=>localize("en",{...facts,done:NaN}));
});
