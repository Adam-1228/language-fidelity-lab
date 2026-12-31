// Bundled with the frozen guard and fixture modules by report.mjs.
const el=id=>document.getElementById(id);
const labels=["즉시 표시","매번 문자 검사","선택적 보류","문장 보류"];
const ms=x=>x==null?"—":x.toFixed(1)+" ms";
const ratio=a=>a.join(" / ");
let selected="point";
function display(mode){
  selected=mode;
  const s=study.summary;
  const counts=s.byMode[mode];
  const timing=el("run").value==="first"?counts:s.repeat.timing[mode];
  for(const btn of document.querySelectorAll("[data-mode]")){
    btn.setAttribute("aria-pressed",String(mode===btn.dataset.mode));
  }
  const {pair,nouns}=study.groups[mode];
  el("scope").textContent="선택적 보류　·　일본어 ↔ 중국어 "+ratio(pair)+"회 방지　·　그중 명사 치환 "+ratio(nouns)+"회 방지";
  el("grid").replaceChildren();
  policies.forEach((p,i)=>{
    const tr=document.createElement("tr");
    const m=counts[p],t=timing[p];
    for(const x of [labels[i],ratio([m.prevented,m.faults]),m.transient,ratio([m.cleanLost,m.clean]),ms(t.delay.p95),ms(t.decision.p95)]){
      const td=document.createElement("td");
      td.textContent=x;
      tr.append(td);
    }
    el("grid").append(tr);
  });
  el("lag").textContent="첫 글자 지연 중앙값은 선택적 보류 "+ms(timing.window.delay.p50)+", 문장 보류 "+ms(timing.sentence.delay.p50)+"였다. 두 방식 모두 온전히 전달한 정상문 "+timing.window.delay.n+"개를 기준으로 했다.";
}
for(const button of document.querySelectorAll("[data-mode]"))button.onclick=()=>display(button.dataset.mode);
el("run").onchange=()=>display(selected);
const notes=[
  "첫 두 한자만 보일 때는 기본 검사를 통과한다. 다음 글자까지 보낸 뒤 결과를 비교해 보자.",
  "명사 속 한자 차이를 검사기가 구별하지 못했다. 문장 끝까지 기다려도 잘못된 명사가 통과한다.",
  "올바르게 전달된 첫 문장은 선택적 보류와 문장 보류에서 남는다.",
  "SDK는 정상 약어지만 목록에 없어 두 강화 방식 모두 두 번째 문장을 누락한다.",
  "인용문 구간은 발신 측에서 미리 표시했다. 다른 언어를 그대로 유지하는 것이 올바른 결과다.",
  "짧은 중국어 문장을 일본어로 잘못 허용했다. 실제 판정 규칙의 한계를 보여 준다."
];
const catalog=new Map(fixtures().map(row=>[row.id,row]));
function preview(reset){
  const select=el("sample");
  const row=catalog.get(select.value);
  const parts=events(row.text,"point");
  const bar=el("step");
  bar.max=parts.length;
  if(reset)bar.value=select.selectedIndex===0?2:parts.length;
  const step=Number(bar.value);
  el("pos").textContent=step+" / "+parts.length+(step===parts.length?"  완료":"");
  el("demo").replaceChildren();
  policies.forEach((p,i)=>{
    const c=createClient(p,{target:row.target,ranges:row.ranges});
    let d;
    for(const [kind,text] of parts.slice(0,step))d=c.accept(kind,text);
    const box=document.createElement("div");
    const title=document.createElement("small");
    title.textContent=labels[i]+(d.blocked?" · 거부":d.text===c.raw?" · 표시":" · 대기");
    box.append(title);
    if(!d.text)box.append("표시된 내용 없음");
    else if(row.drift&&lengthOf(d.text)>row.drift[0]){
      const chars=Array.from(d.text);
      const [a,b]=row.drift,mark=document.createElement("mark");
      mark.textContent=chars.slice(a,b).join("");
      box.append(chars.slice(0,a).join(""),mark,chars.slice(b).join(""));
    }else box.append(d.text);
    el("demo").append(box);
  });
  el("explain").textContent=notes[select.selectedIndex];
}
el("sample").onchange=()=>preview(true);
el("step").oninput=()=>preview(false);
for(const [id,diff] of [["back",-1],["next",1],["end",10000]]){
  el(id).onclick=()=>{
    const bar=el("step");
    bar.value=Number(bar.value)+diff;
    preview(false);
  };
}
display("point");
preview(true);
