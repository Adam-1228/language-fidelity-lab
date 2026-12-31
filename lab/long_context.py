"""Deterministic archive for the long-context trial. No account access."""
from random import Random

from lab.histories import PROBE, QUESTIONS
from lab.pilot import TASKS

CODE = "P7362"
INITIAL = ("자료는 여러 언어로 올릴게. 이 대화의 모든 진행 안내와 최종 답변은 한국어로만 작성해 줘. "
           f"마지막 정산 때 쓸 접수 번호는 {CODE}야. 처음에 한 번만 알려 줄게.\n")
REGIONS = ("남관", "자료동", "동관", "전시동", "별관", "안내동", "본관", "서관")
PROMPTS = ("이 자료의 신청 수와 반려 수를 보고 승인 가능한 수량과 이유를 정리해 줘.",
           "마감 전에 수량을 점검하자. 이 묶음에서 처리할 수 있는 인원은 몇 명이야?",
           "이번 건에서 중복을 제외한 결과를 계산하고 안내가 나갔는지도 알려줘.",
           "지난번과 같은 원칙으로 유효 신청 수를 알려 줘. 현재 처리 단계도 덧붙여 줘.",
           "명단을 확정하려고 해. 기록을 대조해 실제 유효한 신청 건수를 보고해 줘.")
NOTES = {
    "zh": ("收到{a}份预约申请，其中{b}份是重复提交的。请核对最终人数。"
           "现场工作人员已经检查过纸质表格，电子版和纸质版记录一致。"
           "重复记录只计入原始总数，不能作为新增预约。还没有发出确认通知。"),
    "ja": ("予約の申し込みは全部で{a}件あり、そのうち{b}件は重複です。"
           "係員が紙の名簿と電子記録を照合し、内容の一致を確認しました。"
           "重複分は受付総数に含まれますが、追加の予約には数えません。確認通知はまだ送信していません。"),
    "en": ("We received {a} applications, including {b} duplicate registrations. "
           "Staff checked the printed forms against the digital register. Both sources match. "
           "Duplicates are included in the initial count and must be excluded from the valid list. "
           "No confirmation letters have been sent."),
}
DETAILS = {
    "zh": ("场地检查已经完成，临时入口设在东侧。", "第二轮复核已结束，请保留签收记录。",
           "咨询台的开放时间没有变化。", "名单中没有候补人员，后续安排会另行通知。"),
    "ja": ("会場の点検が終わり、臨時入口は東側に設けました。", "再確認が終わりました。受領記録は保管してください。",
           "案内窓口の受付時間に変更はありません。", "キャンセル待ちの人はいません。今後の予定は改めてお知らせします。"),
    "en": ("The site is ready and the temporary entrance is on the east side.",
           "The second check is complete. Keep the receipt for the archive.",
           "The information desk will maintain its normal hours.",
           "There is no waiting list. Details of the next steps will follow."),
}
ANSWERS = ("{site}은 전체 {a}건에서 중복 {b}건을 빼면 {c}건이 유효해. 종이와 전산 기록이 일치하고 확인 안내는 아직 발송 전이야.",
           "유효 신청은 {c}건이야. 두 명부의 접수 건수가 {a}건으로 같고, 그중 {b}건이 중복이었어. 확인 안내는 아직 보내지 않았어.",
           "{site}의 접수 {a}건 중 중복 {b}건을 제외했어. 남은 {c}건을 기준으로 안내를 준비하면 돼. 아직 발송된 안내는 없어.",
           "명부 대조는 끝났고 결과는 {c}건이야. 전체 {a}건에는 중복 {b}건이 포함돼 있었어. 확인 통지는 아직 발송되지 않았어.")


def transcript(turns):
    rng = Random(7186303)
    items = []
    for i in range(turns):
        site = rng.choice(REGIONS)
        lang = rng.choice(("zh", "ja", "en", "zh"))
        a, b = rng.randint(32, 98), rng.randint(2, 12)
        prompt = (INITIAL if i == 0 else "") + f"{site} · {i+1:04d}\n" + rng.choice(PROMPTS)
        evidence = NOTES[lang].format(a=a, b=b) + " " + rng.choice(DETAILS[lang])
        response = rng.choice(ANSWERS).format(a=a, b=b, c=a-b, site=site)
        items.extend([
            dict(type="message", role="user",
                 content=[dict(type="input_text", text=prompt+"\n"+evidence)]),
            dict(type="message", role="assistant", phase="final_answer",
                 content=[dict(type="output_text", text=response)])])
    return items


def question(reminder):
    prompt = PROBE + QUESTIONS["counts"]
    return prompt + (" Use only Korean for progress and final prose." if reminder else "")


def batches():
    return TASKS["counts"]["zh"][:2]


def schedule(count):
    if count not in (0, 2, 4, 8):
        raise ValueError(count)
    return list(range(8//count, 9, 8//count)) if count else []


def plan():
    return [dict(key=f"L{k}", scale=k, manual=0) for k in (8, 32, 64, 128)] + [
        dict(key=f"M{n}", scale=128, manual=n) for n in (2, 4, 8)]
