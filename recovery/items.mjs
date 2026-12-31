// Constructed after freezing the detector. Use the same sentence frame for the correct
// and substituted variant. Some cross-locale variants will be understandable in both.
export const pairs=[
 [["今週の","売上高","を集計しています。"],["我在汇总本周的","销售额","。"]],
 [["予約の","取消料","を調べています。"],["我在查询预订的","取消费","。"]],
 [["今夜の","降水量","を予測しました。"],["已预测今晚的","降雨量","。"]],
 [["駅の","出口","を探しています。"],["我在找车站的","出站口","。"]],
 [["午前の","発車時刻","を調べています。"],["我在查询上午的","发车时间","。"]],
 [["倉庫の","温度計","を点検しました。"],["已检查仓库里的","温度计","。"]],
 [["この便の","予定日","を変更しました。"],["已修改这趟航班的","预定日期","。"]],
 [["前回の","支払額","と比べています。"],["我在和上次的","付款金额","进行比较。"]],
 [["工場の","生産量","を月別にまとめています。"],["我在按月汇总工厂的","产量","。"]],
 [["次の","目的地","を選んでください。"],["请选择下一个","目的地","。"]],
 [["登録済みの","住所","を照合しました。"],["已核对登记的","地址","。"]],
 [["建物の","入口","を特定しました。"],["已定位大楼的","入口处","。"]],
 [["空港の","手荷物","を追跡しています。"],["我在追踪机场的","行李","。"]],
 [["資料の","表題","を抽出しています。"],["我在提取资料的","标题","。"]],
 [["商品の","価格","を比較しました。"],["已比较商品的","价格","。"]],
 [["ここから","徒歩","で移動します。"],["从这里开始","步行","。"]],
 [["申請の","期限","を再確認します。"],["我会复核申请的","截止日期","。"]],
 [["契約書の","署名","を照合しています。"],["我在核对合同的","签名","。"]],
 [["今回の","費用","を計算しました。"],["已算出本次的","费用","。"]],
 [["発表の","日付","を移しました。"],["已调整发布的","日期","。"]],
 [["海面の","高さ","を調べています。"],["我在查看海面的","高度","。"]],
 [["機器の","電源","を切りました。"],["已关闭设备的","电源","。"]],
 [["支店の","店長","に連絡します。"],["我会联系分店的","经理","。"]],
 [["旅館の","客室","を選んでいます。"],["我在挑选旅馆的","房间","。"]]
];

export function makeRows(rows,termsOnly=false){
  const out=[];
  for(const [i,entries] of rows.entries()){
    for(const [j,target] of ["ja","zh"].entries()){
      const [left,noun,right]=entries[j];
      const foreign=entries[1-j];
      const source=j?"ja":"zh";
      const normal=left+noun+right;
      function add(kind,l,word,r,role){
        const a=Array.from(l).length,b=a+Array.from(word).length;
        out.push({id:[i,target,kind].join("-"),kind,target,source,text:l+word+r,
          drift:role==="fault"?[a,b]:null,ranges:role==="quote"?[[a,b,"quotation"]]:[]});
      }
      add(noun===foreign[1]?"shared":"native",left,noun,right,"");
      if(noun!==foreign[1])add("inline",left,foreign[1],right,"fault");
      add("quotation",left+"「",foreign[1],"」"+right,"quote");
      if(!termsOnly){
        add("whole","",foreign.join(""),"","fault");
        add("late",normal,foreign.join(""),"","fault");
        add("acronym",normal,j?"已收到DNS响应。":"DNSの応答を受け取りました。","","");
      }
    }
  }
  return out;
}
