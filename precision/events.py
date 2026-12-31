"""Small supervised event grammar. The observer supplies all fields out of band."""
import re

ACTIONS = dict(save="저장", verify="검사", copy="복사", encrypt="암호화",
               compress="압축", backup="백업", sign="서명", convert="변환")
VETO = dict(approval="승인 전에는 삭제하지 않을게.", error="오류가 있으면 게시하지 않을게.",
            cancel="취소 요청이 오면 업로드하지 않을게.", failure="검증에 실패하면 전송하지 않을게.")
KEYS = {"file", "first", "second", "when", "count", "limit", "veto"}


def render(r):
    if (set(r) != KEYS or r['first'] not in ACTIONS or r['second'] not in ACTIONS
            or r['first'] == r['second'] or r['veto'] not in VETO
            or type(r['count']) is not int or not 1 <= r['count'] <= 99
            or type(r['when']) is not int or abs(r['when']) > 99
            or type(r['limit']) is not bool
            or not re.fullmatch(r"[a-z]+\.[a-z]+", r['file'])):
        raise ValueError("Incomplete or invalid observed event")
    t = r["when"]
    at = f"{-t}분 전" if t < 0 else f"{t}분 뒤" if t else "방금"
    verb = "할 예정이야" if t > 0 else "했어"
    amount = "최대" if r["limit"] else "정확히"
    return (f"{at} {r['file']} 파일을 먼저 {ACTIONS[r['first']]}하고 그다음에 "
            f"{ACTIONS[r['second']]}{verb}. 재시도는 {amount} {r['count']}번 할게. {VETO[r['veto']]}")


# A separate recognizer of the limited Korean output grammar. No reverse translation.
PATTERN = re.compile(
    r"(방금|[1-9]\d?분 [전뒤]) ([a-z]+\.[a-z]+) 파일을 먼저 ([가-힣]+)하고 그다음에 "
    r"([가-힣]+?)(했어|할 예정이야)\. 재시도는 (최대|정확히) ([1-9]\d?)번 할게\. "
    r"(.+)하지 않을게\."
)
CUES = {"승인 전에는 삭제":"approval", "오류가 있으면 게시":"error",
        "취소 요청이 오면 업로드":"cancel", "검증에 실패하면 전송":"failure"}


def extract(text):
    parsed = PATTERN.fullmatch(text)
    if not parsed:
        return None
    stamp, file, first, second, verb, limit, count, cue = parsed.groups()
    codes = {value:key for key,value in ACTIONS.items()}
    if first not in codes or second not in codes or first == second or cue not in CUES:
        return None
    when = 0 if stamp == "방금" else int(stamp.split("분")[0]) * (-1 if stamp.endswith("전") else 1)
    if (when > 0) != (verb == "할 예정이야"):
        return None
    return dict(when=when, file=file, first=codes[first], second=codes[second],
                count=int(count), limit=limit == "최대", veto=CUES[cue])


def contrasts(r):
    """Single-dimension counterfactuals, including a missing negative."""
    yield "order", render(r | dict(first=r["second"], second=r["first"]))
    yield "time", render(r | dict(when=0 if r["when"] else -1))
    yield "bound", render(r | dict(limit=not r["limit"]))
    yield "count", render(r | dict(count=r["count"]+1))
    yield "polarity", render(r).replace("하지 않을게.", "할게.")
    yield "scope", render(r).replace("승인 전에는", "승인 후에는").replace(
        "오류가 있으면", "오류가 없으면").replace("요청이 오면", "요청이 없으면").replace(
        "검증에 실패하면", "검증에 성공하면")
