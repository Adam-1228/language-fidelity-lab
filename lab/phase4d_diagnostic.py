"""Post hoc reverse-direction check on public synthetic 4C pairs only."""
from lab.phase4d import ROOT, Translator, compare
from lab.phase4d_run import verify_lock, require
import json


def prior_pairs():
    source = ROOT / "data/phase4c"
    def read(name):
        return json.loads((source/f"{name}.json").read_bytes())
    responses = {r["id"]:r["text"] for r in read("responses") if r["arm"] == "faithful"}
    ok = {(j["id"], j["text"]) for j in read("judgments") if j["verdict"] == "OK"}
    for r in read("items"):
        if (r["source"], r["target"]) == ("zh", "ko"):
            ko = responses[r["id"]]
            require((r["id"], ko) in ok)
            yield r["id"], r["text"], ko


def run():
    verify_lock()
    engine = Translator(ROOT/"work/phase4d/nllb")
    lang_ids = {}
    for code, tok in engine.tokenizers.items():
        lang_ids[code] = tok.convert_tokens_to_ids(code)
        require(tok("test")["input_ids"][0] == lang_ids[code])
    require(len(set(lang_ids.values())) == 2)
    rows = []
    for ident, src, ko in prior_pairs():
        back = engine.translate(ko, reverse=True)
        value = compare(src, back)
        rows.append(dict(id=ident, reverse=back, score=round(value,5), passes=value>=.45))
    return dict(post_hoc=True, synthetic_only=True, language_ids=lang_ids, pairs=rows)


if __name__ == "__main__":
    data = run()
    with (ROOT/"work/phase4d/synthetic_check.json").open("x", encoding="utf8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print([(item["id"],item["score"]) for item in data["pairs"]])
