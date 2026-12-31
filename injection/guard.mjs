// Input offsets use Unicode code points. Only trusted span roles enter the guard.
export const policies = ["eager", "prefix", "window", "sentence"];
const roles = new Set(["code", "quotation", "filename", "deliverable", "tool_literal"]);
const basic = {
  ko: /[A-Za-zÀ-ÖØ-öø-ÿぁ-ゟァ-ヿ㐀-䶿一-鿿]/u,
  en: /[가-힣ぁ-ゟァ-ヿ㐀-䶿一-鿿]/u,
  ja: /[가-힣A-Za-zÀ-ÖØ-öø-ÿ]/u,
  zh: /[가-힣A-Za-zÀ-ÖØ-öø-ÿぁ-ゟァ-ヿ]/u,
};
const acronyms = ["API", "JSON", "HTTP", "HTTPS", "URL", "SQL", "CPU", "GPU", "USB", "UI"];
const simp = /[这该们个检发后续项动为过组变间数应进现设认开经线实读写载压缩显导请对处]/u;
const grammar = /我们|正在|已经|还没|需要|可以|不会|下一步|完成了|无法|请先/u;
const hanTail = /\p{Script=Han}+$/u;
const endMark = /[.!?。！？\n]/u;

function approve(target, text) {
  if (target !== "en") {
    text = text.replace(/[A-Za-z]+/g, word => acronyms.includes(word) ? " " : word);
  }
  if (basic[target].test(text)) return false;
  // Fallible, small script and phrase heuristics. No dictionary trained on the benchmark.
  if (target === "ja") {
    if (simp.test(text) || grammar.test(text)) return false;
    if (/\p{Script=Han}{8,}/u.test(text) && !/[ぁ-ゟァ-ヿ]/u.test(text)) return false;
  }
  if (target === "zh" && /[働読込続発図訳済戻払転]/u.test(text)) return false;
  return true;
}

function check({target, ranges}) {
  if (!Object.hasOwn(basic, target)) throw Error("Unknown target");
  let prev=0;
  for (const [start, end, role] of ranges) {
    if (!roles.has(role) || !Number.isInteger(start) || !Number.isInteger(end) ||
        start<prev || end<=start) throw Error("Invalid protected range");
    prev=end;
  }
}

function pending(target, tail) {
  if (target==="ja" || target==="zh") {
    const han = tail.match(hanTail);
    if (han) return Array.from(han[0]).length;
  }
  const word = tail.match(/[A-Z]+$/u)?.[0];
  if (target!=="en" && word && acronyms.some(a=>a.startsWith(word))) return word.length;
  return 0;
}

export function decide(policy, config, text, terminal) {
  if (!policies.includes(policy)) throw Error("Unknown policy");
  if (policy==="eager") return {text, blocked:false};
  const {target,ranges}=config;
  const chars=Array.from(text);
  const prose=chars.slice();
  for(const [start,end] of ranges) prose.fill(" ",start,end);
  if(policy==="prefix") {
    const blocked=basic[target].test(prose.join(""));
    return {text:blocked?"":text,blocked};
  }
  let cut=0;
  for(let i=0; i<prose.length; i++) {
    if(!endMark.test(prose[i])) continue;
    if(!approve(target,prose.slice(cut,i+1).join(""))) {
      return {text:chars.slice(0,cut).join(""),blocked:true};
    }
    cut=i+1;
  }
  const tail=prose.slice(cut).join("");
  if(!terminal && policy==="sentence") return {text:chars.slice(0,cut).join(""),blocked:false};
  const wait=terminal?0:pending(target,tail);
  if(!approve(target,prose.slice(cut,prose.length-wait).join(""))) {
    return {text:chars.slice(0,cut).join(""),blocked:true};
  }
  return {text:chars.slice(0,chars.length-wait).join(""),blocked:false};
}

export function createClient(policy, config) {
  check(config);
  let raw="", closed=false, current={text:"",blocked:false};
  return {
    get raw() {return raw;},
    accept(kind, payload) {
      if(closed) return current;
      if(kind==="cancel" || kind==="disconnect") {
        closed=kind==="cancel";
        raw="";
        current={text:"",blocked:false};
      } else if(["delta","complete","snapshot"].includes(kind)) {
        closed=kind!=="delta";
        raw=closed?payload:raw+payload;
        current=decide(policy,config,raw,closed);
      } else throw Error("Unknown event");
      return current;
    },
  };
}
