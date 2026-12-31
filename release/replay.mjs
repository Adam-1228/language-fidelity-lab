// Offline replay of the frozen decision logic. No browser or network calls.
import fs from 'node:fs';
import {decide,stage} from './gate.mjs';

const items=JSON.parse(fs.readFileSync(0,'utf8'));
const records=[];
for(const [req,anchor,primary,journal] of items){
  const packet={...req,anchor,primary};
  const {candidate,count}=stage(packet);
  let reads=0;
  const result=await decide(packet,candidate,async()=>{reads++;return journal;});
  const writes=req.flash?[candidate,result.text]:[result.text];
  records.push([candidate,count,result.action,result.via,reads,writes]);
}
process.stdout.write(JSON.stringify(records));
