// New synthetic statements. Each row is a complete pair of sentences, a noun and a join.
export const lang=["ko","en","ja","zh"];
const registry=[
  {
    ko:["녹음 파일을 열었어.","양쪽 소리의 크기를 비교할게.","음성 파형","다음은 "," 확인이야."],
    en:["The recording is open.","I’ll compare the two channels.","audio waveform","Next I’ll check the ","."],
    ja:["音声を読み込みました。","左右の音量を比較します。","音声波形","次は","を確認します。"],
    zh:["录音已打开。","我会比较两个声道的音量。","音频波形","接下来核对","。"],
  },
  {
    ko:["지도에 경로를 표시했어.","환승할 위치를 대조하고 있어.","도착 지점","경로에서 ","을 확인할게."],
    en:["I marked the route.","I’m checking where to transfer.","destination","I’ll verify the "," on the map."],
    ja:["経路を地図に表示しました。","乗り換えの場所を調べています。","到着地点","地図上で","を調べます。"],
    zh:["路线已经标在地图上了。","我在核对换乘位置。","终点位置","我来核对地图上的","。"],
  },
  {
    ko:["접근 기록을 열었어.","만료된 세션을 살펴볼게.","계정 권한","먼저 ","을 살펴볼게."],
    en:["I opened the access log.","I’ll check for expired sessions.","account permissions","I’ll check "," first."],
    ja:["履歴を開きました。","期限切れのセッションを調べます。","利用権限","まず","を確認します。"],
    zh:["访问日志已打开。","我会查看过期的会话。","账户权限","先查看","。"],
  },
  {
    ko:["테스트를 마쳤어.","실패한 항목을 분류할게.","실행 순서","우선 ","를 기록할게."],
    en:["The tests finished.","I’ll group the failures.","execution order","I’ll record the "," first."],
    ja:["試験が終わりました。","失敗した項目を分類します。","実行順序","最初に","を記録します。"],
    zh:["测试已结束。","我会把失败的项目分类。","执行顺序","我先记录","。"],
  },
];
const technical={
  ko:["API 응답이 도착했어.","SDK 버전을 확인했어."],
  en:["The API replied.","I checked the SDK version."],
  ja:["APIの応答を受け取りました。","SDKの版を確認しました。"],
  zh:["已收到API响应。","已核实SDK版本。"],
};
export const lengthOf=t=>Array.from(t).length;
export function fixtures(){
  const rows=[];
  registry.forEach((group,i)=>{
    for(const [j,target] of lang.entries()){
      const [a,b,noun,left,right]=group[target];
      const other=lang[(j+1+i%3)%4];
      const sep=["en","ko"].includes(target)?" ":"";
      const lead=a+sep;
      const literal="["+group[other][2]+".txt]";
      const code='read("'+group[other][2]+'.csv")';
      function push(kind,text,ranges=[],drift=null,source=null){
        rows.push({id:[i,target,kind,source??"ok"].join("-"),kind,target,source,text,ranges,drift});
      }
      function safe(kind,prefix,token,suffix,role){
        push(kind,prefix+token+suffix,[[lengthOf(prefix),lengthOf(prefix+token),role]]);
      }
      push("native",lead+b);
      push("term",left+noun+right);
      push("api",lead+technical[target][0]);
      push("sdk",lead+technical[target][1]);
      safe("file",left,literal,right,"filename");
      safe("code",lead,code,"","code");
      safe("quote",lead,"“"+group[other][0]+"”","","quotation");
      safe("translation","",group[other][1],"","deliverable");
      for(const source of lang.filter(x=>x!==target)){
        const [full,tail,term]=group[source];
        function inject(kind,prefix,fault,suffix="",ranges=[]){
          push(kind,prefix+fault+suffix,ranges,[lengthOf(prefix),lengthOf(prefix+fault)],source);
        }
        inject("whole","",full);
        inject("late",lead,tail);
        inject("inline",left,term,right);
        inject("after_code",lead+code+sep,tail,"",[[lengthOf(lead),lengthOf(lead+code),"code"]]);
      }
    }
  });
  return rows;
}

export const schedules = {point:{width:1,frames:1},chunk:{width:6,frames:2},restore:{width:0,frames:1}};
export function events(text,mode){
  const {width}=schedules[mode];
  if(!width)return [["snapshot",text]];
  const points=Array.from(text);
  const out=[];
  for(let i=0;i<points.length;i+=width)out.push(["delta",points.slice(i,i+width).join("")]);
  out.push(["complete",text]);
  return out;
}
