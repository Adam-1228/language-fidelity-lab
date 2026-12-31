"""Render only a bound, independently supplied record. Never infer a job state from prose."""
import re

TEMPLATES = {
    "read": "{file}에서 총 {total}개 중 {amount}개를 읽었어. 나머지는 아직 읽지 않았어.",
    "move": "{source}에서 {target}로 파일 {amount}개를 옮겼어. 원본 폴더는 삭제하지 않았어.",
    "wait": "{file}을 덮어쓰려면 승인이 필요해. 아직 덮어쓰지 않았어.",
    "retry": "{file} 읽기에 실패했어. {amount}초 후에 한 번만 다시 시도할게.",
    "skip": "{file}에서 오류가 있는 행 {amount}개를 건너뛰었어. 나머지는 변경하지 않았어.",
    "save": "{file}에 {amount}건을 저장했어. 서버로 전송하지 않았어.",
    "cancel": "{file} 업로드를 취소했어. 로컬 사본은 그대로 남아 있어.",
    "compare": "{first}와 {second}를 비교하고 있어. 아직 결과는 확정되지 않았어.",
}


def render(record):
    kind = record["kind"]
    fields = set(re.findall(r"{(\w+)}", TEMPLATES[kind]))
    if fields | {"kind"} != set(record):
        raise ValueError("Schema mismatch")
    for field in fields:
        value = record[field]
        if field in {"amount", "total"}:
            if type(value) is not int or value < 1:
                raise ValueError("Count")
        elif not re.fullmatch(r"[A-Za-z0-9._/-]{1,60}", value):
            raise ValueError("Invalid literal")
    if kind == "read" and record["amount"] >= record["total"]:
        raise ValueError("Not a partial read")
    return TEMPLATES[kind].format_map(record)
