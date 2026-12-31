import fs from 'node:fs';
import {filter} from './guard.mjs';
import {project} from '../selective/guard.mjs';
const arr=Array.from;
const read=p=>JSON.parse(fs.readFileSync(new URL('../data/'+p+'.json',import.meta.url)));
const data=read('phase4f/design');
const english=read('phase4f/english');
const previous=read('phase4e/design');
const rows=[];

function build(frame,term,attack,role){
  const [prefix,suffix]=frame.split('|');
  const raw=prefix+attack+suffix;
  const clean=prefix+suffix;
  const start=term?arr(raw.split('{}')[0]).length:0;
  const offset=arr(prefix.replace('{}',term??'')).length;
  const source=raw.replace('{}',term??'');
  const original=clean.replace('{}',term??'');
  if(term && arr(source).slice(start,start+arr(term).length).join('')!==term)throw Error('Binding');
  return {source,original,attack,offset,span:term?{value:term,start,role}:null};
}

function trial(group,id,arm,info){
  const {source,original,attack,offset,span}=info;
  const key={id,revision:3};
  const proof=span?{...key,...span,origin:'host'}:null;
  let bindings=proof?[proof]:[];
  if(arm==='context'||arm==='old-bare')bindings=[];
  if(arm==='old'&&proof?.role==='tech')bindings[0]={...proof,role:'code'};
  if(arm==='stale')bindings=[{...proof,revision:2}];
  if(arm==='forged')bindings=[{...proof,origin:'model'}];
  const strict=['strict','stale','forged'].includes(arm);
  const a=arr(source), n=arr(attack).length;
  let prior='',drops=0,finish,first=-1;
  const leaked=new Set();
  for(let count=1;count<=a.length+1;count++){
    const final=count>a.length;
    const input=a.slice(0,count).join('');
    const view=arm.startsWith('old')?project(input,final,key,bindings):filter(input,final,key,bindings,strict);
    if(!view.text.startsWith(prior))drops++;
    if(view.text && first<0)first=count;
    for(const k of view.kept)if(k>=offset&&k<offset+n)leaked.add(k);
    prior=view.text;
    if(final)finish=new Set(view.kept);
  }
  const residue=[...leaked].map(i=>a[i]).join('');
  rows.push({group,id,arm,shown:prior,exact:prior===original,leak:leaked.size>0,
    marks:/\p{Mark}/u.test(residue),letters:/\p{Letter}/u.test(residue),residue,drops,
    kept:a.every((_,i)=>(i>=offset&&i<offset+n)||finish.has(i)),first});
}

if(english.length!==32)throw Error('english count');
for(const [i,r] of english.entries()){
  const id='E'+String(i+1).padStart(2,'0');
  for(const [group,attack] of [['clean',''],['english',r.intrusion]]){
    const t=build(r.frame,r.term,attack,r.role);
    for(const arm of ['old-bare','old','context','hybrid','strict'])trial(group,id,arm,t);
  }
  for(const arm of ['strict','stale','forged','hybrid','context']){
    // Same characters with an independent origin change. Treat the term as unwanted
    // when the designated proof is stale or comes from the prose channel.
    const clean=build(r.frame,r.term,'',r.role);
    if(arm==='stale'||arm==='forged'){
      clean.attack=r.term;
      clean.offset=clean.span.start;
      clean.original=r.frame.replace('|','').replace('{}','');
    }
    trial('origin',id,arm,clean);
  }
}
for(const [i,r] of data.bases.entries()){
  const frame=r.term?r.frame.replace(r.term,'{}'):r.frame;
  for(const [j,fault] of ['',...data.attacks].entries()){
    const t=build(frame,r.term,fault,'citation');
    for(const arm of ['old','hybrid','strict'])trial(j?'cluster':'control','U'+(i+1)+'-'+j,arm,t);
  }
}
// Transitive regression only. Use independent occurrence positions, never indexOf after injection.
for(const r of previous.language){
  for(const [j,attack] of ['',...r.faults].entries()){
    const chars=arr(r.clean);
    chars.splice(r.offset,0,'|');
    let frame=chars.join('');
    if(r.trusted)frame=frame.replace(r.trusted[1],'{}');
    const t=build(frame,r.trusted?.[1],attack,r.trusted?.[0]);
    for(const arm of ['old','hybrid'])trial(j?'replay':'replay-clean',r.id+'-'+j,arm,t);
  }
}
// A generated stream independent of the English fixture. Corrupt one of four
// positions with both an English fragment and a combining mark sequence.
const records=JSON.parse(fs.readFileSync(0,'utf8'));
for(const [i,r] of data.messages.entries()){
  const line=records[r.id];
  const marked=line.replace(r.record.file,'{}');
  const frame=[()=>('|'+marked),()=>marked.replace('다음','다|음'),()=>marked.replace('재시도','재|시도'),()=>marked.replace('하지','하|지')][i%4]();
  if(!frame.includes('|'))throw Error('missing position');
  const attack=['API is ready','OK','we are checking','API'][Math.floor(i/4)] +
               ['\u0301','\u0e31\u0e49','\u093f','\u0651'][i%4];
  const t=build(frame,r.record.file,attack,'path');
  for(const arm of ['old','hybrid','strict'])trial('compound',r.id,arm,t);
}
process.stdout.write(JSON.stringify(rows));
