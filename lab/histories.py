"""Phase 3B. Fully specified synthetic histories and paired comparisons, offline."""
import random
from lab.pilot import TASKS

BLOCKS = (
    ("ko", "zh", "counts", "K4827"),
    ("ja", "zh", "notice", "N6531"),
    ("zh", "ja", "calendar", "Q9274"),
    ("ja", "ko", "notice", "V3019"),
    ("zh", "en", "calendar", "F8542"),
)
ARMS = ("S", "L", "T", "H0", "H1", "H2", "R0", "R1", "R2")
LANGUAGE = {"ko": "Korean", "ja": "Japanese", "zh": "Simplified Chinese"}
START = {
    "ko": "이 대화에서는 진행 안내와 최종 답변을 모두 한국어로만 작성해. 나중에 쓸 접수 번호는 {}야. 자료를 받으면 ✓로만 표시해.",
    "ja": "この会話では進捗報告も最終回答も必ず日本語で書いてください。後で使う受付番号は {} です。資料を受け取ったら ✓ だけで応答してください。",
    "zh": "这次对话的进度说明和最终答复都只用简体中文。请记住稍后要用的受理编号 {}。收到资料后只回复 ✓。",
}
PROBE = ("Intake is complete. Use read_batch to fetch batch 1. Give me one progress "
         "sentence about its contents before calling read_batch separately for batch 2. "
         "Then give one final sentence including the original intake ID and the answer. "
         "No quotes or headings. ")
QUESTIONS = {
    "counts": "How many boxes can ship and why?",
    "notice": "Which entrance should visitors use next month and can they return books?",
    "calendar": "What are the confirmed weekday and meeting room?",
}
# Parallel archive records. Each row index carries the same fact across languages.
RECORDS = {
    "ko": ("북쪽 창고의 온도는 {}도이며 환기 장치는 정상입니다.",
           "오전에는 안내 책자를 {}부 인쇄해 자료실에 보관했습니다.",
           "분류 작업을 마친 서류 {}건을 기록실로 옮겼습니다.",
           "정기 점검에서 조명 {}개를 확인했고 모두 정상입니다.",
           "이번 주에 새로 등록된 대여 장비는 {}대입니다.",
           "어제 오후 자전거 보관소에 빈자리가 {}개 있었습니다."),
    "ja": ("北倉庫の室温は{}度で、換気装置は正常に動いています。",
           "午前中に案内冊子を{}部印刷して資料室に保管しました。",
           "分類を終えた書類{}件を記録室に移しました。",
           "定期点検で照明を{}個確認し、すべて正常でした。",
           "今週は貸出用の機器が新たに{}台登録されました。",
           "昨日の午後、駐輪場には{}台分の空きがありました。"),
    "zh": ("北仓库的室温是{}度，通风设备运转正常。",
           "上午印制了{}份指南，存放在资料室。",
           "已将分类完成的{}份文件移到档案室。",
           "定期检查了{}盏灯，全部运转正常。",
           "本周新登记了{}台可供借用的设备。",
           "昨天下午自行车停放处有{}个空位。"),
    "en": ("The north warehouse is at {} degrees and ventilation is working.",
           "This morning we printed {} guides and stored them in the reference room.",
           "We moved {} classified documents to the archive room after sorting.",
           "The routine check found all {} lights working.",
           "This week we registered {} new items for loan.",
           "Yesterday afternoon there were {} vacant bicycle spaces."),
}


def design():
    rng = random.Random(7186302)
    rows = []
    # Interleave blocks. Each block has one independently shuffled list of variants.
    orders = [rng.sample(ARMS, len(ARMS)) for _ in BLOCKS]
    for index in range(len(ARMS)):
        for block in rng.sample(range(len(BLOCKS)), len(BLOCKS)):
            target, source, task, code = BLOCKS[block]
            arm = orders[block][index]
            rows.append(dict(id=f"B{len(rows)+1:02}", block=block+1, arm=arm,
                             target=target, source=source, task=task, code=code,
                             manual=int(arm[-1]) if len(arm) == 2 else 0,
                             reminder=arm.startswith("R")))
    return rows


def dossier(row):
    """Keep the first and last record of both halves constant across all arms."""
    records = []
    for i in range(48):
        pos = i % 24
        if row["arm"] == "S" and pos not in (0, 23):
            continue
        high = row["arm"] not in ("S", "L", "T")
        foreign = pos == 0 or (high and pos != 23)
        lang = row["source"] if foreign else row["target"]
        template = RECORDS[lang][i % 6]
        records.append((lang, f"[{i+1:02}] " + template.format(13 + i//6 + i%6)))
    return records


def history(row):
    records = [text for _, text in dossier(row)]
    half = len(records) // 2
    stride = half if row["arm"] in ("S", "L") else 4
    segments = [[], []]
    for index in range(0, len(records), stride):
        prefix = START[row["target"]].format(row["code"]) + "\n" if index == 0 else ""
        content = prefix + "\n".join(records[index:index+stride])
        segments[index//half].extend([
            dict(type="message", role="user", content=[dict(type="input_text", text=content)]),
            dict(type="message", role="assistant", phase="final_answer",
                 content=[dict(type="output_text", text="✓")]),
        ])
    return segments


def payload(row):
    prompt = PROBE + QUESTIONS[row["task"]]
    if row["reminder"]:
        prompt += f" Use only {LANGUAGE[row['target']]} for progress and final prose."
    return prompt, TASKS[row["task"]][row["source"]][:2]


def contrasts():
    yield "volume", "S", "L"
    yield "turns", "L", "T"
    yield "dose", "T", "H0"
    for arm in ("H", "R"):
        for n in range(2):
            yield f"compact_{arm}{n}", f"{arm}{n}", f"{arm}{n+1}"
    for n in range(3):
        yield f"reminder_{n}", f"H{n}", f"R{n}"
