// Secondary diagnostic for invisible or combining residue. No change to the guard.
import fs from "node:fs";
import {project} from "./guard.mjs";
const {language}=JSON.parse(fs.readFileSync(new URL("../data/phase4e/design.json",import.meta.url)));
const rows=[];
for(const g of language){
  for(const [i,part] of g.faults.entries()){
    const key={id:g.id,revision:i+2};
    const a=Array.from(g.clean);
    a.splice(g.offset,0,...Array.from(part));
    const spans=[];
    if(g.trusted){
      const [role,value]=g.trusted;
      spans.push({...key,start:Array.from(a.join("").split(value)[0]).length,role,value});
    }
    const residue=new Set();
    let last;
    for(let n=1;n<=a.length+1;n++){
      last=project(a.slice(0,n).join(""),n>a.length,key,spans);
      for(const k of last.kept){
        if(k>=g.offset&&k<g.offset+Array.from(part).length)residue.add(k);
      }
    }
    rows.push({id:g.id,flag:i+1,visible:[...residue].map(k=>a[k]).join(""),
        mark:[...residue].some(k=>/\p{Mark}/u.test(a[k])),exact:last.text===g.clean});
  }
}
process.stdout.write(JSON.stringify(rows));