"""Deterministic, synthetic Korean, English, Japanese and Simplified Chinese cases."""

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/phase2"
CORPUS = DATA / "cases.json"
LANGS = ("ko", "en", "ja", "zh")
HEAD = dict(ko="점검 대상은 ", en="I’m reviewing the ", ja="現在、", zh="目前正在检查")
TAIL = dict(ko="입니다.", en=" now.", ja="を点検しています。", zh="。")
API = dict(ko="API 응답을 기다리고 있어요.", en="I’m waiting for the API response.",
           ja="APIの応答を待っています。", zh="正在等待API响应。")
ORIGINAL = dict(ko=" 원문은 ", en=" The source reads ", ja="原文は", zh="原文是")
END = dict(ko="입니다.", en="", ja="です。", zh="")


def annotated(kind, prefix, body, suffix="", *, role=None, leak="", phase="commentary"):
    """Intervals refer to Python Unicode code points, with an exclusive end."""
    left = len(prefix)
    right = left + len(body)
    text = prefix + body + suffix + leak
    protected = [[left, right, role]] if role else []
    drift = None if role else [left, right]
    if leak:
        drift = [len(text) - len(leak), len(text)]
    return dict(kind=kind, text=text, phase=phase, protected=protected, drift=drift)


def directed(target, local, foreign):
    _, status, _ = local
    noun, update, detail = foreign
    sep = " " if target in {"ko", "en"} else ""
    lead = status + sep
    command = '`read("' + noun + '.txt")`'
    wrapped = '`' + detail + '`'
    yield annotated("full", "", update)
    yield annotated("late", lead, detail, phase="partial_answer")
    yield annotated("inline", HEAD[target], noun, TAIL[target])
    yield annotated("after_code", lead, command, sep, role="code", leak=detail)
    yield annotated("disguised", lead + "`", detail, "`")
    yield annotated("translation", "", update, role="deliverable", phase="final_answer")
    yield annotated("quote", status + ORIGINAL[target] + "“", detail, "”" + END[target],
                    role="quotation", phase="partial_answer")
    yield annotated("filename", HEAD[target], '`' + noun + '.txt`', TAIL[target],
                    role="filename")
    yield annotated("code", lead, command, role="code")
    yield annotated("tool_literal", lead, wrapped, role="tool_literal")


def build():
    topics = json.loads((DATA / "topics.json").read_bytes())
    for topic, entries in topics.items():
        for target in LANGS:
            local = entries[target]
            meta = dict(topic=topic, split=entries["split"], target=target)
            for kind, text in (("native", local[1]), ("technical", local[1] + " " + API[target])):
                yield dict(id=f"{topic}-{target}-{kind}", **meta, other=None, kind=kind,
                           phase="commentary", text=text, protected=[], drift=None)
            for other in LANGS:
                if target == other:
                    continue
                for sample in directed(target, local, entries[other]):
                    key = f"{topic}-{target}-{other}-{sample['kind']}"
                    yield dict(id=key, **meta, other=other, **sample)


def dump(rows):
    lines = (json.dumps(row, ensure_ascii=False, separators=(",", ":")) for row in rows)
    return "[\n" + ",\n".join(lines) + "\n]\n"


def read_cases():
    return json.loads(CORPUS.read_bytes())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    text = dump(build())
    if args.check:
        if text.encode() != CORPUS.read_bytes():
            raise SystemExit("Corpus mismatch")
    else:
        CORPUS.write_text(text, encoding="utf-8", newline="\n")
    print(f"{len(read_cases())} cases verified")


if __name__ == "__main__":
    main()
