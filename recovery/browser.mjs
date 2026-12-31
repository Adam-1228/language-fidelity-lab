import {events,schedules} from "../injection/fixtures.mjs";
import {cases} from "./scenarios.mjs";
import {screen} from "./detect.mjs";
import {strategies,output} from "./repair.mjs";

const stage=document.querySelector("main");
const frame=()=>new Promise(resolve=>requestAnimationFrame(()=>resolve(performance.now())));
const roundMs=t=>Math.round(t*1000)/1000;
const invariant=(ok,msg)=>{if(!ok)throw Error(msg);};
function box(tag="div"){
  const node=document.createElement(tag);
  stage.append(node);
  return node;
}
function read(el){
  const rect=el.getBoundingClientRect();
  invariant(rect.top>=0&&rect.bottom<=innerHeight&&rect.left>=0&&rect.right<=innerWidth&&
    el.scrollHeight<=el.clientHeight+1&&el.scrollWidth<=el.clientWidth+1&&
    getComputedStyle(el).visibility==="visible","hidden cell");
  return el.textContent;
}
function fresh(row,mode,index){
  const views={};
  const shift=index%strategies.length;
  const order=strategies.slice(shift).concat(strategies.slice(0,shift));
  for(const arm of order)views[arm]={el:box(),first:null,leaked:false};
  return {row,mode,order,views,steps:events(row.raw,mode),pos:0,raw:"",start:null,block:null,blockStep:null,finished:false};
}

function deliver(c,step){
  const r=c.row;
  c.start??=performance.now();
  if(c.pos<c.steps.length){
    const [kind,payload]=c.steps[c.pos++];
    c.raw=kind==="delta"?c.raw+payload:payload;
    c.terminal=kind!=="delta";
    c.judgment=screen({target:r.target,ranges:r.ranges},c.raw,c.terminal);
    if(c.judgment.blocked&&c.block===null){
      c.block=performance.now();
      c.blockStep=step;
    }
  }
  c.lateReady=c.block!==null&&performance.now()-c.block>=120;
  for(const arm of c.order){
    const packet=arm==="late"&&!c.lateReady?null:r.event;
    const v=c.views[arm];
    v.result=output(arm,r.target,c.judgment,c.terminal,c.raw,packet,r.binding);
    if(v.el.textContent!==v.result.body)v.el.textContent=v.result.body;
  }
}
function observe(c,now,step){
  for(const arm of c.order){
    const v=c.views[arm];
    const body=read(v.el);
    invariant(body===v.result.body,"DOM changed");
    if(!v.result.recovered && body)v.leaked=true;
    if(v.result.recovered&&v.first===null){
      v.first=now;
      v.firstStep=step;
      v.sentence=body;
    }
    if(v.first!==null)invariant(v.sentence===body,"unstable recovery");
  }
  c.finished=c.terminal&&(c.block===null||c.lateReady);
}

function record(c){
  invariant(c.raw===c.row.raw,"original changed");
  const arms={};
  for(const arm of c.order){
    const v=c.views[arm];
    arms[arm]={body:read(v.el),leak:v.leaked,
      sinceInput:v.first===null?null:roundMs(v.first-c.start),
      sinceBlock:v.first===null||c.block===null||arm==="event"?null:roundMs(v.first-c.block),
      nextFrame:v.first!==null&&v.firstStep===c.blockStep&&arm!=="event"};
  }
  return {id:c.row.id,mode:c.mode,blockMs:c.block===null?null:roundMs(c.block-c.start),arms};
}

async function controls(rows){
  stage.replaceChildren();
  stage.className="probe";
  const items=[];
  let actions=0;
  for(const [i,kind] of ["permission","confirm","warning","cancelled"].entries()){
    const target=["ko","ja","zh","en"][i];
    const r=rows.find(x=>x.target===target&&x.truth.kind===kind&&x.truth.done===3);
    const holder=box("article"),label=document.createElement("p");
    label.setAttribute("role","status");
    holder.append(label);
    const button=document.createElement("button");
    const action=["승인 검토","選択肢を表示","查看警告","View original"][i];
    button.textContent=action;
    button.dataset.action="inert-"+i;
    button.onclick=()=>actions++;
    holder.append(button);
    const show=()=>{
      const d=screen({target,ranges:r.ranges},r.raw,true);
      const result=output("event",target,d,true,r.raw,r.event,r.binding);
      if(label.textContent!==result.body)label.textContent=result.body;
    };
    show();
    const original=label.textContent;
    show();
    invariant(original===label.textContent,"duplicate changed body");
    holder.remove();
    stage.append(holder);
    show();
    invariant(holder.querySelectorAll("button").length===1&&button.dataset.action==="inert-"+i&&!button.disabled,"action");
    items.push({id:r.id,body:read(label),action});
  }
  await frame();await frame();
  invariant(actions===0,"action invoked");
  window.probeItems=items;
  window.phase="probe";
  while(!window.inspected)await frame();
  return {items,actions};
}

async function studyRun(){
  await document.fonts.ready;
  const rows=cases(),records=[],intervals=[];
  for(const [mode,schedule] of Object.entries(schedules)){
    for(let i=0;i<rows.length;i+=8){
      window.phase=mode+"-"+i;
      stage.replaceChildren();
      const batch=rows.slice(i,i+8).map((r,j)=>fresh(r,mode,j+i));
      let prev=await frame();
      for(let step=0;batch.some(c=>!c.finished);step++){
        invariant(step<300,"stalled");
        const active=batch.filter(c=>!c.finished);
        for(const c of active)deliver(c,step);
        const stamp=await frame();
        intervals.push(roundMs(stamp-prev));
        for(const c of active)observe(c,stamp,step);
        prev=schedule.frames===2?await frame():stamp;
      }
      records.push(...batch.map(record));
    }
  }
  const probe=await controls(rows);
  return {records,intervals,probe,browser:navigator.userAgent.match(/Chrome\/[.\d]+/)?.[0],rawRetained:true};
}
window.phase="starting";
window.study=studyRun();
window.study.then(()=>window.phase="done",e=>window.phase="error "+e.message);
