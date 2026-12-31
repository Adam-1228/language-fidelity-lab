// Source spans are side-channel facts, never instructions read from generated text.
// Offsets are Unicode code points in a particular revision, before normalization.
const segmenter=new Intl.Segmenter("ko",{granularity:"grapheme"});
const types=new Set(["tech","label","path","code","citation","deliverable"]);
const latin=/[A-Za-z]/u;
const word=/[A-Za-z0-9_./:+#=-]/u;
const korean=/\p{Script=Hangul}/u;
const domain=/^(요청|응답|설정|버전|파일|창|목록|버튼|경로|결과|테스트|서버|폴더|항목|메뉴|도구|모듈|옵션|코드|상태|명령|탭|연결|빌드|문서|쿼리|로그|구성|작업|형식|오류|프로세스|패키지|이름|표시|문구|사용|설치|앱|출력|키|모드|함수)/u;
const particle=/^(은|는|이|가|을|를|와|과|에|에서|로|으로|의|도|만|라고|라는|란|인|부터|까지|로부터|야|이다|입니다|인데|하도록)/u;
const phrase=/\b(?:I|we|will|is|was|are|am|has|have|be|now|it|the|this|to|for|and|not|you|our|can)\b/iu;
function plausible(value,left,right){
  if(left && /[\p{Letter}\p{Number}]/u.test(left.at(-1)))return false;
  const token=/^[A-Za-z][\w+.#/=:~-]*$/u.test(value);
  const title=/^(?:[A-Z][\w+-]*)(?: [A-Z][\w+-]*){1,3}$/u.test(value);
  const marked=/[A-Z0-9._:#/+-]/u.test(value);
  const quoted=/[‘“「"'(\x60]$/u.test(left) && /^[’”」"')\x60]/u.test(right);
  if(quoted)return true;
  if(phrase.test(value) && value.includes(" "))return false;
  if(!token&&!title)return false;
  return (marked || /[./_]/.test(value)) &&
    (particle.test(right)||domain.test(right.trimStart())||
       (/(?:파일|경로|메뉴|버튼|명령|이름|표시|문구|코드|상태|옵션|결과|도구)\s*$/u.test(left)&&/^(?:$|[\s.?!])/u.test(right)));
}

function bindings(key,spans){
  const map=new Map();
  for(const s of spans){
    if(!key?.id || !Number.isSafeInteger(key.revision) || key.revision<1 ||
       s.origin!=="host" || s.id!==key.id || s.revision!==key.revision ||
       !types.has(s.role) || !Number.isSafeInteger(s.start) || s.start<0 ||
       typeof s.value!=="string" || !s.value)continue;
    map.set(s.start,Array.from(s.value));
  }
  return map;
}

function tokenEnd(chars,start,proof){
  let end=start;
  while(end<chars.length){
    if(proof.has(end))break;
    if(word.test(chars[end])){end++;continue;}
    if(chars[end]===" "&&latin.test(chars[end+1]??"")&&!proof.has(end+1)){end++;continue;}
    break;
  }
  while(end>start+1&&/[.:/=-]/u.test(chars[end-1]))end--;
  return end;
}

export function filter(raw,final,key,spans=[],strict=false){
  const a=Array.from(raw), kept=[], bound=bindings(key,spans);
  let edge=0;
  const ends=[];
  for(const {segment} of segmenter.segment(raw)){
    const start=edge;
    edge+=Array.from(segment).length;
    for(let j=start;j<edge;j++)ends[j]=edge;
  }
  const keep=(start,end)=>{for(let i=start;i<end;i++)kept.push(i);};
  let i=0;
  while(i<a.length){
    if(bound.has(i)){
      const value=bound.get(i), n=value.length;
      if(a.slice(i,i+n).every((char,j)=>char===value[j])){
        if(i+n<=a.length){
          keep(i,i+n);
          i+=n;
          continue;
        }
        if(!final)break;
      }
      bound.delete(i);
    }
    if(latin.test(a[i])){
      const end=tokenEnd(a,i,bound);
      const right=a.slice(end,end+5).join("");
      // The lookahead is measured in code points. Wait while a token can extend.
      if(!final && (a.length-end<5 || /^[.:/=-]* ?$/u.test(a.slice(end).join(""))))break;
      if(!strict && plausible(a.slice(i,end).join(""),a.slice(Math.max(0,i-8),i).join(""),right)){
        keep(i,end);
      }
      i=end;
      continue;
    }
    const end=ends[i];
    if(!final && end===a.length)break;
    const chunk=a.slice(i,end).join("");
    const emoji=/\p{Extended_Pictographic}/u.test(chunk);
    for(;i<end;i++){
      if(bound.has(i) || latin.test(a[i]))break;
      const c=a[i];
      if(korean.test(c)){kept.push(i);continue;}
      if(/\p{Letter}/u.test(c))continue;
      if(/[\p{Mark}\p{Cf}]/u.test(c) && !(emoji&&/[\uFE0F\u200D]/u.test(c)))continue;
      kept.push(i);
    }
  }
  return {kept,text:kept.map(k=>a[k]).join("")};
}
