"""第7弾外伝（sp02）の画面。行番号ごとに背景に出す画面を決める。

対談パート（48〜76行）はチャット吹き出しで掛け合いを見せる。
Live2D キャラに隠れないよう、slidekit の chat() を使って見やすく配置する。
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "video"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_script import parse
from slidekit import big, bullets, chat, code, flow, table, title

CHAT_BOTTOM = 180

_LINES, _ = parse()
TALK_MSGS = [(speaker, text.replace("　", " ")) for speaker, text in _LINES[47:73]]
TALK_SLIDES = {
    48 + i: chat("サシ飲み感想戦（『星を継ぐもの』）", TALK_MSGS[: i + 1], hl=[i])
    for i in range(len(TALK_MSGS))
}

SLIDES = {
    # 1. はじめに
    1: title("ローカル LLM で遊ぼう 第7弾 外伝", "Colab で1冊丸ごと読ませて、ミオとサシ飲み感想戦"),
    3: bullets("第7弾の振り返り", [
        "HumanLM（8B / 4-bit）を RTX 4070（12GB）で動かした",
        "『星を継ぐもの』を 3 人の読者に章ごとで読ませた",
        "あらすじ＋抜粋の分割方式だった",
    ]),
    5: big("12GB GPU では「1冊丸ごと」は入らない"),
    7: flow("今回の外伝でやること", [
        ("Google Colab", "大きい GPU を借りる"),
        ("1冊丸ごと", "13.5万トークンを一気に読む"),
        ("サシ飲み", "ミオ × 制作者で感想戦"),
    ]),
    9: big("⚠ 後半の対談に『星を継ぐもの』結末のネタバレあり"),

    # 2. Colab なら一冊丸ごと入るのか？
    12: table("HumanLM の壁と今回の作戦", ["", "HumanLM（前回）", "今回（Colab）"], [
        ["モデル", "8B のみ", "長文対応の Qwen3 系"],
        ["コンテキスト", "32K まで", "ネイティブ 256K"],
        ["キャラ", "モデル自体が人間役", "ミオのペルソナを移植"],
    ], hl=[2]),
    16: big("Google AI Pro 特典：Colab 374 CU 余ってた"),
    18: table("なぜ Gemini アプリではなく Colab か", ["", "Gemini アプリ", "Colab 自前推論"], [
        ["学習・レビュー", "既定でオン", "なし（ランタイム内完結）"],
        ["著作権ガード", "途中で止まることがある", "止まらない"],
        ["終了後", "履歴が残る", "切断すれば本文も消える"],
    ], hl=[2]),

    # 3. 13.5万トークンの壁とハマり祭り
    23: bullets("ハマり①：A100 が満員で繋がらない", [
        "夜 20 時台は混雑していて A100 が取れない",
        "最初に繋がったのは T4（VRAM 15GB）",
        "手元の RTX 4070（12GB）とほぼ同じ狭さ……",
    ]),
    29: big("本文だけで 134,971 トークン（128K 超え！）"),
    34: table("対策：Qwen3-2507（256K）× L4（24GB）", ["項目", "値"], [
        ["GPU", "NVIDIA L4（VRAM 24GB / Ada 世代）"],
        ["モデル", "Qwen3-4B-Instruct-2507-FP8（4.22 GB）"],
        ["KV キャッシュ", "FP8 圧縮（15.03 GB 確保）"],
        ["最大長", "151,355 トークン（ネイティブ 256K / YaRN 不要）"],
    ]),
    37: flow("vLLM Prefix Caching", [
        ("初回だけ", "13.5万トークンを読み込む"),
        ("KV キャッシュ", "GPU メモリに丸ごと保持"),
        ("2ターン目以降", "数秒で返事が返ってくる"),
    ]),
    39: code("ハマり③：vLLM が cutlass を探してクラッシュ", [
        "ModuleNotFoundError: No module named 'cutlass'",
        "",
        "# 原因：Colab 起動後に入った .pth が Python に未反映",
        'site.addsitedir("/usr/local/lib/python3.13/dist-packages")',
    ], hl=[0, 3]),

    # 4. ここからネタバレ注意
    43: big("⚠ ここから『星を継ぐもの』結末ネタバレ全開！"),
    46: table("サシ飲み対談の配役", ["役", "VOICEVOX", "モデル / 担当"], [
        ["ミオ", "離途", "Qwen3-4B-Instruct-2507-FP8（151K）"],
        ["オレ", "剣崎雌雄", "制作者本人（オーディションで決定）"],
    ]),

    # 5. サシ飲み感想戦（1行ごとにチャット吹き出しが積み上がる）
    **TALK_SLIDES,

    # 6. 振り返りとまとめ
    74: bullets("振り返り：4B でここまで読めた！", [
        "134,971 トークンを1冊丸ごとコンテキストに格納",
        "月面発掘・ミネルヴァ仮説・ダンチェッカーの和解・エピローグのコリエルまで正確に言及",
        "Prefix Caching で2ターン目以降もテンポよく会話",
    ]),
    77: table("4B らしいお茶目ポイント", ["場面", "ミオのクセ"], [
        ["データ消失", "「死の直前」を何度も擦る"],
        ["感情移入", "技術トラブルを人生レベルの重い話に繋げる"],
    ]),
    79: bullets("まとめ・次の予定", [
        "ノートブック colab_kenji_bookchat.ipynb を humanlm-opinion に追加",
        "入力欄の拡大＆段落改行表示にアップデート済み",
        "次は A100 が空いてる昼間に Qwen3-30B-A3B（256K）でリベンジ予定",
    ]),
    83: big("動画はここまで。それでは、また次回！"),
    84: title("次回も見てね！", "音声：VOICEVOX:四国めたん／ずんだもん／春日部つむぎ／離途／剣崎雌雄"),
}
