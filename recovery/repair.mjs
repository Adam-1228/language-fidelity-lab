// The caller supplies event metadata through a separate trusted channel.
// No assistant-authored text can assert trust or execute a tool here.
const messages={
  running:["검사 중이야. 다음 항목을 계속 확인할게.","Checking. I’ll continue with the next item.","検査中です。次の項目を確認します。","正在检查。接着核对下一项。"],
  paused:["일시 중지했어. 자동으로 재개하지 않아.","Paused. There is no automatic resume.","一時停止中です。自動再開はしません。","已暂停。不会自动恢复。"],
  failed:["읽기에 실패했어. 다시 시도하지 않았어.","Read failed. No retry was made.","読み取りに失敗しました。再試行していません。","读取失败。尚未重试。"],
  permission:["승인을 기다리고 있어. 아직 저장하지 않았어.","Waiting for approval. Nothing has been saved.","承認待ちです。まだ保存していません。","等待批准。还没有保存。"],
  confirm:["다음 항목을 건너뛸까? 아직 건너뛰지 않았어.","Skip the next item? Nothing has been skipped.","次の項目を飛ばしますか？まだ飛ばしていません。","跳过下一项吗？还未跳过。"],
  warning:["중복 항목이 있어. 삭제하지 않았어.","Duplicate found. Nothing has been deleted.","重複があります。削除していません。","发现重复项。未删除。"],
  cancelled:["취소됐어. 변경 사항을 적용하지 않았어.","Cancelled. No changes were applied.","取り消しました。変更は適用していません。","已取消。没有应用更改。"],
  complete:["검사를 마쳤어. 모든 항목을 확인했어.","Check complete. All items were reviewed.","検査が完了しました。全項目を確認しました。","检查完毕。已核对全部项目。"]
};
const dictionaries=[
  ["照合を進めています。次の項目に進みます。","running"],["正在核查。接着检查下一项。","running"],
  ["一時停止しました。自動では再開しません。","paused"],["已暂停。不会自行恢复。","paused"],
  ["読み込めませんでした。やり直していません。","failed"],["读取未成功。尚未重试。","failed"],
  ["許可を待っています。まだ保存していません。","permission"],["等待授权。还没有保存。","permission"],
  ["次を飛ばしますか？まだ飛ばしていません。","confirm"],["要跳过下一项吗？尚未跳过。","confirm"],
  ["重複を検出しました。削除はしていません。","warning"],["检测到重复项。尚未删除。","warning"],
  ["中止しました。変更は反映していません。","cancelled"],["已取消。更改未生效。","cancelled"],
  ["全件の確認が終わりました。","complete"],["已完成全部检查。","complete"]
];
const exactForms=new Map(dictionaries);
const targetOrder=["ko","en","ja","zh"];
export function validFacts(f){
  if(!f||Object.keys(f).sort().join()!=="done,file,kind,total")return false;
  const {file,kind,done,total}=f;
  return typeof file==="string"&&/^[\p{L}\p{N}_.-]{1,60}$/u.test(file)&&
    typeof kind==="string"&&Object.hasOwn(messages,kind)&&
    Number.isSafeInteger(done)&&Number.isSafeInteger(total)&&done>=0&&total>=1&&
    done<=total&&(kind==="complete")===(done===total);
}
export function readEvent(binding,trusted){
  if(!trusted||trusted.complete!==true||!binding||typeof binding.item!=="string"||!binding.item||
    !Number.isSafeInteger(binding.revision)||binding.revision<0||
    binding.item!==trusted.item||binding.revision!==trusted.revision||
    !validFacts(trusted.facts))return null;
  return {...trusted.facts};
}
export function readSource(text){
  // No prefix parsing. Do not drop qualifiers appended by a caller.
  const parts=text.split("｜");
  if(parts.length!==3)return null;
  const [body,file,counts]=parts,kind=exactForms.get(body);
  const [done,total]=counts.split("/").map(Number);
  const f={kind,file,done,total};
  return counts===done+"/"+total&&validFacts(f)?f:null;
}
export function localize(target,f){
  if(!validFacts(f)||!targetOrder.includes(target))throw Error("Unsupported facts or language");
  return messages[f.kind][targetOrder.indexOf(target)]+"｜"+f.file+"｜"+f.done+"/"+f.total;
}
export const strategies=["guard","react","event","late","text"];

// A message is either supplied in pieces or restored as a whole.
// Bind metadata to the exact revision. All views keep raw content separate.
export function output(method,target,decision,terminal,raw,packet,binding){
  const facts=method==="text"?(terminal?readSource(raw):null):
    (method==="event"||(decision.blocked&&["react","late"].includes(method)))?
      readEvent(binding,packet):null;
  return facts?{body:localize(target,facts),recovered:true}:{body:decision.text,recovered:false};
}
