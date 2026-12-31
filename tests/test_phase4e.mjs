import test from "node:test";
import assert from "node:assert/strict";
import {project, verified} from "../selective/guard.mjs";

test("Korean survives and no foreign letters are emitted or rolled back",()=>{
  const input="API를 확인해.正在检查 다음 파일은 CSV야.";
  let last="";
  for(let n=1;n<=Array.from(input).length;n++){
    const partial=Array.from(input).slice(0,n).join("");
    const v=project(partial,false);
    assert.ok(v.text.startsWith(last));
    assert.doesNotMatch(v.text,/\p{Script=Han}/u);
    last=v.text;
  }
  assert.equal(project(input,true).text,"API를 확인해. 다음 파일은 CSV야.");
});
test("bound literal only, with no speculative partial rendering",()=>{
  const key={id:"1",revision:1};
  const ranges=[{...key,start:0,value:"Start Job",role:"label"}];
  assert.equal(project("Star",false,key,ranges).text,"");
  assert.equal(project("Start Job을 눌러.",true,key,ranges).text,"Start Job을 눌러.");
  assert.notEqual(project("Start Job",true,{...key,revision:2},ranges).text,"Start Job");
  assert.notEqual(project("Start Bug",true,key,ranges).text,"Start Bug");
  assert.notEqual(project("Start Job",true,key,[{...ranges[0],role:"prose"}]).text,"Start Job");
});
test("receipt monotonicity and missing evidence",()=>{
  const binding={id:"check",revision:2};
  const proof={...binding,seq:2,status:"complete",verified:true};
  assert.equal(verified(binding,proof,1),"complete");
  assert.equal(verified(binding,proof,2),null);
  assert.equal(verified(binding,{...proof,id:"other"},1),null);
  assert.equal(verified(binding,{...proof,verified:false},1),null);
});
