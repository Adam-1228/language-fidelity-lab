import {test} from "node:test";
import assert from "node:assert/strict";
import {createClient, decide} from "../injection/guard.mjs";

const context=(target,ranges=[])=>({target,ranges});

test("prevent a transient Japanese intrusion before kana arrives",()=>{
  const policy=context("zh");
  assert.equal(decide("prefix",policy,"结束。結果",false).text,"结束。結果");
  assert.equal(decide("window",policy,"结束。結果",false).text,"结束。");
  const blocked=decide("window",policy,"结束。結果です",true);
  assert.equal(blocked.blocked,true);
  assert.equal(blocked.text,"结束。");
});
test("accept a trusted foreign literal only in the supplied interval",()=>{
  const c=context("ko",[[0,4,"code"]]);
  assert.equal(decide("sentence",c,"工具完成 확인.",true).text,"工具完成 확인.");
  assert.equal(decide("sentence",c,"工具完成 확인.再试",true).blocked,true);
  assert.equal(decide("sentence",context("ko"),"언어 `再试`",true).blocked,true);
});
test("allow API without treating all English as protected",()=>{
  assert.equal(decide("window",context("ko"),"API 응답",true).blocked,false);
  assert.equal(decide("window",context("ko"),"API response",true).blocked,true);
  assert.equal(decide("window",context("ko"),"AP",false).text,"");
});
test("cancellation is terminal, snapshots are validated, and raw text is retained",()=>{
  const c=createClient("sentence",context("ko"));
  assert.equal(c.accept("snapshot","正在检查。").blocked,true);
  assert.equal(c.raw,"正在检查。");
  assert.equal(c.accept("snapshot","종료.").text,"");
  const d=createClient("window",context("en"));
  d.accept("delta","starting");
  d.accept("cancel","");
  assert.equal(d.accept("complete","finished").text,"");
});
test("deny unknown policies and invalid roles",()=>{
  assert.throws(()=>decide("missing",context("ko"),"한글",true));
  assert.throws(()=>createClient("window",context("ko",[[0,3,"drift"]])));
});
