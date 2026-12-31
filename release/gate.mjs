// The caller provides a separate, trusted event identity and pinned digest.
// Never accept an anchor, role or schema from free text.
import {filter} from '../precision/guard.mjs';

export const HOLD='작업 정보를 확인할 수 없어 상세 안내를 보류했어.';
const actions={save:'저장',verify:'검사',copy:'복사',encrypt:'암호화',
  compress:'압축',backup:'백업',sign:'서명',convert:'변환'};
const negative={approval:'승인 전에는 삭제하지 않을게.',error:'오류가 있으면 게시하지 않을게.',
  cancel:'취소 요청이 오면 업로드하지 않을게.',failure:'검증에 실패하면 전송하지 않을게.'};
const fields=['file','first','second','when','count','limit','veto'];
const identity=['job','revision','seq'];
const shape=(v,names)=>v && typeof v==='object' && !Array.isArray(v) &&
  names.length===Object.keys(v).length && names.every(k=>Object.hasOwn(v,k));
const same=(a,b,names)=>names.every(k=>a[k]===b[k]);

function valid(r){
  return shape(r,fields) && typeof r.file==='string' && /^[a-z]{1,60}\.[a-z]{1,12}$/u.test(r.file) &&
    ['first','second'].every(k=>typeof r[k]==='string' && Object.hasOwn(actions,r[k])) &&
    r.first!==r.second && Number.isSafeInteger(r.when) && Math.abs(r.when)<=99 &&
    Number.isSafeInteger(r.count) && r.count>=1 && r.count<=99 && typeof r.limit==='boolean' &&
    typeof r.veto==='string' && Object.hasOwn(negative,r.veto);
}

export async function stamp(record){
  const values=[...identity.map(k=>record[k]),...fields.map(k=>record.fields[k])];
  const buf=new TextEncoder().encode(JSON.stringify(values));
  const bytes=new Uint8Array(await crypto.subtle.digest('SHA-256',buf));
  return Array.from(bytes,x=>x.toString(16).padStart(2,'0')).join('');
}

async function verified(key,anchor,record){
  return shape(record,[...identity,'fields']) && same(key,record,identity) &&
    valid(record.fields) && await stamp(record)===anchor;
}

export function describe(r){
  if(!valid(r))throw Error('Invalid event');
  const moment=r.when===0?'방금':Math.abs(r.when)+'분 '+(r.when<0?'전':'뒤');
  const verb=r.when>0?'할 예정이야':'했어';
  const count=r.limit?'최대':'정확히';
  return moment+' '+r.file+' 파일을 먼저 '+actions[r.first]+'하고 그다음에 '+actions[r.second]+verb+
    '. 재시도는 '+count+' '+r.count+'번 할게. '+negative[r.veto];
}

const parse=/^(방금|([1-9][0-9]?)분 (전|뒤)) ([a-z]+\.[a-z]+) 파일을 먼저 ([가-힣]+)하고 그다음에 ([가-힣]+?)(했어|할 예정이야)\. 재시도는 (정확히|최대) ([1-9][0-9]?)번 할게\. (.+하지 않을게\.)$/u;
function code(map,token){return Object.keys(map).find(k=>map[k]===token);}
export function readback(text){
  const m=typeof text==='string' && text.length<=512 && parse.exec(text);
  if(!m)return null;
  const [,time,minutes,dir,file,a,b,verb,kind,num,veto]=m;
  const when=time==='방금'?0:Number(minutes)*(dir==='전'?-1:1);
  const r={file,first:code(actions,a),second:code(actions,b),when,count:Number(num),
    limit:kind==='최대',veto:code(negative,veto)};
  return valid(r) && (verb==='했어')===(when<=0)?r:null;
}

// No DOM reference or callback receives intermediate projections.
export function stage({raw,span,key}){
  const binding={id:key.job,revision:key.revision};
  let prefix='',count=0;
  for(const ch of raw){
    prefix+=ch;
    filter(prefix,false,binding,span?[span]:[],true);
    count++;
  }
  return {candidate:filter(raw,true,binding,span?[span]:[],true).text,count};
}

const hold=()=>({action:'hold',via:'none',text:HOLD});
export async function decide({key,anchor,primary},candidate,journal){
  if(!shape(key,identity)||typeof key.job!=='string'||!key.job||
    ![key.revision,key.seq].every(v=>Number.isSafeInteger(v)&&v>0)||
    typeof anchor!=='string'||!/^[0-9a-f]{64}$/u.test(anchor))return hold();
  let record=primary,via='primary';
  if(!await verified(key,anchor,record)){
    try{record=await journal();}catch{return hold();}
    if(!await verified(key,anchor,record))return hold();
    via='journal';
  }
  const facts=record.fields;
  const original=readback(candidate);
  if(original && same(original,facts,fields))return {action:'keep',via,text:candidate};
  const text=describe(facts), parsed=readback(text);
  if(!parsed || !same(parsed,facts,fields))return hold();
  return {action:'repair',via,text};
}
