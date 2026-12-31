import {policies,createClient,decide} from "./guard.mjs";
import {fixtures,schedules,events,lengthOf} from "./fixtures.mjs";

const grid=document.querySelector("#grid");
const tick=()=>new Promise(resolve=>requestAnimationFrame(()=>resolve(performance.now())));
const clamp=x=>Math.round(x*1000)/1000;
const order=(items,n)=>items.slice(n).concat(items.slice(0,n));
const inspect=(test,label)=>{if(!test)throw Error(label);};
function cell(cls=""){
  const box=document.createElement("div");
  box.className=cls;
  grid.append(box);
  return box;
}
function view(node){
  const rect=node.getBoundingClientRect();
  inspect(rect.width>0 && rect.height>0 && rect.top>=0 && rect.bottom<=innerHeight &&
          rect.left>=0 && rect.right<=innerWidth && node.scrollWidth<=node.clientWidth+1 &&
          node.scrollHeight<=node.clientHeight+1 && getComputedStyle(node).visibility==="visible",
          "clipped or hidden cell");
  return node.textContent;
}

function scenario(row,mode,r){
  const config={target:row.target,ranges:row.ranges};
  const trials=order(policies,r%4).map(name=>{
    const node=cell();
    node.dataset.guard=name;
    return {name,node,client:createClient(name,config),peak:0,end:0,first:null,arrival:null,
            blockedAt:null,exposure:null};
  });
  return {row,mode,trials,events:events(row.text,mode),cursor:0,offered:0};
}
function advance(s){
  const [kind,text]=s.events[s.cursor++];
  s.offered=kind==="delta"?s.offered+lengthOf(text):lengthOf(text);
  for(const t of s.trials){
    const start=performance.now();
    const decision=t.client.accept(kind,text);
    const end=performance.now();
    if(s.row.drift && s.offered>s.row.drift[0]) t.arrival??=start;
    if(decision.blocked)t.blockedAt??=end;
    t.node.textContent=decision.text;
  }
}
function sample(s,time){
  for(const t of s.trials){
    const body=view(t.node);
    inspect(s.row.text.startsWith(body),"release not a prefix");
    if(/[\p{L}\p{N}]/u.test(body))t.first??=time;
    if(s.row.drift){
      const [a,b]=s.row.drift;
      t.end=Math.max(0,Math.min(lengthOf(body),b)-a);
      t.peak=Math.max(t.peak,t.end);
      if(t.end)t.exposure??=time;
    }
  }
}
function finish(s){
  const baseline=s.trials.find(t=>t.name==="eager").first;
  inspect(baseline!==null,"empty immediate text");
  const arms={};
  for(const t of s.trials){
    inspect(t.client.raw===s.row.text,"original changed");
    const shown=view(t.node);
    const success=shown===s.row.text;
    const literalLost=s.row.ranges.some(([a,b])=>lengthOf(shown)<b);
    arms[t.name]={
      peak:t.peak,final:t.end,exact:success,literalLost,
      rejected:t.blockedAt!==null,
      decisionMs:t.arrival===null||t.blockedAt===null?null:clamp(t.blockedAt-t.arrival),
      firstMs:t.first===null?null:clamp(t.first-baseline),
      firstExposureMs:t.exposure===null?null:clamp(t.exposure-t.arrival)
    };
  }
  return {id:s.row.id,mode:s.mode,arms};
}

function checkPanel(){
  const panel=document.querySelector("aside");
  const control=document.querySelector("button");
  inspect(panel.textContent==="Approval required · read sample.txtReview" &&
    control.getAttribute("data-action")==="review-17" && !control.disabled &&
    control.getBoundingClientRect().bottom<=innerHeight && panel.dataset.count==="0","action changed");
}
function overhead(rows){
  const sample=[];
  for(const row of rows){
    const pts=Array.from(row.text);
    const ctx={target:row.target,ranges:row.ranges};
    for(const fraction of [.25,.5,.75,1]){
      const end=Math.ceil(pts.length*fraction);
      sample.push([ctx,pts.slice(0,end).join(""),fraction===1]);
    }
  }
  const stats={};
  for(const arm of policies){
    let checksum=0;
    const times=[];
    for(let rep=0;rep<8;rep++){
      const a=performance.now();
      for(let i=0;i<4;i++)for(const [ctx,text,done] of sample){
        const d=decide(arm,ctx,text,done);
        checksum+=d.text.length+Number(d.blocked);
      }
      if(rep>0)times.push(clamp((performance.now()-a)*1000/(sample.length*4)));
    }
    stats[arm]={times,checksum};
  }
  return stats;
}

async function correction(wait,append){
  grid.replaceChildren();
  const nodes=policies.map(name=>{
    const box=cell();
    const head=document.createElement("b");
    head.textContent=name;
    const prior=document.createElement("p"),next=document.createElement("p");
    box.append(head,prior,next);
    return {name,prior,next};
  });
  const fault="我正在检查文件，稍后汇报结果。";
  const clean="파일을 확인하고 있어. 결과가 나오면 알려줄게.";
  const deliver=(name,payload)=>createClient(name,{target:"ko",ranges:[]}).accept("snapshot",payload).text;
  await tick();
  for(const n of nodes)n.prior.textContent=deliver(n.name,fault);
  const start=await tick();
  const first=nodes.map(n=>view(n.prior)===fault);
  window.phase=append?"append":"replace";
  await new Promise(resolve=>setTimeout(resolve,wait));
  await tick();
  for(const n of nodes)(append?n.next:n.prior).textContent=deliver(n.name,clean);
  const end=await tick();
  const remains=nodes.map(n=>n.prior.textContent===fault);
  inspect(nodes.every(n=>(append?n.next:n.prior).textContent===clean),"missing correction");
  window.phase="after-"+window.phase;
  await new Promise(resolve=>setTimeout(resolve,400));
  return {append,wait,elapsed:clamp(end-start),first,remains,order:policies};
}

async function run(){
  document.querySelector("button").onclick=()=>document.querySelector("aside").dataset.count="1";
  await document.fonts.ready;
  const rows=fixtures();
  const times=[],records=[];
  let frames=0;
  for(const mode of Object.keys(schedules)){
    const cadence=schedules[mode].frames;
    for(let i=0;i<rows.length;i+=8){
      window.phase=mode+"-"+i;
      grid.replaceChildren();
      const batch=rows.slice(i,i+8).map((row,k)=>scenario(row,mode,i/8+k));
      let prev=await tick();
      const last=Math.max(...batch.map(s=>s.events.length));
      for(let step=0;step<last;step++){
        const active=batch.filter(s=>s.cursor<s.events.length);
        for(const s of active)advance(s);
        const time=await tick();
        frames++;
        times.push(clamp(time-prev));
        prev=time;
        for(const s of active)sample(s,time);
        checkPanel();
        if(step<last-1 && cadence===2)prev=await tick();
      }
      records.push(...batch.map(finish));
    }
  }
  const corrections=[await correction(1370,false),await correction(1610,true)];
  checkPanel();
  window.phase="micro";
  const compute=overhead(rows);
  const meta={browser:navigator.userAgent.match(/(?:Headless)?Chrome\/[\d.]+/)?.[0],
    width:innerWidth,height:innerHeight,frames,periods:times,controlsIntact:true,originalsIntact:true};
  return {meta,compute,corrections,records};
}
window.phase="starting";
window.study=run();
window.study.then(()=>window.phase="done",e=>window.phase="error "+e.message);
