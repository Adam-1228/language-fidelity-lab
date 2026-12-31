// Strict inverse grammar for the full displayed sentence. Deliberately separate
// from the rendering code. No event metadata or renderer lookup during decoding.
import assert from "node:assert/strict";
import {readSource,localize,readEvent,output} from "./repair.mjs";
const keys=["running","paused","failed","permission","confirm","warning","cancelled","complete"];
const expected={
  ko:[/^검사 중이야\. 다음 항목을 계속 확인할게\.$/,/^일시 중지했어\. 자동으로 재개하지 않아\.$/,
    /^읽기에 실패했어\. 다시 시도하지 않았어\.$/,/^승인을 기다리고 있어\. 아직 저장하지 않았어\.$/,
    /^다음 항목을 건너뛸까\? 아직 건너뛰지 않았어\.$/,/^중복 항목이 있어\. 삭제하지 않았어\.$/,
    /^취소됐어\. 변경 사항을 적용하지 않았어\.$/,/^검사를 마쳤어\. 모든 항목을 확인했어\.$/],
  en:[/^Checking\. I’ll continue with the next item\.$/,/^Paused\. There is no automatic resume\.$/,
    /^Read failed\. No retry was made\.$/,/^Waiting for approval\. Nothing has been saved\.$/,
    /^Skip the next item\? Nothing has been skipped\.$/,/^Duplicate found\. Nothing has been deleted\.$/,
    /^Cancelled\. No changes were applied\.$/,/^Check complete\. All items were reviewed\.$/],
  ja:[/^検査中です。次の項目を確認します。$/,/^一時停止中です。自動再開はしません。$/,
    /^読み取りに失敗しました。再試行していません。$/,/^承認待ちです。まだ保存していません。$/,
    /^次の項目を飛ばしますか？まだ飛ばしていません。$/,/^重複があります。削除していません。$/,
    /^取り消しました。変更は適用していません。$/,/^検査が完了しました。全項目を確認しました。$/],
  zh:[/^正在检查。接着核对下一项。$/,/^已暂停。不会自动恢复。$/,
    /^读取失败。尚未重试。$/,/^等待批准。还没有保存。$/,
    /^跳过下一项吗？还未跳过。$/,/^发现重复项。未删除。$/,
    /^已取消。没有应用更改。$/,/^检查完毕。已核对全部项目。$/]
};
export function decode(target,body){
  const fields=body.split("｜");
  if(fields.length!==3)return null;
  const [sentence,file,values]=fields;
  const match=/^(0|[1-9]\d*)\/([1-9]\d*)$/.exec(values);
  const kind=keys[expected[target].findIndex(rx=>rx.test(sentence))];
  if(!match||!kind)return null;
  return {kind,file,done:Number(match[1]),total:Number(match[2])};
}
export function diagnostics(rows){
  let unsupported=0,declined=0,invalid=0,refused=0,mutations=0;
  for(const r of rows){
    assert.deepEqual(readSource(r.raw),r.truth);
    const text=localize(r.target,r.truth);
    assert.deepEqual(decode(r.target,text),r.truth);
    const [prose,file,n]=text.split("｜");
    const other=rows.find(x=>x.truth.kind!==r.truth.kind&&x.target===r.target);
    for(const s of [prose+"｜other.csv｜"+n,prose+"｜"+file+"｜1/999",text.replace(prose,prose.slice(1)),
        text.replace(prose,localize(r.target,other.truth).split("｜")[0])]){
      assert.notDeepEqual(decode(r.target,s),r.truth);
      mutations++;
    }
    const variants=[r.raw.replace("｜",r.from==="ja"?"要注意。｜":"请注意。｜"),
      r.raw+(r.from==="ja"?" 残りは保留です。":" 剩余部分待定。"),
      r.raw.replace("｜"," / ")];
    for(const s of variants){
      unsupported++;
      if(!readSource(s))declined++;
    }
    for(const evt of [null,{...r.event,revision:1},{...r.event,item:"wrong"},
        {...r.event,complete:false},{...r.event,facts:{...r.truth,done:r.truth.total+1}}]){
      invalid++;
      if(!readEvent(r.binding,evt)&&!output("react",r.target,{text:"",blocked:true},true,r.raw,evt,r.binding).recovered)refused++;
    }
  }
  assert.equal(unsupported,declined);
  assert.equal(invalid,refused);
  return {unsupported,declined,invalid,refused,mutations};
}
