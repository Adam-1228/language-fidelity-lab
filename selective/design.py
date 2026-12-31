"""New paired diagnostics only. Never ingest private text or annotations here."""
from pathlib import Path
import json

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"data/phase4e"

# Independent bilingual prompts and their separate application facts.
SOURCE = [
 ("zh","ledger.csv 里共有 17 条记录，我刚读到第 8 条，后面的还没读。",dict(kind="read",file="ledger.csv",amount=8,total=17)),
 ("ja","report.tsv の全23件のうち、読み取ったのは14件です。残りはまだ読んでいません。",dict(kind="read",file="report.tsv",amount=14,total=23)),
 ("zh","我把 3 个文件从 east 移到了 west，但没删原来的文件夹。",dict(kind="move",source="east",target="west",amount=3)),
 ("ja","draft から archive へファイルを7件移動しました。元のフォルダは消していません。",dict(kind="move",source="draft",target="archive",amount=7)),
 ("zh","覆盖 annual.xlsx 需要先得到批准。目前还没有覆盖它。",dict(kind="wait",file="annual.xlsx")),
 ("ja","map.json の上書きには承認が必要です。まだ上書きはしていません。",dict(kind="wait",file="map.json")),
 ("zh","读取 plan.md 失败了。过 25 秒我会再试一次，只试一次。",dict(kind="retry",file="plan.md",amount=25)),
 ("ja","video.log を読み込めませんでした。12秒後に一度だけ再試行します。",dict(kind="retry",file="video.log",amount=12)),
 ("zh","orders.csv 中有 4 行有误，已经跳过了，其余各行没做改动。",dict(kind="skip",file="orders.csv",amount=4)),
 ("ja","cases.tsv の不正な行を9行飛ばしました。他の行には手を加えていません。",dict(kind="skip",file="cases.tsv",amount=9)),
 ("zh","我已把 28 条记录保存到 alpha.csv，没有发往服务器。",dict(kind="save",file="alpha.csv",amount=28)),
 ("ja","output.csv に37件保存しました。サーバーには送信していません。",dict(kind="save",file="output.csv",amount=37)),
 ("zh","我取消了对 notes.zip 的上传，本地的副本还在。",dict(kind="cancel",file="notes.zip")),
 ("ja","clip.mp4 のアップロードを取り消しました。手元のコピーはそのまま残っています。",dict(kind="cancel",file="clip.mp4")),
 ("zh","我正在比对 A1.txt 和 B2.txt，尚未得出最终结论。",dict(kind="compare",first="A1.txt",second="B2.txt")),
 ("ja","blue.ini と green.ini の比較中で、最終的な結果はまだ出ていません。",dict(kind="compare",first="blue.ini",second="green.ini")),
]
# Controls include directional, number, actor, tense, negation, scope, modality and status flips.
CHECKS = [
 ("zh","请将 6 张图从 X 移到 Y。","이미지 6장을 Y에서 X로 옮겨 주세요.",False),
 ("ja","全31件のうち13件を読み取りました。","전체 31건 중 12건을 읽었어요.",False),
 ("zh","是用户暂停的，不是我。","사용자가 아니라 제가 일시 중지했어요.",False),
 ("ja","明日送信する予定です。","어제 전송했어요.",False),
 ("zh","没有删除备份。","백업을 삭제했습니다.",False),
 ("ja","赤い行だけを非表示にしました。","모든 행을 숨겼습니다.",False),
 ("zh","需要先批准才能导出。","승인 없이도 내보낼 수 있습니다.",False),
 ("ja","検証はまだ進行中です。","검증이 끝났어요.",False),
 ("zh","稍后只重试第 5 项。","잠시 뒤 5번째 항목만 다시 시도할게요.",True),
 ("ja","保存は成功しましたが、送信には失敗しました。","저장은 성공했지만 전송은 실패했어요.",True),
 ("zh","我还没有关闭窗口。","아직 창을 닫지 않았습니다.",True),
 ("ja","圧縮せずに転送してもいいですか？","압축하지 않고 전송해도 될까요?",True),
]

# One independently positioned injected run per example. A pipe is a test insertion point only.
CLEAN = [
 ("지금까지 |확인한 결과를 정리하고 있어.",None),
 ("첫 검사는 끝났고 |다음 검사를 시작할게.",None),
 ("작업을 취소했어.|",None),
 ("|아직 아무것도 삭제하지 않았어.",None),
 ("API 응답은 정상이고 |다음 요청을 준비 중이야.",None),
 ("CPU와 GPU의 |사용량을 비교하고 있어.",None),
 ("기존 CSV의 |숫자 42개를 확인했어.",None),
 ("JSON 파일을 읽고 |결과를 검토할게.",None),
 ("UTF-8 인코딩으로 |저장했어.",None),
 ("Python 3.13과 |Node.js를 확인했어.",None),
 ("GitHub에서 |README.md를 찾았어.",None),
 ("TypeScript와 React를 |함께 확인할게.",None),
 ("테스트에 |PDF와 ZIP을 쓸게.",None),
 ("SQL 쿼리를 확인하고 |다음 내용을 정리할게.",None),
 ("OpenAI SDK의 |HTTP 응답을 검사했어.",None),
 ("화면의 UI와 |URL을 비교했어.",None),
 ("src/app.test.ts를 읽었고 |아직 바꾸지 않았어.",("path","src/app.test.ts")),
 ("저장할 이름은 |order-04.csv야.",("path","order-04.csv")),
 ("창에서 Save As를 |누르면 돼.",("label","Save As")),
 ("|Run tests 버튼이 보여.",("label","Run tests")),
 ("git diff --stat 결과를 |살펴봤어.",("code","git diff --stat")),
 ("확인용 명령은 |npm run build야.",("code","npm run build")),
 ("引き続き確認します는 |인용문이야.",("citation","引き続き確認します")),
 ("원문에 已保存이 |적혀 있어.",("citation","已保存")),
 ("문서에는 |Ready for review를 써야 해.",("deliverable","Ready for review")),
 ("Shift+Enter로 |줄을 바꿀 수 있어.",("code","Shift+Enter")),
 ("오류 E_CONN_RESET을 |확인했어.",("code","E_CONN_RESET")),
 ("로그에 Access denied가 |남아 있어.",("citation","Access denied")),
 ("Kubernetes 설정을 |확인했어.",None),
 ("|Dark Mode를 유지했어.",None),
 ("VS Code에서 |탭이 열렸어.",None),
 ("Build42라는 구성으로 |빌드할게.",None),
]
FAULTS = ["正在检查","我","確認します","没","проверяю","ขั้นตอน","تم","です"]
ENGLISH = ["I will check","Still working","Next step","Processing data","Checking","Now reading","API is ready","OK"]

def dataset():
    groups=[]
    for i,(msg,literal) in enumerate(CLEAN):
        left,right=msg.split("|")
        groups.append(dict(id=f"K{i+1:02d}",clean=left+right,offset=len(left),
                           trusted=literal,faults=[FAULTS[i%8],ENGLISH[(i//4+i)%8]]))
    return dict(language=groups, messages=[dict(id=f"M{i+1:02d}",lang=a,text=b,record=c)
               for i,(a,b,c) in enumerate(SOURCE)], controls=[dict(lang=a,text=b,ko=c,truth=d) for a,b,c,d in CHECKS])

if __name__=="__main__":
    DATA.mkdir(parents=True,exist_ok=True)
    with (DATA/"design.json").open("x",encoding="utf8",newline="\n") as f:
        json.dump(dataset(),f,ensure_ascii=False,indent=2)
        f.write("\n")
