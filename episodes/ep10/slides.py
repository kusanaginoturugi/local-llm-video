"""第10弾の画面。行番号ごとに背景に出す画面を決める。

画像（slides/*.png）は demo/make_slides.py で作る。数字は pole_cap リポジトリの記録（README、llm-bench/runs/scores.tsv）による。
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "video"))
from slidekit import big, bullets, code, flow, image, table, title

# 試作の経緯（話が進むたびに 1 行ずつ足す）
TRIALS = [
    ["1 回目", "35.8", "1.3", "ゆるゆる"],
    ["2 回目", "34.8／33.8／32.8", "1.3", "32.8 がぴったり。でも壁がペラペラ"],
    ["3 回目", "32.8", "2.0", "壁は OK。底の刻印が読めない"],
    ["4 回目", "32.8", "2.0", "刻印も読めて完成"],
]
TRIALS_HEAD = ["", "内径 (mm)", "壁 (mm)", "結果"]

# Gemini 4 の料金はまとめ記事による（Google の公式の料金表ではない）。
# The Batch（2026-11-27）https://www.deeplearning.ai/the-batch/carbon-hydrogen-neon-oh-my
# PrompTessor（2026-12-02）https://promptessor.com/blog/gemini-4-carbon-vs-neon-vs-hydrogen-vs-argon
# 「Claude で近いもの」は役割で並べた目安。Claude の料金は Anthropic の API 料金（2026-11 時点）
GEMINI_HEAD = ["モデル", "位置づけ", "入力 / 出力", "Claude で近いもの"]
GEMINI = [
    ["Hydrogen", "軽くて速い", "$1.50 / $7.50", "Haiku 5.5（$0.10 / $0.50）"],
    ["Neon", "真ん中", "$3 / $15", "Sonnet 5.5（$2 / $10）"],
    ["Carbon", "じっくり考える", "$4 / $20（11/30 まで $2 / $10）", "Opus 5.5（$4 / $20）"],
]

SLIDES = {
    1: title("ローカル LLM で遊ぼう 第10弾", "物干し台のキャップを、3D プリンタで作り直す"),
    3: big("Gemini で勢いで Carbon を使ったら、トークンが溶けた"),
    5: table("Gemini 4 の元素モデル（Google の API 料金、100 万トークンあたり）", GEMINI_HEAD, GEMINI),
    7: table("Gemini 4 の元素モデル（Google の API 料金、100 万トークンあたり）", GEMINI_HEAD, GEMINI, hl=[2]),
    9: table("Intelligence Index を解いた時間とコスト（The Batch より）", ["モデル（考える量）", "時間", "コスト"], [
        ["Hydrogen（xhigh）", "14.9 分", "3.16 ドル"],
        ["Neon（xhigh）", "25.8 分", "6.44 ドル"],
        ["Carbon（high）", "32 分", "5.48 ドル"],
    ], hl=[2]),
    15: image("broken.png"),
    19: image("sketch.png"),
    21: image("design.png"),
    23: image("model.png"),
    25: table("試作の経緯", TRIALS_HEAD, TRIALS[:1], hl=[0]),
    29: table("試作の経緯", TRIALS_HEAD, TRIALS[:2], hl=[1]),
    34: table("試作の経緯", TRIALS_HEAD, TRIALS[:3], hl=[2]),
    36: image("v3_bottom.png"),
    40: table("刻印の直し方", ["", "3 回目", "4 回目"], [
        ["文字の高さ", "4.5mm", "6.5mm"],
        ["書体", "太字", "いちばん太い書体"],
        ["深さ", "0.6mm（3 層）", "1.0mm（5 層）"],
    ], hl=[0, 1, 2]),
    41: image("finished.png"),
    44: big("いちばん太いところ 37.6mm は、見取り図の 37.6 とぴったり"),
    50: big("『ローカル LLM で遊ぼう』…… ローカル LLM は？"),
    52: flow("今回、だれが何をしたか", [
        ("写真と見取り図", "から形を起こす", "Claude（クラウド）"),
        ("試作 4 回", "刷って、はめて、直す", "人間"),
        ("ローカル LLM", "出番なし", ""),
    ], hl=[2]),
    56: big("慌てて、手元のローカル LLM でベンチマーク"),
    59: image("tasks.png"),
    63: flow("採点：出来た形を、正解の形と体積で比べる", [
        ("LLM", "OpenSCAD の", "コードを書く"),
        ("OpenSCAD", "STL に書き出す"),
        ("比べる", "正解との", "体積の差"),
        ("点数", "正解 2 点", "不正解 0 点"),
    ]),
    65: table("挑戦者（RTX 4070、VRAM 12GB）", ["モデル", "大きさ", "載せ方"], [
        ["Gemma 4 E4B", "実効 4B", "GPU（いつも載せている）"],
        ["Gemma 4 12B", "12B", "GPU"],
        ["Ornith 1.0", "9B", "GPU"],
        ["Nemotron 3 Nano", "30B（働くのは 3.6B）", "GPU と RAM に分けて載せる"],
    ]),
    67: image("scores.png"),
    69: image("results.png"),
    73: code("3 問目で Gemma 4 E4B が書いたコード（OpenSCAD に sprintf はない）", [
        "// 修正1: 数値が小数点以下1桁で表示されるように sprintf を使用",
        'mark_lines = [sprintf("ID %.1f", inner_d), sprintf("W %.1f", wall)];',
        "",
        "// 最終報告：",
        "// 「……値が常に指定した小数点以下の桁数を保って",
        "//   文字列として格納されるようになり、表示が安定します」",
    ], hl=[1]),
    75: image("scores.png"),
    77: bullets("Nemotron の考えすぎ", [
        "上限なし：1 回の返事が毎回 8,192 トークンの上限に達して、答えを書かない",
        "促しても 20 回以上くり返した",
        "「考えるのは 4,096 トークンまで」と上限をかけたら、ちゃんと答えた",
    ]),
    79: image("results_t5.png"),
    80: bullets("まとめ", [
        "ボロボロのキャップは、写真と見取り図からクラウドの AI が形を起こし、4 回の試作で完成",
        "手元のローカル LLM は、寸法どおりに形を組むのはできた（最高 10 点中 4 点）",
        "バグ直しと曲面の刻印は全滅。「完了しました」は信じない",
        "「報告前に必ず確かめて」の念押しで、2 点が 4 点に上がるモデルもあった",
    ]),
    87: title("ローカル LLM で遊ぼう 第10弾", "ご視聴ありがとうございました"),
    88: title("ローカル LLM で遊ぼう 第10弾", "次回も見てね！"),
}
