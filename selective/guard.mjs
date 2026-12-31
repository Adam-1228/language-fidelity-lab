// Only the host may supply a binding and typed spans. Prose cannot authorize itself.
const safeTerms = new Set(("AI API ASCII CLI CPU CSS CSV DNS ESLint GPU HTML HTTP HTTPS ID IDE IP JSON JS JWT " +
  "PDF REST SDK SQL SSH TCP UI URL USB UTF-8 UUID VS XML YAML ZIP Chrome Codex Docker Git GitHub JavaScript " +
  "Node.js OpenAI PowerShell Python React Rust TypeScript Windows npm pip pytest git README.md OK").split(" "));
const roles = new Set(["path","code","label","citation","deliverable"]);
const latin=/[A-Za-z]/u;
const letter=/\p{Letter}/u;
const ko=/\p{Script=Hangul}/u;
const atom=/[A-Za-z0-9_./:+-]/u;
const tail=/[.:/+-]$/u;
function sameKey(key,record){
  return !!key && !!record && typeof key.id==="string" && key.id.length>0 &&
    Number.isSafeInteger(key.revision) && key.revision>0 &&
    key.id===record.id && key.revision===record.revision;
}

export function verified(key, proof, last){
  if(!sameKey(key,proof) || proof.verified!==true || !Number.isSafeInteger(proof.seq) ||
      proof.seq<=last || !["complete","failed","canceled","unknown","not_started","progress"].includes(proof.status)) return null;
  return proof.status;
}

export function project(raw, final=false, key=null, trusted=[]){
  const chars=Array.from(raw), kept=[];
  const byStart=new Map();
  for(const span of trusted){
    if(!sameKey(key,span) || !roles.has(span.role) || typeof span.value!=="string" ||
       !span.value.length || !Number.isSafeInteger(span.start) || span.start<0) continue;
    byStart.set(span.start,Array.from(span.value));
  }
  let dropped=false, pending=false, gap=-1;
  const keep=(a,b)=>{
    if(gap>=0){for(let i=gap;i<a;i++)kept.push(i);gap=-1;}
    for(let i=a;i<b;i++)kept.push(i);
  };
  for(let i=0;i<chars.length;){
    const typ=byStart.get(i);
    if(typ){
      const seen=chars.slice(i,i+typ.length);
      if(seen.every((v,j)=>v===typ[j])){
        if(seen.length===typ.length){keep(i,i+typ.length);i+=typ.length;continue;}
        if(!final){pending=true;break;}
      }
    }
    const c=chars[i];
    if(gap>=0 && /[ \t]/.test(c)){i++;continue;}
    if(latin.test(c)){
      let j=i+1;
      while(j<chars.length && atom.test(chars[j]) && !byStart.has(j))j++;
      if(j===chars.length && !final){pending=true;break;}
      while(j>i+1 && tail.test(chars[j-1]))j--;
      const term=chars.slice(i,j).join("");
      if(safeTerms.has(term))keep(i,j);
      else{dropped=true;gap=j;}
      i=j;continue;
    }
    if(letter.test(c) && !ko.test(c)){dropped=true;gap=i+1;i++;continue;}
    keep(i,i+1);i++;
  }
  if(final && gap>=0)keep(chars.length,chars.length);
  return {text:kept.map(j=>chars[j]).join(""),kept,dropped,pending};
}
