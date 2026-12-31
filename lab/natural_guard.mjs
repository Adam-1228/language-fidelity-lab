// Read original prose only from local stdin. Return counters, never source strings.
import fs from "node:fs";
import {screen} from "../recovery/detect.mjs";
import {output} from "../recovery/repair.mjs";

const target="ko", config={target,ranges:[]};
const rows=JSON.parse(fs.readFileSync(0,"utf8"));
const results=rows.map(text=>{
  // Same decision path for every message, irrespective of human labels.
  const d=screen(config,text,true);
  const result=output("text",target,d,true,text,null,null);
  return {blocked:d.blocked,exact:d.text===text,empty:d.text.length===0,
          generated:result.recovered,reason:d.reason};
});
const coverage=JSON.parse(process.argv[2]);
for(const position of coverage){
  const chars=Array.from(rows[position-1]);
  let prefix="";
  let leaks=0;
  for(const ch of chars){
    prefix+=ch;
    if(screen(config,prefix,false).text)leaks++;
  }
  results[position-1].prefixes=chars.length;
  results[position-1].visiblePrefixes=leaks;
}
process.stdout.write(JSON.stringify(results));
