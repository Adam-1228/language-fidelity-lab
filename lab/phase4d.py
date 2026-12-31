"""Offline recovery and prespecified proxy metrics. No hosted inference."""
from collections import Counter
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess
import time
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/phase4d"
HAN = re.compile(r"[\u3400-\u9fff\uf900-\ufaff\U00020000-\U000323af]")
KO = re.compile("[가-힣]")
LITERAL = re.compile(r"[a-zA-Z][a-zA-Z0-9_./-]*[a-zA-Z0-9_]|[a-zA-Z]|\d+(?:[.:/,-]\d+)*")
# Conservative alarms for gross state changes. They cannot bind an action to its object.
CUES = {
    "negation": (r"没|未|无法|不能|不[是会能再要到用]|别", r"않|없|못|아니|아직|안\s|마세요|말아|말고|불가"),
    "complete": (r"已.{0,10}(?:完|结束|成功)|完成了|结束了", r"완료했|완료됐|완료되었|완료하였|마쳤|끝났|끝냈|성공했|완료했습"),
    "future": (r"我会|我们会|将要|我将|接下来|打算|准备要", r"할게|하겠|할 예정|계획|할 거|하겠습니다|다음으|이어서|예정"),
    "approval": (r"批准|授权|同意|许可", r"승인|허가|권한|동의|허용"),
    "question": (r"[？?]", r"[？?]"),
}


def quantile(nums, p):
    return sorted(nums)[math.ceil(len(nums)*p)-1] if nums else None


def plan(raw):
    """No future text or human label is supplied to this policy."""
    if not KO.search(raw) and len(HAN.findall(raw)) <= 5:
        return []
    if not KO.search(raw):
        return [(0, len(raw))]
    result = []
    for group in re.finditer("[^가-힣]+", raw):
        hits = list(HAN.finditer(group.group()))
        if hits:
            result.append((group.start()+hits[0].start(), group.start()+hits[-1].end()))
    return result


def normalized(s):
    return "".join(c for c in unicodedata.normalize("NFKC", s).casefold() if c.isalnum())


def compare(reference, back):
    """Mean multiset character n-gram F1, orders 1..3 with effective order."""
    a, b = normalized(reference), normalized(back)
    scores = []
    for k in range(1, min(3, max(len(a), len(b)))+1):
        left = Counter(a[i:i+k] for i in range(len(a)-k+1))
        right = Counter(b[i:i+k] for i in range(len(b)-k+1))
        scores.append(2*(left & right).total() / (left.total()+right.total()))
    return sum(scores)/len(scores) if scores else 0.0


def assess(raw, translations, backs):
    spans = plan(raw)
    if not spans or len(translations) != len(spans) or len(backs) != len(spans):
        raise ValueError("Incomplete translation")
    candidate = raw
    for (lo, hi), text in reversed(list(zip(spans, translations, strict=True))):
        candidate = candidate[:lo] + text + candidate[hi:]
    scores, changes = [], set()
    for (lo, hi), text, back in zip(spans, translations, backs, strict=True):
        src = raw[lo:hi]
        scores.append(compare(src, back))
        for name, (zh, ko) in CUES.items():
            if bool(re.search(zh, src)) != bool(re.search(ko, text)):
                changes.add(name)
    literals_ok = LITERAL.findall(raw) == LITERAL.findall(candidate)
    korean = (all(KO.search(text) for text in translations) and
              not re.search(r"[ぁ-ヿ]", candidate) and not HAN.search(candidate))
    back_ok = min(scores) >= 0.45
    return dict(candidate=candidate, korean=korean, literals_ok=literals_ok,
                cues_ok=not changes, cue_changes=sorted(changes),
                roundtrip=round(min(scores), 5), back_ok=back_ok,
                proxy=bool(korean and literals_ok and not changes and back_ok))


def guard(strings):
    p = subprocess.run(["node", str(ROOT/"lab/phase4d_guard.mjs")],
                       input=json.dumps(strings).encode("ascii"), capture_output=True,
                       timeout=90, check=True)
    result = json.loads(p.stdout)
    if len(result) != len(strings):
        raise ValueError("Incomplete replay")
    return result


def verify_model(path):
    hashes = json.loads((DATA/"model.json").read_bytes())
    for name, expected in hashes.items():
        with (path/name).open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
                raise ValueError("Weight or tokenizer mismatch")


class Translator:
    def __init__(self, path):
        verify_model(path)
        os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1",
                          HF_HUB_DISABLE_TELEMETRY="1", HF_HUB_DISABLE_PROGRESS_BARS="1",
                          TOKENIZERS_PARALLELISM="false")
        import torch
        from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
        from transformers.utils import logging
        logging.set_verbosity_error()
        torch.set_num_threads(4)
        torch.set_num_interop_threads(1)
        torch.manual_seed(4)
        self.torch = torch
        self.model = AutoModelForSeq2SeqLM.from_pretrained(
            path, local_files_only=True, weights_only=True, trust_remote_code=False).eval()
        self.tokenizers = {lang: AutoTokenizer.from_pretrained(
            path, src_lang=lang, local_files_only=True, trust_remote_code=False)
            for lang in ("zho_Hans", "kor_Hang")}

    def translate(self, text, reverse=False):
        src, target = ("kor_Hang", "zho_Hans") if reverse else ("zho_Hans", "kor_Hang")
        tok = self.tokenizers[src]
        inputs = tok(text, return_tensors="pt")
        with self.torch.inference_mode():
            ids = self.model.generate(**inputs, forced_bos_token_id=tok.convert_tokens_to_ids(target),
                                      num_beams=1, do_sample=False, max_new_tokens=192)
        return tok.decode(ids[0], skip_special_tokens=True).strip()


def recover(raw, engine):
    start = time.perf_counter_ns()
    spans = plan(raw)
    if not spans:
        return None
    forward = [engine.translate(raw[a:b]) for a, b in spans]
    ready = time.perf_counter_ns()
    back = [engine.translate(t, reverse=True) for t in forward]
    result = assess(raw, forward, back)
    finished = time.perf_counter_ns()
    result.update(forward_ms=round((ready-start)/1e6, 3),
                  audited_ms=round((finished-start)/1e6, 3))
    return result
