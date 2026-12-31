// Standalone lab page and loopback CDP client. Node 22+ and Chromium already installed.
import fs from "node:fs";
import path from "node:path";
import {spawn} from "node:child_process";
import {once} from "node:events";
import {pathToFileURL} from "node:url";
import {setTimeout as wait} from "node:timers/promises";

const destination=process.argv[2]??"work/phase4a";
const exe=process.env.CHROME_PATH??"C:/Program Files/Google/Chrome/Application/chrome.exe";
const out=path.resolve(destination);
fs.mkdirSync(out,{recursive:true});
if(fs.existsSync(path.join(out,"measured.json")))throw Error("Use a fresh output folder");
const profile=fs.mkdtempSync(path.join(out,"profile-"));
const scripts=["guard","fixtures","bench"].map(n=>fs.readFileSync(new URL(n+".mjs",import.meta.url),"utf8")
  .replace(/^import .*$/gm,"")).join("\n");
const source=path.join(out,"run.html");
fs.writeFileSync(source,'<!doctype html><meta charset="utf-8"><title>Language Fidelity Lab 4A</title>'+
  '<style>body{font:16px/1.45 sans-serif;color:#153547;background:#f6f9fb;margin:20px}'+
  '#grid{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}#grid>div{box-sizing:border-box;min-width:0;height:110px;'+
  'padding:9px;background:white;border:1px solid #b7cace;overflow-wrap:anywhere}p{min-height:24px;margin:5px 0}'+
  'aside{margin:10px 0}button{margin-left:12px}</style>'+
  '<aside data-count="0">Approval required · read sample.txt<button data-action="review-17">Review</button></aside>'+
  '<div id="grid"></div><script type="module">'+scripts+'</script>');
const child=spawn(exe,["--headless=new","--no-first-run","--no-default-browser-check","--disable-sync",
  "--disable-background-networking","--disable-extensions","--disable-gpu","--window-size=1920,1150",
  "--force-device-scale-factor=1","--user-data-dir="+profile,"--remote-debugging-port=0",
  "--remote-debugging-address=127.0.0.1",pathToFileURL(source).href],{windowsHide:true,stdio:"ignore"});
let socket;
const pending=new Map();
let counter=0;
function send(method,params={}){
  return new Promise((resolve,reject)=>{
    const id=++counter;
    pending.set(id,{resolve,reject});
    socket.send(JSON.stringify({id,method,params}));
  });
}
async function evaluate(expression,awaitPromise=false){
  const r=await send("Runtime.evaluate",{expression,awaitPromise,returnByValue:true});
  if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description??"Page error");
  return r.result.value;
}
try{
  const portFile=path.join(profile,"DevToolsActivePort");
  let page;
  for(let i=0;i<100&&!page;i++){
    await wait(120);
    if(!fs.existsSync(portFile))continue;
    const port=Number(fs.readFileSync(portFile,"utf8").split("\n")[0]);
    const pages=await (await fetch("http://127.0.0.1:"+port+"/json/list")).json();
    page=pages.find(p=>p.type==="page" && p.url===pathToFileURL(source).href);
  }
  if(!page)throw Error("No study page");
  socket=new WebSocket(page.webSocketDebuggerUrl);
  await once(socket,"open");
  socket.onmessage=({data})=>{
    const m=JSON.parse(data);
    if(!pending.has(m.id))return;
    const {resolve,reject}=pending.get(m.id);
    pending.delete(m.id);
    if(m.error)reject(Error(m.error.message));else resolve(m.result);
  };
  let previous="";
  const shots=new Set();
  const deadline=Date.now()+240000;
  while(Date.now()<deadline){
    const phase=await evaluate("window.phase");
    if(phase==="done"||phase?.startsWith("error"))break;
    if(phase && (phase.endsWith("-0") || /^(after-)?(replace|append)$/.test(phase)) && phase!==previous){
      console.log(phase);
      if(phase==="replace"||phase==="append"||phase.startsWith("after-")){
        const shot=await send("Page.captureScreenshot",{format:"png",clip:{x:0,y:0,width:1920,height:190,scale:1}});
        fs.writeFileSync(path.join(out,phase+".png"),Buffer.from(shot.data,"base64"));
        shots.add(phase);
      }
    }
    previous=phase;
    await wait(phase?.includes("replace")||phase?.includes("append")?90:240);
  }
  if(Date.now()>=deadline)throw Error("Study timed out");
  const report=await evaluate("window.study",true);
  if(!report?.records)throw Error("Study missing");
  fs.writeFileSync(path.join(out,"measured.json"),JSON.stringify(report)+"\n",{flag:"wx"});
  console.log("records",report.records.length,"frames",report.meta.frames,"shots",shots.size);
}finally{
  if(socket?.readyState===1) {
    await Promise.race([send("Browser.close"),wait(800)]);
    socket.close();
  }
  if(child.exitCode===null)await Promise.race([once(child,"exit"),wait(2200)]);
  if(child.exitCode===null)child.kill();
}
