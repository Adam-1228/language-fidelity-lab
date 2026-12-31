"""Single forward translation with the existing, local, 4D research model."""
from time import perf_counter
from precision.corpus import ROOT, dataset, save
from precision.study import freeze_check
from lab.phase4d import Translator
from selective.translate import forward


def translate():
    freeze_check()
    path = ROOT / "work/phase4d/nllb"
    engine = Translator(path)
    from transformers import AutoTokenizer
    engine.tokenizers['jpn_Jpan']=AutoTokenizer.from_pretrained(
        path,src_lang='jpn_Jpan',local_files_only=True,trust_remote_code=False)
    for lang in ('jpn_Jpan','zho_Hans'):
        tok=engine.tokenizers[lang]
        assert tok("test")["input_ids"][0]==tok.convert_tokens_to_ids(lang)
    forward(engine,dict(lang="zh",text="准备中。"))
    output={}
    for m in dataset()["messages"]:
        t=perf_counter()
        text=forward(engine,dict(lang=m['lang'],text=m['source']))
        output[m["id"]]=dict(ko=text,ms=round((perf_counter()-t)*1000,3))
    save(ROOT/"work/phase4f/machine.json",output)
    print("Forward-only translations",len(output))


if __name__=="__main__":
    translate()
