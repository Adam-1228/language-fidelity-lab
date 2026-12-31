import fs from "node:fs";
import {project} from "./guard.mjs";
import {screen} from "../recovery/detect.mjs";
const chars = v=>Array.from(v);

export function trial(text, mode, meta, spans, left, right, expected){
  const steps=chars(text), every=new Set();
  let offset=0, previous="",retractions=0,affected=false;
  for(let i=0;i<=steps.length;i++){
    if(i<steps.length)offset++;
    const final=i===steps.length;
    const raw=steps.slice(0,offset).join("");
    let view;
    if(mode==="baseline"){
      const d=screen({target:"ko",ranges:[]},raw,final);
      view={text:d.text,kept:steps.slice(0,chars(d.text).length).map((_,j)=>j)};
    }else view=project(raw,final,meta,mode==="bound"?spans:[]);
    if(!view.text.startsWith(previous))retractions++;
    previous=view.text;
    if(view.kept.some(j=>j>=left && j<right && /\p{Letter}/u.test(steps[j])))affected=true;
    if(final)for(const j of view.kept)every.add(j);
  }
  return {leak:affected,exact:previous===expected,
    preserved:steps.every((_,j)=>(j>=left&&j<right)||every.has(j)),
    blank:!previous,retractions};
}

function sweep(group){
  const out=[];
  for(const [flag,part] of ["",...group.faults].entries()){
    const c=chars(group.clean);
    c.splice(group.offset,0,...chars(part));
    const raw=c.join(""), key={id:group.id,revision:flag+1};
    const spans=[];
    if(group.trusted){
      const [role,value]=group.trusted;
      const start=chars(raw.slice(0,raw.indexOf(value))).length;
      if(!raw.includes(value))throw Error("Broken input");
      spans.push({...key,start,role,value});
    }
    for(const mode of ["baseline","unbound","bound"]){
      const row=trial(raw,mode,key,spans,group.offset,group.offset+chars(part).length,group.clean);
      out.push({id:group.id,flag,mode,...row});
    }
  }
  return out;
}
if(process.argv[2]==="synthetic"){
  const {language}=JSON.parse(fs.readFileSync(new URL("../data/phase4e/design.json",import.meta.url)));
  process.stdout.write(JSON.stringify(language.flatMap(sweep)));
}
if(process.argv[2]==="private"){
  // Do not return text or identifiers. Each message is processed without lookahead.
  const rows=JSON.parse(fs.readFileSync(0,"utf8"));
  const report={cases:0,leaked:0,nonempty:0,keptHangul:0,hangulCases:0,followupsExact:0,rollbacks:0};
  for(const [source,next] of rows){
    let exposed=false,prev="",rollback=false;
    for(const c of chars(source).keys()){
      const value=project(chars(source).slice(0,c+1).join(""),false).text;
      exposed||=/\p{Script=Han}/u.test(value);
      rollback||=!value.startsWith(prev);
      prev=value;
    }
    const view=project(source,true).text;
    const hangul=v=>v.match(/\p{Script=Hangul}/gu)?.join("")??"";
    report.cases++;
    report.leaked+=Number(exposed||/\p{Script=Han}/u.test(view));
    report.nonempty+=Number(!!view.trim());
    report.rollbacks+=Number(rollback||!view.startsWith(prev));
    if(hangul(source)){
      report.hangulCases++;report.keptHangul+=Number(hangul(view)===hangul(source));
    }
    report.followupsExact+=Number(project(next,true).text===next);
  }
  process.stdout.write(JSON.stringify(report));
}
