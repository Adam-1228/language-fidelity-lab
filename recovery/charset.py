"""Build two finite repertoire differences from the Python standard library."""
import argparse
import json
from pathlib import Path

OUTPUT = Path(__file__).with_name("charset.mjs")


def repertoire(codec):
    return {chr(cp) for cp in range(0x4E00, 0xA000)
            if chr(cp).encode(codec, errors="ignore")}


def generate():
    ja, zh = repertoire("iso2022_jp"), repertoire("gb2312")
    data = {"ja": "".join(sorted(ja - zh)), "zh": "".join(sorted(zh - ja))}
    return "export const repertoire=" + json.dumps(data, ensure_ascii=False) + ";\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    if parser.parse_args().check:
        if OUTPUT.read_text(encoding="utf8") != generate():
            raise SystemExit("Changed character sets")
    else:
        with OUTPUT.open("x", encoding="utf8", newline="\n") as output:
            output.write(generate())
