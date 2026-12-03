"""第9弾の台本から、章（screens.tsv）と演出（direction.tsv）を生成する。"""
import csv
from pathlib import Path

from build_script import parse

HERE = Path(__file__).parent
LINES, CHAPTERS = parse()
STARTS = dict(CHAPTERS)

SCREENS = {
    1: "タイトル",
    3: "第5弾の続き：検索可能PDF → 縦書きePub 3",
    7: "自炊本から ePub 3 までの 6 段階",
    9: "Step 1: 二重 OCR（NDLOCR-Lite + YomiToku）",
    11: "Step 2: パ／バ判定（画像確率＋Gemma 4 12B）",
    13: "Step 3: OCR 食い違い判定（2 回質問）",
    15: "Step 4: ルビ抽出と親文字の対応づけ",
    17: "Step 5: ルビ検算・章番号・青空文庫形式",
    22: "Step 6: AozoraEpub3 で縦書き ePub 3 完成（全 6 段階まとめ）",
    24: "最後の壁：人間の目視レビュー（1 冊 30〜60 か所）",
    30: "検証条件：正解済み 61 問 × 10 枚コンタクトシート",
    32: "エントリー 5 モデル（Claude 3 種 vs Gemini 2 種）",
    35: "3 人の順位予想",
    38: "結果発表：5 モデル横並び比較表",
    39: "正解率 vs 1 冊あたりコスト（グラフ）",
    43: "失敗パターン①：Claude Sonnet の脳内補完",
    47: "失敗パターン②：Haiku のラベル逆転 ＆ Flash-Lite の過信",
    51: "Gemini Flash vs Claude Opus（精度互角・コスト 1/50）",
    54: "改善策：頻出カタカナ上位 50 語を自動添付",
    57: "ハイブリッド運用（ローカル LLM ＋ 2 円の Flash）",
    60: "まとめ",
    64: "エンディング",
    65: "次回も見てね",
}

GAP = {
    5: 0.6,   # 「……まだ読んでない。」
    6: 0.15,  # 「本末転倒じゃん！」
    14: 0.4,  # 「ふぁぁ……まだ続くのだ？」
    18: 0.4,  # 「……あー、めたん先輩。ずんだもん先輩、完全に寝てるんだけど。」
    19: 0.25, # 「えっ……こらっ、起きなさい！」
    20: 0.15, # 「はっ！？　な、寝てないのだ！」
    22: 0.3,  # 「……気を取り直して、最後の第6段階。」
    37: 0.5,  # 「じゃあ、実測結果いくわよ！」
    38: 0.4,  # 「じゃん。61 問の実効正解率、1 位は……」
    39: 0.2,  # 「ええええええ！？」
    41: 0.25, # 「ちょっと待って、表の一番下！」
    53: 0.2,  # 「金欠は余計よ！」
    63: 0.5,  # 「……で、めたん。」
    64: 0.6,  # 「……ePub 化が一段落したら……」
}

MOTION = {
    4: "jump",
    19: "shake",
    20: "jump",
    39: "jump",
    44: "shake",
    53: "shake",
    63: "jump",
}

YOMI = {
    9: "前処理=まえしょり;行画像=ぎょうがぞう",
    10: "2個=にこ",
    13: "二回=にかい",
    17: "検算=けんざん;章番号=しょうばんごう",
    22: "縦中横=たてちゅうよこ",
    26: "検算=けんざん",
    28: "積ん読=つんどく",
    30: "61か所=ろくじゅういっかしょ",
    34: "1位=いちい",
    35: "1位=いちい",
    38: "61問中=ろくじゅういちもんちゅう",
    40: "61問中=ろくじゅういちもんちゅう",
    41: "最下位=さいかい",
    43: "1 文字=ひともじ",
    51: "1 問=いちもん;50 分の 1=ごじゅうぶんのいち",
    52: "一択=いったく",
    55: "50語=ごじゅうご",
    57: "言った数か所=いった、すうかしょ",
    61: "61問=ろくじゅういちもん",
}

REACT = {
    # 1. はじめに
    1: "pose_microphone",
    2: "exp_1+mtnBody_think",
    3: "exp_laugh+mtnBody_point",
    4: "exp_laugh2+mtnBody_laugh",
    5: "exp_sad+mtnFace_sad",
    6: "exp_angry",
    # 2. 自炊本から ePub 3 までの長い道のり
    7: "exp_1+mtnBody_point",
    8: "pose_cross",
    9: "exp_1",
    10: "exp_surprise",
    11: "exp_1+mtnBody_point",
    12: "exp_laugh+mtnBody_laugh",
    13: "exp_1",
    14: "exp_sad3",
    # 14 行目の眠そうな顔のあと、15〜19 行目はずんだもんが寝たまま。17 行目でつむぎが気付いてあちゃー顔
    15: "exp_laugh+mtnBody_point;ずんだもん:exp_sleep",
    16: "exp_1+mtnBody_think;ずんだもん:exp_sleep",
    17: "exp_1;ずんだもん:exp_sleep;つむぎ:exp_sad2",
    18: "exp_sad2;ずんだもん:exp_sleep",
    19: "exp_angry2+mtnBody_angry;ずんだもん:exp_sleep",
    20: "exp_surprise+mtnFace_surprise",
    21: "exp_sad",
    22: "exp_laugh2+mtnBody_laugh",
    23: "exp_laugh+mtnBody_laugh",
    # 3. 最後の壁：人間の目視レビュー
    24: "exp_sad",
    25: "exp_1+mtnBody_think",
    26: "exp_sad2",
    27: "exp_surprise",
    28: "exp_sad3+mtnFace_sad",
    29: "exp_laugh+mtnBody_point",
    30: "exp_wink",
    31: "pose_peacesign",
    # 4. 5 モデル横並び比較：まずは予想！
    32: "exp_1+mtnBody_point",
    33: "exp_laugh+mtnBody_laugh",
    34: "exp_wink",
    35: "pose_Upper+mtnBody_laugh",
    36: "exp_1+mtnBody_think",
    37: "exp_laugh2",
    # 5. 予想外の結果発表！
    38: "exp_laugh2+mtnBody_point",
    39: "exp_surprise2+mtnBody_tremble",
    40: "exp_1+mtnBody_point",
    41: "exp_surprise2+mtnFace_surprise",
    42: "exp_wink",
    # 6. 各モデルの意外な落とし穴
    43: "exp_1+mtnBody_point",
    44: "exp_surprise+mtnFace_surprise",
    45: "exp_sad",
    46: "exp_1+mtnBody_think",
    47: "exp_sad2",
    48: "exp_laugh+mtnBody_laugh",
    49: "exp_1",
    50: "exp_angry",
    51: "exp_laugh+mtnBody_yes",
    52: "exp_laugh2+mtnBody_laugh",
    53: "exp_angry+mtnBody_no",
    # 7. 人名辞書を添えて、完全自動化へ
    54: "pose_pointing",
    55: "exp_laugh+mtnBody_yes",
    56: "pose_Jaw+mtnBody_think",
    57: "exp_laugh2+mtnBody_point",
    58: "exp_laugh+mtnBody_laugh",
    59: "pose_peacesign",
    # 8. まとめ
    60: "exp_1+mtnBody_point",
    61: "exp_laugh+mtnBody_yes",
    62: "exp_laugh",
    63: "exp_laugh2+mtnBody_laugh",
    64: "exp_shy",
    65: "exp_smile+mtnBody_wave",
}


def main():
    assert len(LINES) == 65, f"expected 65 lines, got {len(LINES)}"
    with (HERE / "screens.tsv").open("w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(("no", "section", "speaker", "screen"))
        sec = ""
        for i, (speaker, _) in enumerate(LINES, 1):
            if i in STARTS:
                sec = STARTS[i]
            w.writerow((i, sec, speaker, SCREENS.get(i, "")))

    with (HERE / "direction.tsv").open("w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(("no", "speaker", "style", "intonation", "speed", "gap", "motion", "react", "sound", "yomi", "kana", "memo"))
        for i, (speaker, _) in enumerate(LINES, 1):
            w.writerow((
                i, speaker, "", "", "",
                GAP.get(i, ""), MOTION.get(i, ""), REACT.get(i, ""),
                "", YOMI.get(i, ""), "", "",
            ))
    print(f"wrote screens.tsv and direction.tsv ({len(LINES)} lines)")


if __name__ == "__main__":
    main()
