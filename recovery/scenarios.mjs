// Synthetic source templates are separate from the target renderer and scorer.
const sources={
  running:["照合を進めています。次の項目に進みます。","正在核查。接着检查下一项。"],
  paused:["一時停止しました。自動では再開しません。","已暂停。不会自行恢复。"],
  failed:["読み込めませんでした。やり直していません。","读取未成功。尚未重试。"],
  permission:["許可を待っています。まだ保存していません。","等待授权。还没有保存。"],
  confirm:["次を飛ばしますか？まだ飛ばしていません。","要跳过下一项吗？尚未跳过。"],
  warning:["重複を検出しました。削除はしていません。","检测到重复项。尚未删除。"],
  cancelled:["中止しました。変更は反映していません。","已取消。更改未生效。"],
  complete:["全件の確認が終わりました。","已完成全部检查。"]
};
export function cases(){
  const rows=[];
  const files=["서울-12.csv","調査.tsv","清单.json","batch_91.txt"];
  for(const [kind,source] of Object.entries(sources)){
    for(const target of ["ko","en","ja","zh"]){
      for(let k=0;k<4;k++){
        const index=target==="ja"?1:target==="zh"?0:k%2;
        const total=[1,10,114,2031][k],file=files[k];
        const done=kind==="complete"?total:[0,3,87,2001][k];
        const body=source[index];
        const raw=[body,file,done+"/"+total].join("｜");
        const start=Array.from(body).length+1;
        const ranges=[[start,start+Array.from(file).length,"filename"]];
        const id=[kind,target,k].join("-");
        const binding={item:id,revision:2};
        const truth={kind,file,done,total};
        const event={...binding,complete:true,facts:{...truth}};
        rows.push({id,from:index?"zh":"ja",target,binding,raw,ranges,truth,event});
      }
    }
  }
  return rows;
}
