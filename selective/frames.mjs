import {display} from "./status.mjs";
const box=document.querySelector("#status");
const frame=()=>new Promise(resolve=>requestAnimationFrame(resolve));
async function run(){
  const total=Number(document.body.dataset.count);
  for(let i=0;i<total;i++){
    box.textContent="검증 대기 중";
    await frame();
    const response=await fetch("event?i="+i,{cache:"no-store"});
    const arrival=performance.now();
    const {key,packet,delay}=await response.json();
    if(delay)await new Promise(resolve=>setTimeout(resolve,delay));
    const bad=display(key,{...packet,id:"other",status:"complete"},0);
    const earlier=display(key,{...packet,revision:0,status:"complete"},0);
    const selected=display(key,packet,0);
    if(!selected)throw Error("No state");
    box.textContent=selected.text;
    const stale=display(key,{...packet,seq:1,status:"complete"},selected.seq);
    const duplicate=display(key,packet,selected.seq);
    const check=()=>{
      const rect=box.getBoundingClientRect(),style=getComputedStyle(box);
      return document.visibilityState==="visible" && box.innerText===selected.text &&
        rect.width>0 && rect.height>0 && rect.top>=0 && rect.bottom<=innerHeight &&
        rect.left>=0 && rect.right<=innerWidth+1 && style.visibility==="visible" &&
        style.opacity==="1" && box.scrollWidth<=box.clientWidth+1;
    };
    await frame();
    const first=check();
    await frame();
    const second=check();
    const client=performance.now()-arrival;
    const data={i,client,first,second,ignored:[bad,earlier,stale,duplicate].filter(x=>!x).length,
                state:selected.state,text:box.textContent};
    const ok=await fetch("ack",{method:"POST",body:JSON.stringify(data)});
    if(!ok.ok)throw Error("Rejected");
    await ok.text();
  }
}
run().catch(()=>fetch("fail",{method:"POST",body:"error"}));
