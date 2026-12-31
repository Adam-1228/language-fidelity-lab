"""Build an offline viewer for recorded results, with no inference calls."""
import json
import sys
from pathlib import Path

from .analyze import evaluate, read, render_completion


def build(out):
    summary = evaluate()
    assert summary == read("summary")
    cases = read("items")
    states = read("states")
    for text,score in zip(read("responses"),summary["scored"],strict=True):
        row=next(item for item in cases if item["id"]==text["id"])
        row[text["arm"]]={**score,"text":text["text"]}
    claims = cases[-6:]
    for row in states:
        row["localized"]=[render_completion(claim["target"],claim["faithful"]["text"],row,
                          claim["faithful"]["valid"]) for claim in claims]
    content=json.dumps(dict(items=cases,states=states,summary=summary),ensure_ascii=False)
    source=Path(__file__).with_name("viewer.html").read_text(encoding="utf8")
    html=source.replace("/*PAYLOAD*/","const study="+content.replace("<","\\u003c")+";")
    out.parent.mkdir(parents=True,exist_ok=True)
    with out.open("x",encoding="utf8",newline="\n") as f:
        f.write(html)


if __name__=="__main__":
    build(Path(sys.argv[1]) if len(sys.argv)>1 else Path("work/phase4c-view.html"))
