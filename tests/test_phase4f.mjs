import test from 'node:test';
import assert from 'node:assert/strict';
import {filter} from '../precision/guard.mjs';

const key={id:'x',revision:2};
const view=(raw,proof=[],strict=false,final=true)=>filter(raw,final,key,proof,strict).text;
test('Korean base survives marks and a decomposed syllable is never split on display',()=>{
  assert.equal(view('이\u0301전ขั้น단계'), '이전단계');
  const j='한'.normalize('NFD');
  assert.equal(view(j,[],false,false),'');
  assert.equal(view(j+'글'),j+'글');
  assert.equal(view('👍🏽와 👩‍💻'),'👍🏽와 👩‍💻');
});
test('Literal provenance requires a matching occurrence and authorized channel',()=>{
  const raw='OK확인 OK';
  const span={...key,start:5,value:'OK',role:'label',origin:'host'};
  assert.equal(view(raw,[span],true),'확인 OK');
  for (const change of [{revision:1},{id:'y'},{start:3},{value:'NO'},{origin:'model'},{role:'prose'}]){
    assert.equal(view(raw,[{...span,...change}],true),'확인 ');
  }
  assert.equal(view('O',[{...span,start:0}],true,false),'');
});
test('same acronym, different local contexts',()=>{
  assert.equal(view('API 응답을 검토했어.'),'API 응답을 검토했어.');
  assert.equal(view('완API료했어.'),'완료했어.');
  assert.equal(view('API is ready완료했어.'),'완료했어.');
});
test('no display from an English prefix before its context',()=>{
  for(const raw of ['A','AP','API','API ','API i','API is','API is ready']){
    assert.equal(view(raw,[],false,false),'');
  }
});
