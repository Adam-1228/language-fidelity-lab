import {repertoire} from "./charset.mjs";

// Evidence about normal spellings in a locale, not a proof of a writer's language.
const unique={ja:new Set(repertoire.ja),zh:new Set(repertoire.zh)};
const latinTerms=["API","CLI","CSV","CSS","CPU","GPU","HTML","HTTP","HTTPS","ID","JSON","PDF","SDK","SQL","SSH","UI","URL","USB","UTF","XML","ZIP"];
const zhPhrases=/我们|你们|正在|已经|接下来|我会|还没|需要先|下一步|我在|已完成|已结束|请先|无法|没有|已打开|请问|是否|这个|文件夹|用户|点击|软件|数据|声音|音频|记录|设置|权限|顺序/u;
const jaPhrases=/音声|到着|権限|実行|手順|確認中|再試行|失敗|更新済|見出|取込|書込|終了|読込|進捗|保存先|未対応|見積|利用者|受付|設定|履歴|状態|参照先/u;
const nonHan=/[\p{Script=Hangul}\p{Script=Hiragana}\p{Script=Katakana}]/u;
const han=/\p{Script=Han}/u;
const kana=/[\p{Script=Hiragana}\p{Script=Katakana}]/u;
const ends=/[。！？.!?\n]/u;
const trusted=new Set(["filename","code","quotation","tool_literal","deliverable"]);

export function conflict(target,s){
  if(target!=="en"){
    for(const word of s.match(/\p{Script=Latin}+/gu)??[])if(!latinTerms.includes(word))return "latin";
  }
  if(target==="en")return (han.test(s)||nonHan.test(s))?"script":"";
  if(target==="ko")return (han.test(s)||kana.test(s))?"script":"";
  if(/\p{Script=Hangul}/u.test(s)||(target==="zh"&&kana.test(s)))return "script";
  const other=target==="ja"?"zh":"ja";
  if((target==="ja"?zhPhrases:jaPhrases).test(s))return "phrase";
  for(const ch of s)if(unique[other].has(ch))return "repertoire";
  return "";
}

export function screen({target,ranges=[]},input,final){
  if(!["ko","en","ja","zh"].includes(target))throw Error("Unsupported target");
  const chars=Array.from(input), prose=chars.slice();
  let prev=0;
  for(const [l,r,role] of ranges){
    if(!trusted.has(role)||!Number.isInteger(l)||!Number.isInteger(r)||l<prev||r<=l)throw Error("Invalid span");
    prose.fill(" ",l,r);
    prev=r;
  }
  let cut=0;
  const veto=reason=>({text:chars.slice(0,cut).join(""),blocked:true,reason});
  for(let i=0;i<prose.length;i++){
    if(!ends.test(prose[i]))continue;
    const why=conflict(target,prose.slice(cut,i+1).join(""));
    if(why)return veto(why);
    cut=i+1;
  }
  const tail=prose.slice(cut).join("");
  const pending=(!final&&target!=="en")?tail.match(/[A-Z]+$/u)?.[0]:"";
  const n=pending&&latinTerms.some(v=>v.startsWith(pending))?pending.length:0;
  // Examine pending Han for decisive evidence even before the run can be released.
  const why=conflict(target,n?tail.slice(0,-n):tail);
  if(why)return veto(why);
  let right=chars.length-n;
  if(!final && (target==="ja"||target==="zh")){
    while(right>cut&&han.test(prose[right-1]))right--;
  }
  return {text:chars.slice(0,right).join(""),blocked:false,reason:""};
}
