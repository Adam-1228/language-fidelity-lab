// Standalone lab page and loopback CDP client. Node 22+ and Chromium already installed.
import {createHash} from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import {spawn} from "node:child_process";
import {once} from "node:events";
import {pathToFileURL} from "node:url";
import {setTimeout as wait} from "node:timers/promises";

const destination=process.argv[2]??"work/phase4b-first";
const exe=process.env.CHROME_PATH??"C:/Program Files/Google/Chrome/Application/chrome.exe";
const out=path.resolve(destination);
fs.mkdirSync(out,{recursive:true});
if(fs.existsSync(path.join(out,"measured.json")))throw Error("Use a fresh output folder");
const profile=fs.mkdtempSync(path.join(out,"profile-"));
const scripts=["../injection/fixtures","charset","detect","repair","scenarios","browser"]
  .map(n=>fs.readFileSync(new URL(n+".mjs",import.meta.url),"utf8").replace(/^import .*$/gm,"")).join("\n");
const source=path.join(out,"run.html");
fs.writeFileSync(source,'<!DOCTYPE html><meta charset="utf-8"><title>Language Fidelity Lab 4B</title>'+
 '<style>body{font:16px/1.4 sans-serif;color:#132f3a;background:#eaf2f2;margin:24px}'+
 'main{display:grid;grid-template-columns:repeat(5,1fr);gap:8px}main>div{padding:10px;height:110px;box-sizing:border-box;'+
 'background:white;overflow-wrap:anywhere;min-width:0}main.probe{display:block;width:900px}'+
 'article{padding:12px 18px;background:white;margin:0 0 12px}p{font-size:18px;margin:4px 0 10px}button{font-size:15px}'+
 '</style><main></main><script type="module">'+scripts+'</script>');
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
  let last="",surface;
  const deadline=Date.now()+180000;
  while(Date.now()<deadline){
    const phase=await evaluate("window.phase");
    if(phase==="done"||phase?.startsWith("error"))break;
    if(phase!==last&&phase?.endsWith("-0"))console.log(phase);
    if(phase==="probe"&&!surface){
      const items=await evaluate("window.probeItems");
      const tree=await send("Accessibility.getFullAXTree");
      const names=tree.nodes.filter(n=>!n.ignored).map(n=>n.name?.value).filter(Boolean);
      const buttonNames=tree.nodes.filter(n=>n.role?.value==="button"&&!n.ignored).map(n=>n.name.value);
      const shot=await send("Page.captureScreenshot",{format:"png",clip:{x:0,y:0,width:950,height:505,scale:1}});
      const png=Buffer.from(shot.data,"base64");
      fs.writeFileSync(path.join(out,"probe.png"),png);
      surface={sha256:createHash("sha256").update(png).digest("hex"),buttons:buttonNames,
        text:items.map(item=>names.includes(item.body)),fields:items.map(item=>buttonNames.includes(item.action))};
      await evaluate("window.inspected=true");
    }
    last=phase;
    await wait(120);
  }
  if(Date.now()>=deadline)throw Error("Timed out");
  const report=await evaluate("window.study",true);
  if(!surface||!report.records)throw Error("missing study");
  report.surface=surface;
  fs.writeFileSync(path.join(out,"measured.json"),JSON.stringify(report)+"\n",{flag:"wx"});
  console.log(report.records.length,report.intervals.length,report.surface.text,report.surface.fields);
}finally{
  if(socket?.readyState===1) {
    await Promise.race([send("Browser.close"),wait(800)]);
    socket.close();
  }
  if(child.exitCode===null)await Promise.race([once(child,"exit"),wait(2200)]);
  if(child.exitCode===null)child.kill();
}
