import {stage,decide} from './gate.mjs';
const box=document.querySelector('#status');
const frame=()=>new Promise(resolve=>requestAnimationFrame(resolve));
async function get(url){
  const res=await fetch(url,{cache:'no-store'});
  if(!res.ok)throw Error('transport');
  return res.json();
}
function visible(text){
  const rect=box.getBoundingClientRect(),style=getComputedStyle(box);
  return document.visibilityState==='visible' && box.innerText===text &&
    rect.width>0 && rect.height>0 && rect.top>=0 && rect.bottom<=innerHeight &&
    rect.left>=0 && rect.right<=innerWidth+1 && style.opacity==='1' &&
    style.visibility==='visible' && box.scrollWidth<=box.clientWidth+1;
}
async function run(){
  let writes=[];
  const collect=records=>{
    for(const r of records){
      for(const node of r.addedNodes)writes.push(node.textContent);
      if(r.type==='characterData')writes.push(r.oldValue,r.target.data);
    }
  };
  const observer=new MutationObserver(collect);
  for(let i=0;i<Number(document.body.dataset.n);i++){
    box.replaceChildren();
    writes=[];
    observer.observe(box,{childList:true,subtree:true,characterData:true,characterDataOldValue:true});
    const packet=await get('trial?i='+i);
    const start=performance.now();
    const {candidate,count}=stage(packet);
    const afterFilter=performance.now();
    let reads=0;
    const result=await decide(packet,candidate,()=>{reads++;return get('journal?i='+i);});
    const ready=performance.now();
    if(packet.flash)box.textContent=candidate; // isolated positive control, deliberately overwritten
    box.textContent=result.text;
    await frame();
    const first=visible(result.text);
    await frame();
    const second=visible(result.text);
    collect(observer.takeRecords());
    observer.disconnect();
    const t=performance.now();
    const report={i,candidate,count,reads,writes,first,second,action:result.action,via:result.via,
      filter:afterFilter-start,verify:ready-afterFilter,ui:t-start};
    const ok=await fetch('ack',{method:'POST',body:JSON.stringify(report)});
    if(!ok.ok)throw Error('ack');
    await ok.text();
  }
}
run().catch(()=>fetch('fail',{method:'POST',body:'fault'}));
