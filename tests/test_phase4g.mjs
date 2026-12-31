import test from 'node:test';
import assert from 'node:assert/strict';
import {decide,stamp,describe,readback,HOLD} from '../release/gate.mjs';
const key={job:'alpha',revision:7,seq:5};
const fields={file:'demo.txt',first:'copy',second:'save',when:2,count:4,limit:true,veto:'error'};
const proof={...key,fields};
const anchor=await stamp(proof);
const packet={key,anchor,primary:proof};
const text='2분 뒤 demo.txt 파일을 먼저 복사하고 그다음에 저장할 예정이야. 재시도는 최대 4번 할게. 오류가 있으면 게시하지 않을게.';
const noRead=()=>{throw Error('unnecessary fallback');};
test('preserve a valid message and repair before release, with no caller-provided answer',async()=>{
  assert.equal(describe(fields),text);
  assert.deepEqual(readback(text),fields);
  assert.equal((await decide(packet,text,noRead)).action,'keep');
  for(const corrupt of [text.replace('4번','번'),text.replace('하지 않을게','할게'),text.replace('demo.txt','else.txt'),text+' 확인했어.']){
    const decision=await decide(packet,corrupt,noRead);
    assert.equal(decision.text,text);
    assert.equal(decision.action,'repair');
  }
});
test('use a separately matching record for stale, omitted or semantically wrong evidence',async()=>{
  for(const primary of [null,{...proof,job:'other'},{...proof,revision:6},{...proof,seq:3},
    {...proof,fields:{...fields,when:-2}}, {...proof,fields:{...fields,count:5}}]){
    const result=await decide({...packet,primary},'',async()=>proof);
    assert.equal(result.via,'journal');
    assert.equal(result.text,text);
  }
});
test('no trust anchor, no usable evidence, or a damaged backup must withhold details',async()=>{
  for(const anchorValue of [null,'stale',anchor]){
    const result=await decide({...packet,primary:null,anchor:anchorValue},text,async()=>({...proof,seq:2}));
    assert.equal(result.text,HOLD);
  }
});
test('reject malformed fields even if recorded',async()=>{
  for(const change of [{when:null},{count:true},{veto:'ignore'},{first:'save'},{file:'x /foo'},{extra:1}]){
    const primary={...proof,fields:{...fields,...change}};
    const r=await decide({key,anchor:await stamp(primary),primary},'',async()=>null);
    assert.equal(r.text,HOLD);
  }
});
