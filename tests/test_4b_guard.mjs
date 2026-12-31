import {test} from "node:test";
import assert from "node:assert/strict";
import {screen} from "../recovery/detect.mjs";

test("retain shared characters and known acronyms",()=>{
  for(const [target,text] of [["ja","在庫を数え直しています。"],["zh","已核实SDK版本。"],["ko","SDK 버전을 확인했어."]]){
    assert.equal(screen({target},text,true).text,text);
  }
});
test("foreign noun in local prose, raw quote and annotated quote differ",()=>{
  assert.equal(screen({target:"ja"},"次は音频波形を確認します。",true).blocked,true);
  assert.equal(screen({target:"zh"},"接下来核对音声波形。",true).blocked,true);
  assert.equal(screen({target:"zh"},"「結果です」",true).blocked,true);
  assert.equal(screen({target:"zh",ranges:[[1,5,"quotation"]]},"「結果です」",true).blocked,false);
  assert.throws(()=>screen({target:"zh",ranges:[[0,6,"arbitrary"]]},"結果です",true));
});
test("unresolved Han withheld and accepted sentences stable",()=>{
  const r=screen({target:"zh"},"结束。結果",false);
  assert.equal(r.text,"结束。");
  assert.equal(screen({target:"zh"},"结束。結果です",true).text,"结束。");
  assert.throws(()=>screen({target:"unknown"},"hello",true));
});
