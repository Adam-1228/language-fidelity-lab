import {project,verified} from "./guard.mjs";

const messages={
  complete:"result.csv의 6행 변환을 확인했어.",
  progress:"result.csv에 6행 중 3행이 기록됐어. 작업은 아직 종료되지 않았어.",
  canceled:"실행 중단을 확인했어. 일부 결과가 남아 있을 수 있어.",
  failed:"작업이 오류로 종료됐어. 결과는 확정하지 않았어.",
  not_started:"작업을 시작하지 않았어.",
  unknown:"작업 결과를 아직 확인할 수 없어."
};

export function display(key, packet, seq){
  const state=verified(key,packet,seq);
  if(!state)return null;
  const text=messages[state];
  const spans=text.startsWith("result.csv")?[{...key,role:"path",value:"result.csv",start:0}]:[];
  const view=project(text,true,key,spans);
  if(view.text!==text)throw Error("Status distorted");
  return {text,seq:packet.seq,state};
}
