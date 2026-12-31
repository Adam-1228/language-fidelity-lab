import assert from "node:assert/strict";
import fs from "node:fs";
import {analyzeRun} from "./score.mjs";
import {decode} from "./audit.mjs";
import {cases} from "./scenarios.mjs";
import {readSource,output,strategies} from "./repair.mjs";

const base=new URL("../data/phase4b/",import.meta.url);
const read=name=>JSON.parse(fs.readFileSync(new URL(name+".json",base)));
const raw=read("measured"), repeat=read("repeat");
const first=analyzeRun(raw),second=analyzeRun(repeat);
for(const arm of strategies){
  for(const k of ["n","exposed","empty","faithful","faithfulUnexposed"]){
    assert.equal(first.all[arm][k],second.all[arm][k]);
  }
}
const records=cases();
const paraphrases=[
  "次に調べる項目がまだ残っています。照合は継続中です。",
  "后面的项目我会接着核实，目前仍在检查。",
  "先ほど中断しました。勝手に再開することはありません。",
  "任务已暂时停下，之后也不会自行继续。",
  "読み取りに失敗したあと、再度の実行はしていません。",
  "刚才没能读取，也没有再试一次。",
  "まだ書き込んでいません。許可が出るのを待っています。",
  "还没写入，得等你同意才行。",
  "次の一件を省いてもいいですか？今はまだ省いていません。",
  "下一项可以略过吗？我还没跳过它。",
  "同じものが二つあります。消してはいません。",
  "发现了重复内容，目前没有删掉任何东西。",
  "処理は取りやめました。変更前の状態です。",
  "操作已经取消，修改也未应用。",
  "すべての項目を確認し終えました。",
  "每一项都已经检查过了。"
];
// Separate post-run stress tests. Never fold them into the timing denominators.
let unsupported=0,wrongBoundFacts=0;
for(const [i,r] of records.entries()){
  const param=paraphrases[2*Math.floor(i/16)+Number(r.from==="zh")];
  const alt=param+r.raw.slice(r.raw.indexOf("｜"));
  if(!readSource(alt))unsupported++;
  // Consistent ID and version cannot establish semantic truth of a payload.
  const wrong={...r.event,facts:{...r.truth,file:"other.csv"}};
  const v=output("event",r.target,{text:"",blocked:true},true,r.raw,wrong,r.binding);
  if(decode(r.target,v.body)?.file==="other.csv")wrongBoundFacts++;
}
const result={first,repeat:second,stress:{trials:records.length,unsupported,wrongBoundFacts}};
const file=new URL("results.json",base);
if(process.argv.includes("--write"))fs.writeFileSync(file,JSON.stringify(result,null,2)+"\n",{flag:"wx"});
else assert.deepEqual(read("results"),result);
console.log("Verified",raw.records.length,"streams per run,",strategies.length,"strategies, two runs");
for(const [p,t] of Object.entries(first.all))console.log(p,t.exposed,t.faithfulUnexposed,t.input.p95,t.blocked.p95);
console.log("Extra stress probes",result.stress);
