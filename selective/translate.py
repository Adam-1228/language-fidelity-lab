"""Generate candidate pairs. Input to this arm is the new synthetic corpus only."""
import json
from pathlib import Path
import random
import time
from lab.phase4d import Translator
from selective.design import DATA, ROOT
from selective.render import render

WORK=ROOT/"work/phase4e"


def blinded(design, outputs):
    batch=[]
    for row in design["messages"]:
        for method in ["direct","event"]:
            batch.append((row["id"],method,row["text"],outputs[row["id"]][method]))
    for i,item in enumerate(design["controls"],1):
        batch.append((f"C{i:02d}","control",item["text"],item["ko"]))
    random.Random(405).shuffle(batch)
    key={}
    blind=[]
    for n,(ident,method,src,ko) in enumerate(batch,1):
        code=f"P{n:02d}"
        key[code]=[ident,method]
        blind.append(dict(id=code,source=src,korean=ko))
    return blind,key


def forward(engine, item):
    tok=engine.tokenizers[{"ja":"jpn_Jpan","zh":"zho_Hans"}[item["lang"]]]
    tokens=tok(item["text"],return_tensors="pt")
    with engine.torch.inference_mode():
        ids=engine.model.generate(**tokens,forced_bos_token_id=tok.convert_tokens_to_ids("kor_Hang"),
                                  num_beams=1,do_sample=False,max_new_tokens=192)
    return tok.decode(ids[0],skip_special_tokens=True).strip()


def run():
    WORK.mkdir(exist_ok=True,parents=True)
    source=json.loads((DATA/"design.json").read_bytes())
    folder=ROOT/"work/phase4d/nllb"
    engine=Translator(folder)
    from transformers import AutoTokenizer
    engine.tokenizers["jpn_Jpan"]=AutoTokenizer.from_pretrained(
        folder,src_lang="jpn_Jpan",local_files_only=True,trust_remote_code=False)
    for language in ("jpn_Jpan","zho_Hans"):
        tok=engine.tokenizers[language]
        assert tok("test")["input_ids"][0]==tok.convert_tokens_to_ids(language)
    forward(engine,dict(lang="zh",text="现在开始检查。"))
    results={}
    for item in source["messages"]:
        start=time.perf_counter_ns()
        text=forward(engine,item)
        ms=round((time.perf_counter_ns()-start)/1e6,3)
        results[item["id"]]=dict(direct=text,ms=ms,event=render(item["record"]))
        print("Synthetic messages",len(results),flush=True)
    blind,key=blinded(source,results)
    for name,body in [("translations",results),("key",key),("blind",blind)]:
        with (WORK/(name+".json")).open("x",encoding="utf8",newline="\n") as f:
            json.dump(body,f,ensure_ascii=False,indent=2)
            f.write("\n")


if __name__=="__main__":
    run()
