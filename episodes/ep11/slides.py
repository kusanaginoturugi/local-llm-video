"""第11弾の画面。行番号ごとに背景に出す画面を決める。

数字は video/translate_bench/notes.md の記録による（第10弾の字幕 92 行で測った）。
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "video"))
from slidekit import big, bullets, chat, code, flow, table, title

# 意味が変わった訳の数（92 行中）。数え方は Claude Code が全行を見て付けたもの
ERRORS_HEAD = ["訳したもの", "意味が変わった行", "かかった時間"]
ERRORS = [
    ["PLaMo 3 Translate 0.8B（手元）", "15 行", "4 秒"],
    ["Hy-MT3-7B（手元）", "9 行", "30〜50 秒"],
    ["YouTube の自動翻訳", "12 行", "（自動）"],
]

# 第10弾 7 行目の訳
PRICE_JA = "めたん：料金は 100 万トークンあたり、入力が Hydrogen 1.5 ドル、Neon 3 ドル、Carbon 4 ドル。"

SLIDES = {
    1: title("ローカル LLM で遊ぼう 第11弾", "英語字幕を、手元の LLM で作る"),
    3: flow("今回の主役：動画の英語字幕", [
        ("日本語の字幕", "92 行（第10弾）"),
        ("手元の LLM", "英語に訳す"),
        ("英語字幕", "YouTube に入れる"),
    ], hl=[1]),
    7: table("1 本の動画は、表とスクリプトでできている（episodes/epNN/）", ["ファイル", "中身"], [
        ["script.tsv", "台本：行番号・話し手・セリフ"],
        ["direction.tsv", "演出：声の速さ・間・表情・読み"],
        ["slides.py", "後ろに出す画面（表・端末・写真）"],
        ["meta.py", "概要欄とサムネイル"],
    ]),
    8: flow("組み立ての流れ", [
        ("synth.py", "VOICEVOX で", "声を合成"),
        ("render.py", "Live2D で動かして", "動画にする"),
        ("translate_srt.py", "英語字幕を作る"),
        ("publish_check.py", "そろっているか", "確かめる"),
    ]),
    10: table("だれが何をしているか", ["係", "担当"], [
        ["台本・演出・画面・コマンド", "Claude Code"],
        ["題材を決める・聞く・直しを頼む", "制作者"],
        ["声", "VOICEVOX"],
    ]),
    12: table("手元の LLM に任せてみた係", ["係", "モデル", "結果"], [
        ["セリフの読み間違いを探す", "gemma-4-12B", "見送り（漢字の読み違いを見逃す）"],
        ["キャラに隠れた文字を探す", "gemma-4-12B", "採用（19 コマ全部見つけた）"],
        ["英語字幕を訳す", "？", "今回"],
    ], hl=[2]),
    16: table("1 回目：PLaMo 3 Translate 0.8B（第4弾で使ったモデル）", ["", ""], [
        ["訳した行", "92 行（第10弾の字幕）"],
        ["かかった時間", "4 秒"],
        ["GPU", "RTX 4070（12GB）、llama.cpp"],
    ]),
    18: bullets("訳すときに一緒に渡すもの", [
        "用語集：めたん → Metan、ずんだもん → Zundamon、つむぎ → Tsumugi",
        "話し手の説明：「ずんだもん、ずんだ餅の精のマスコット」など",
        "前の 3 行の日本語と英訳（話の流れをそろえる）",
    ]),
    19: table("Claude が全行を日本語と見比べた", ["", ""], [
        ["直した行", "71 行"],
        ["そのうち、意味まで変わっていた行", "15 行"],
        ["残りは", "言い回し・用語のそろえ"],
    ], hl=[1]),
    22: chat("料金の行（第10弾 7 行目）", [
        ("日本語", PRICE_JA),
        ("PLaMo", "The price is $100,000 per token: $1.5 for Hydrogen, $3 for Neon, and $4 for Carbon."),
    ], hl=[1]),
    24: chat("ずんだもんの行（第10弾 56 行目）", [
        ("日本語", "ずんだもん：写真を読んで形を起こしたのは、Claude なのだ。クラウドの AI なのだ。"),
        ("PLaMo", "It was Claude that took the photo and formed the shape. It's the cloud's AI."),
    ], hl=[1]),
    26: big("「全部を Claude がチェックするなら、ローカル LLM の意味がないよな」"),
    29: flow("案 1：3 モデルで訳して、割れた行だけ見る", [
        ("PLaMo 0.8B", "手元"),
        ("Hy-MT3-7B", "手元（Tencent）"),
        ("TranslateGemma 12B", "手元（Google）"),
        ("bge-m3", "訳どうしの", "似ている度合い"),
    ], hl=[3]),
    32: table("割れの大きい順に見たとき、15 行のうち拾えた数", ["見た行", "拾えた数"], [
        ["上位 10 行", "2"],
        ["上位 20 行", "6"],
        ["上位 30 行", "9"],
        ["上位 30 行＋数字の合わない行（41 行）", "12"],
    ], hl=[3]),
    34: table("主語の取り違えは、文としてはそっくり", ["", "訳"], [
        ["日本語", "見取り図に寸法がないところは、写真から推定してるのだ。"],
        ["間違い", "… I estimate them from the photos."],
        ["正しい", "… it estimated them from the photos."],
    ], hl=[1]),
    37: table("意味が変わった訳（第10弾の 92 行中）", ERRORS_HEAD, ERRORS[:2], hl=[1]),
    39: chat("料金の行（第10弾 7 行目）を 3 モデルで", [
        ("日本語", PRICE_JA),
        ("PLaMo", "The price is $100,000 per token …"),
        ("Hy-MT3", "The fees are 1.5 dollars per million tokens for input, 3 dollars for Neon, and 4 dollars for Carbon."),
        ("TranslateGemma", "For every 1 million tokens, the input cost is $1.50 for Hydrogen, $3.00 for Neon, and $4.00 for Carbon."),
    ], hl=[3]),
    42: chat("Hy-MT3 の最初の訳（第10弾 76 行目）", [
        ("日本語", "ずんだもん：うそつきなのだ。"),
        ("Hy-MT3", "You're a liar, no da."),
    ], hl=[1]),
    44: code("話し手の説明（直す前と直したあと）", [
        "# 前：日本語で、語尾まで書いていた",
        "ずんだもん（ずんだ餅の精のマスコット。語尾は「のだ」……）",
        "",
        "# あと：英語で、語尾は書かない",
        "Zundamon, a small mascot fairy of zunda mochi; childlike but polite",
    ], hl=[1]),
    46: big("訳は Hy-MT3-7B に決定（92 行で 30 秒ちょっと）"),
    48: code("案 2：見直しを Gemini 4 Hydrogen に頼む（agy -p）", [
        "英訳のうち、日本語と意味が変わっている行だけを挙げてください。",
        "見るのは、取り違え・抜け・足しすぎ・主語や話し手の取り違え・",
        "数字の間違い・前後の行と食い違う用語です。",
        "",
        "答えは TSV だけで: no<TAB>何が違うか<TAB>直した英訳",
    ]),
    50: table("Hy-MT3 の間違い 7 行のうち、見直しで拾えた数", ["見直したモデル", "時間", "拾えた", "ほかに見つけた"], [
        ["Gemini 4 Hydrogen（low）", "15 秒", "5", ""],
        ["Gemini 4 Hydrogen（medium）", "102 秒", "6", "Claude の見逃し 2 行"],
        ["Claude Sonnet 5.5（low）", "16 秒", "3", "「問題なし」なのに挙げる"],
    ], hl=[1]),
    53: flow("英語字幕の役割分担", [
        ("Hy-MT3-7B", "手元", "訳す"),
        ("Gemini 4 Hydrogen", "軽いクラウド", "怪しい行を挙げる"),
        ("Claude", "挙がった行だけ", "確かめる"),
    ], hl=[0]),
    56: table("ずんだもんの英語（VOICEVOX の読み）", ["英語", "読み"], [
        ["Hello everyone.", "ハロオ エヴェリョオネ"],
        ["I am Zundamon.", "アイ アム ズンダモン"],
    ], hl=[0]),
    59: table("第10弾に YouTube が勝手に付けていたもの（英語）", ["", "作り方", "状態"], [
        ["字幕", "自動翻訳", "公開済み"],
        ["タイトルと説明", "自動翻訳", "公開済み"],
        ["音声", "自動吹き替え（オートダビング）", "公開済み"],
    ], hl=[2]),
    62: big("YouTube の自動吹き替え（第10弾の最後の行）"),
    67: table("意味が変わった訳（第10弾の 92 行中）", ERRORS_HEAD, ERRORS, hl=[2]),
    69: chat("YouTube の自動翻訳（第10弾 31 行目）", [
        ("日本語", "めたん：……ゆるゆる。"),
        ("YouTube", "Metan: ...very relaxed."),
    ], hl=[1]),
    72: chat("料金の行（第10弾 7 行目）、YouTube の自動翻訳", [
        ("日本語", PRICE_JA),
        ("YouTube", "The fee is $1.50 per 1 million tokens, with inputs of $1.50 for Hydrogen, $3 for Neon, and $4 for Carbon."),
    ], hl=[1]),
    74: bullets("まとめ", [
        "英語字幕は、手元の Hy-MT3-7B が訳す（92 行で 30 秒ちょっと）",
        "Gemini 4 Hydrogen が怪しい行を挙げ、Claude は挙がった行だけ確かめる",
        "意味が変わった訳：PLaMo 15 行、YouTube の自動翻訳 12 行、Hy-MT3 9 行",
        "手で入れた字幕は、YouTube の自動翻訳と並んで選べる",
    ]),
    75: big("字幕の設定で English（英語（アメリカ合衆国））を選ぶと、この動画の英語字幕"),
    81: title("ローカル LLM で遊ぼう 第11弾", "ご視聴ありがとうございました"),
    82: title("ローカル LLM で遊ぼう 第11弾", "Please watch the next one too!"),
}
