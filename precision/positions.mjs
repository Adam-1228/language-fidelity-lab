// Post hoc positional stress. Reuse the unchanged 4F guard. The host knows where
// the complete file should start. It does not supply slices of a damaged name.
import fs from 'node:fs';
import {filter} from './guard.mjs';

const result=[];
for(const {id,file,line} of JSON.parse(fs.readFileSync(0,'utf8'))){
  const clean=Array.from(line);
  const start=Array.from(line.split(file)[0]).length;
  if(line.split(file).length!==2)throw Error('one file expected');
  for(const [kind,part] of [['mark-last','OK\u0301'],['mark-first','\u0301OK']]){
    for(let gap=0;gap<=clean.length;gap++){
      const key={id,revision:1};
      const a=[...clean];
      const n=Array.from(part).length;
      a.splice(gap,0,...Array.from(part));
      const span={...key,origin:'host',role:'path',value:file,start:start+(gap<=start?n:0)};
      const inside=gap>start && gap<start+Array.from(file).length;
      const zone=inside?'file':/[0-9]/u.test(clean[gap]??'')?'number':'other';
      let leaked=false,shown='',drops=0;
      for(let step=1;step<=a.length+1;step++){
        const view=filter(a.slice(0,step).join(''),step>a.length,key,[span],true);
        if(view.kept.some(j=>j>=gap&&j<gap+n))leaked=true;
        if(!view.text.startsWith(shown))drops++;
        shown=view.text;
      }
      result.push({id,kind,gap,zone,leaked,drops,shown});
    }
  }
}
process.stdout.write(JSON.stringify(result));
