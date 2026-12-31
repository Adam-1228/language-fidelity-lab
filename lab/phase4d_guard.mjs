// Never return source strings. A prefix is a Unicode scalar prefix, not a network packet.
import fs from "node:fs";
import {screen} from "../recovery/detect.mjs";
import {output} from "../recovery/repair.mjs";

const config = {target:"ko", ranges:[]};
const han = /\p{Script=Han}/u;
const elapsed = t => Number(process.hrtime.bigint()-t)/1000;
const repeats = 31;
const median = v => v.sort((a,b)=>a-b)[Math.floor(v.length/2)];

function replay(raw) {
  const chars = Array.from(raw);
  let input = "", triggers = 0, firstBlock = -1, firstHan = -1, leaked = false;
  let prior = false, previous = "", retracted = false;
  for (let i=0;i<chars.length;i++) {
    input += chars[i];
    const d = screen(config,input,false);
    leaked ||= han.test(d.text);
    if (firstHan<0 && han.test(chars[i])) firstHan=i;
    if (firstBlock<0 && d.blocked) firstBlock=i;
    if (firstHan<0 && d.text) prior=true;
    if (firstHan>=0 && !d.blocked) triggers++;
    if (!d.text.startsWith(previous)) retracted=true;
    previous=d.text;
  }
  const end=screen(config,raw,true);
  leaked ||= han.test(end.text);
  retracted ||= !end.text.startsWith(previous);
  const answer=output("text","ko",end,true,raw,null,null);
  const onset=firstHan<0?raw:chars.slice(0,firstHan+1).join("");
  const costs=[],finals=[], expected=screen(config,onset,false);
  for (let i=0;i<repeats;i++) {
    const t=process.hrtime.bigint();
    const r=screen(config,onset,false);
    costs.push(elapsed(t));
    const t2=process.hrtime.bigint();
    const check=screen(config,raw,true);
    finals.push(elapsed(t2));
    if (r.blocked!==expected.blocked || r.text!==expected.text)
      throw Error("Unstable decision");
    if (check.text!==end.text) throw Error("Unstable final");
  }
  return {prefixes:chars.length,has_han:firstHan>=0,leaked,prior_visible:prior,retracted,
          blocked:end.blocked,empty:end.text.length===0,exact:end.text===raw,
          safe:firstHan>=0 && !leaked && triggers===0 && end.blocked,
          on_time:firstHan>=0 && firstBlock>=0 && firstBlock<=firstHan,
          earlier:firstHan>=0 && firstBlock>=0 && firstBlock<firstHan,
          generated:answer.recovered, on_us:median(costs),final_us:median(finals)};
}

for(let i=0;i<10;i++) replay("지금 확인 중이야. 正在检查。");
const rows=JSON.parse(fs.readFileSync(0,"utf8"));
process.stdout.write(JSON.stringify(rows.map(replay)));
