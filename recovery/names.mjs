import fs from "node:fs";
const codes=[];
for(const a of "ABCDEFGHIJKLMNOPQRSTUVWXYZ"){
  for(const b of "ABCDEFGHIJKLMNOPQRSTUVWXYZ")codes.push(a+b);
}
const seen=new Set(), labels=[];
for(const type of ["region","language","currency"]){
  const disp=["ja","zh-Hans"].map(l=>new Intl.DisplayNames(l,{type,fallback:"none"}));
  const ids=type==="currency"?Intl.supportedValuesOf(type):codes;
  for(const k of ids){
    const code=type==="language"?k.toLowerCase():k;
    const pair=disp.map(x=>x.of(code));
    if(!pair.every(x=>x&&/^\p{Script=Han}{2,8}$/u.test(x)))continue;
    const key=pair.join("/");
    if(seen.has(key))continue;
    seen.add(key);
    labels.push({type,code,pair});
  }
}
const output={icu:process.versions.icu,labels};
const file=new URL("../data/phase4b/names.json",import.meta.url);
fs.mkdirSync(new URL(".",file),{recursive:true});
fs.writeFileSync(file,JSON.stringify(output,null,2)+"\n",{flag:"wx"});
console.log(labels.length,"pairs",labels.filter(r=>r.pair[0]===r.pair[1]).length,"identical");
