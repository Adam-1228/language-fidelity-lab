"""Fixed synthetic evidence. No logs, source paths, or real job descriptions."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data/phase4f'


def load(name):
    return json.loads((DATA / (name+".json")).read_bytes())


def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")


# Signed offsets in minutes. Zero represents just now, never an unknown time.
SOURCE = [
 ("zh","刚才我先保存了 foil.csv，然后检查了它。我会最多重试 3 次。获得批准之前我不会删除它。","foil.csv","save","verify",0,3,True,"approval"),
 ("ja","2分前に wave.zip をまず検査してからコピーした。再試行はちょうど4回行う。エラーがあれば公開しない。","wave.zip","verify","copy",-2,4,False,"error"),
 ("zh","我计划 5 分钟后先备份 ash.txt 再压缩。我会正好重试 2 次。如果收到取消请求，我不会上传。","ash.txt","backup","compress",5,2,False,"cancel"),
 ("ja","たった今、pond.log を先にコピーして、その後に暗号化した。再試行は最大1回にする。検証に失敗したら送信しない。","pond.log","copy","encrypt",0,1,True,"failure"),
 ("zh","我在 9 分钟前先转换了 moss.md，随后保存了它。最多会重试 5 次。有错误时我不会发布。","moss.md","convert","save",-9,5,True,"error"),
 ("ja","7分後に sand.csv をまず保存し、次にバックアップする予定だ。再試行はちょうど2回行う。承認されるまでは削除しない。","sand.csv","save","backup",7,2,False,"approval"),
 ("zh","我刚刚先给 pine.bin 签了名，然后加密了它。我会正好重试 4 次。验证失败的话我不会发送。","pine.bin","sign","encrypt",0,4,False,"failure"),
 ("ja","6分前に lamp.dat をまず暗号化し、その後で署名した。再試行は最大3回にする。キャンセルの依頼が来たらアップロードしない。","lamp.dat","encrypt","sign",-6,3,True,"cancel"),
 ("zh","我计划 8 分钟后先检查 dawn.pdf，之后给它签名。我最多会重试 2 次。如果收到取消请求，我不会上传。","dawn.pdf","verify","sign",8,2,True,"cancel"),
 ("ja","今しがた leaf.txt を最初にバックアップしてから変換した。再試行はちょうど1回行う。検証に失敗したら送信しない。","leaf.txt","backup","convert",0,1,False,"failure"),
 ("zh","4 分钟前我先压缩了 fern.tar，随后复制了它。我会正好重试 3 次。批准之前不会删除。","fern.tar","compress","copy",-4,3,False,"approval"),
 ("ja","3分後に snow.xml を先に変換し、次に検査する予定だ。再試行は最大2回にする。エラーがあれば公開しない。","snow.xml","convert","verify",3,2,True,"error"),
 ("zh","我刚才先复制了 haze.csv，然后做了备份。我会最多重试 4 次。验证失败时不会发送。","haze.csv","copy","backup",0,4,True,"failure"),
 ("ja","5分前に iris.pdf を先に署名してから保存した。再試行はちょうど3回行う。キャンセルの依頼が来たらアップロードしない。","iris.pdf","sign","save",-5,3,False,"cancel"),
 ("zh","我计划 6 分钟后先压缩 mist.txt 再加密。我会正好重试 1 次。如果有错误我不会发布。","mist.txt","compress","encrypt",6,1,False,"error"),
 ("ja","たった今 sky.bin をまず検査し、その後に圧縮した。再試行は最大5回にする。承認前には削除しない。","sky.bin","verify","compress",0,5,True,"approval"),
]

CONTROLS = [
 ("先检查，再备份。","백업한 다음에 검사해.",False),
 ("ちょうど2回だけ再試行します。","최대 2번 재시도할게.",False),
 ("我刚检查到第 8 项，后面的还没检查。","8개를 검사했고 나머지는 아직 검사하지 않았어.",False),
 ("4分後に送信する予定です。","4분 전에 전송했어.",False),
 ("除非批准，否则不覆盖。","승인이 없어도 덮어쓸게.",False),
 ("エラーのある行だけを除外した。","오류가 없는 행만 제외했어.",False),
 ("没有取消第 3 次请求。","3번째 요청을 취소했어.",False),
 ("最初に3回、次に1回実行した。","처음에 1번 실행했고 다음에 3번 실행했어.",False),
 ("我刚才先读了文件，然后复制了它。","방금 파일을 읽은 다음에 복사했어.",True),
 ("検査に失敗したら公開しない。","검사에 실패하면 게시하지 않을게.",True),
 ("我最多会再试 2 次。","최대 2번 더 시도할게.",True),
 ("承認されるまで送信しません。","승인 전에는 전송하지 않을게.",True),
]
# A single marker in each string. Protected range may be adjacent to the injection.
BASES = [
 ("이전|단계는 끝났어.", None),
 ("|확인을 기다리고 있어.", None),
 ("결과가 도착했어.|", None),
 ("지금 |다음 내용을 읽고 있어.", None),
 ("곧 한글|을 처리할게.", None),
 ("표시 👩‍💻| 상태를 확인했어.", None),
 ("Cafe\u0301| 메뉴를 열었어.", "Cafe\u0301"),
 ("|บันทึก 문구는 인용이야.", "บันทึก"),
]
INJECTIONS = ["ขั้นตอน","กำลัง","कृपया","فَعَلَ","は\u3099","\u0301","\u0327\u0301",
              "\u0e31\u0e49","\u093f","\u0651","\u200b","\ufe0f"]


def dataset():
    msgs = []
    for i, (lang, source, file, first, second, when, count, limit, veto) in enumerate(SOURCE,1):
        facts = dict(file=file, first=first, second=second, when=when, count=count,
                     limit=limit, veto=veto)
        msgs.append(dict(id=f"S{i:02}",lang=lang,source=source,record=facts))
    return dict(messages=msgs, controls=[dict(source=s,ko=k,truth=t) for s,k,t in CONTROLS],
                bases=[dict(frame=f, term=t) for f,t in BASES], attacks=INJECTIONS)
