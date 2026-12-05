"""第10弾の台本から、章（screens.tsv）と演出（direction.tsv）を生成する。"""
import csv
from pathlib import Path

from build_script import parse

HERE = Path(__file__).parent
LINES, CHAPTERS = parse()
STARTS = dict(CHAPTERS)

SCREENS = {
    1: "タイトル",
    3: "Gemini の Carbon でトークンを使いすぎた",
    5: "Gemini 4 の Hydrogen・Neon・Carbon（料金と Claude で近いもの）",
    7: "同じ表で Carbon を強調",
    9: "Intelligence Index を解いた時間とコスト（Carbon はじっくり型）",
    13: "Antigravity のキャッシュ問題（2026-11）",
    19: "割れてボロボロのキャップ（写真 3 枚）",
    23: "封筒の裏の見取り図",
    25: "写真と見取り図 → Claude → OpenSCAD",
    27: "OpenSCAD のモデルと断面",
    29: "試作の経緯（1 回目）",
    33: "試作の経緯（2 回目）",
    38: "試作の経緯（3 回目）",
    40: "3 回目の底の刻印（読めない）",
    44: "刻印の直し方（3 回目と 4 回目）",
    45: "完成品（4 回目）",
    48: "最大径 37.6mm が見取り図と一致",
    54: "……ローカル LLM は？",
    56: "だれが何をしたか（ローカル LLM は出番なし）",
    60: "慌ててベンチマーク",
    63: "お題 5 問",
    67: "採点の仕組み",
    69: "挑戦者 4 モデル",
    71: "点数のグラフ",
    73: "問題ごとの ○×",
    77: "sprintf の言い訳",
    79: "念押しの効果（点数のグラフ）",
    81: "Nemotron の考えすぎ",
    83: "5 問目を解けたモデル",
    84: "まとめ",
    91: "エンディング",
    92: "次回も見てね",
}

GAP = {
    18: 0.3,  # 「……だから、しばらく Claude に戻ってきたの。」
    31: 0.6,  # 「……ゆるゆる。」
    40: 0.6,  # 「……ほとんど読めない。」
    45: 0.3,  # 「じゃん。これが完成品。」
    52: 0.6,  # 「……ねえ、めたん先輩。」
    55: 0.8,  # 「……。」
    58: 0.3,  # 「……い、今から使うの！」
    71: 0.5,  # 「じゃあ、結果。……」
    72: 0.15, # 「4 点なのだ！？」
    87: 0.5,  # 「……ねえ、めたん。」
    88: 0.8,  # 「……。」
    91: 0.4,  # 「……つ、次はちゃんと……」
}

MOTION = {
    46: "jump",
    57: "shake",
    58: "shake",
    72: "jump",
    74: "shake",
    89: "jump",
}

YOMI = {
    27: "1 ミリ=いちミリ",
    28: "縁=ふち",
    33: "3 個=さんこ",
    46: "ID32.8=アイディーサンジュウニテンハチ;W2.0=ダブリューニーテンゼロ",
    63: "1 問目=いちもんめ;2 問目=にもんめ",
    64: "3 問目=さんもんめ;4 問目=よんもんめ",
    65: "5 問目=ごもんめ",
    67: "1 問 2 点=いちもんにてん;10 点満点=じってんまんてん",
    71: "10 点中 4 点=じってんちゅうよんてん",
    72: "4 点=よんてん",
    73: "1 問目=いちもんめ;3 問目=さんもんめ;4 問目=よんもんめ",
    77: "3 問目=さんもんめ",
    79: "2 点から 4 点=にてんからよんてん",
    83: "5 問目=ごもんめ",
    84: "4 回=よんかい",
}

REACT = {
    # 1. はじめに
    1: "pose_microphone",
    2: "exp_1+mtnBody_think",
    3: "exp_sad2+mtnFace_sad",
    4: "pose_Jaw+mtnBody_think",
    5: "exp_1+mtnBody_point",
    6: "exp_laugh2",
    7: "exp_1+mtnBody_point",
    8: "exp_smile",
    9: "exp_sad2+mtnBody_think",
    10: "exp_laugh3",
    11: "exp_sad3+mtnFace_sad",
    12: "exp_1+mtnBody_think",
    13: "exp_1+mtnBody_point",
    14: "exp_surprise",
    15: "exp_laugh",
    16: "exp_sad",
    17: "exp_angry",
    18: "exp_shy",
    # 2. 物干し竿のキャップが割れた
    19: "exp_sad+mtnBody_point",
    20: "exp_surprise+mtnFace_surprise",
    21: "exp_1",
    22: "exp_laugh+mtnBody_point",
    # 3. 写真と見取り図から設計
    23: "exp_1+mtnBody_point",
    24: "exp_laugh2",
    25: "exp_laugh+mtnBody_point",
    26: "pose_Jaw+mtnBody_think",
    27: "exp_1",
    28: "exp_surprise",
    # 4. 試作 1・2：ゆるゆる
    29: "exp_laugh+mtnBody_point",
    30: "exp_1",
    31: "exp_sad3+mtnFace_sad",
    32: "exp_sad3",
    33: "exp_1+mtnBody_point",
    34: "exp_laugh",
    35: "exp_laugh2+mtnBody_laugh",
    # 5. 試作 3・4：ペラペラと刻印
    36: "exp_sad2",
    37: "pose_cross",
    38: "exp_laugh+mtnBody_point",
    39: "pose_peacesign",
    40: "exp_sad4+mtnFace_sad",
    41: "exp_laugh2",
    42: "exp_1+mtnBody_point",
    43: "exp_sad2",
    44: "exp_laugh+mtnBody_yes",
    # 6. 完成
    45: "exp_laugh2+mtnBody_laugh",
    46: "exp_laugh+mtnBody_laugh",
    47: "exp_surprise2",
    48: "exp_wink",
    49: "pose_Jaw+mtnBody_think",
    50: "exp_laugh",
    51: "exp_laugh2+mtnBody_laugh",
    # 7. ……で、ローカル LLM は？
    52: "exp_1+mtnBody_think",
    53: "exp_laugh",
    54: "pose_pointing",
    55: "exp_surprise+mtnBody_tremble",
    56: "exp_01",
    57: "exp_angry+mtnFace_angry",
    58: "exp_shy2+mtnBody_no",
    59: "exp_wink",
    # 8. 慌ててベンチマーク
    60: "exp_1+mtnBody_point",
    61: "exp_1",
    62: "exp_smile",
    63: "exp_1+mtnBody_point",
    64: "exp_1",
    65: "exp_1+mtnBody_point",
    66: "exp_2",
    67: "exp_laugh+mtnBody_yes",
    68: "pose_Upper",
    69: "exp_1+mtnBody_point",
    70: "exp_laugh",
    # 9. 結果
    71: "exp_1",
    72: "exp_surprise2+mtnBody_tremble",
    73: "exp_sad",
    74: "exp_surprise",
    75: "exp_sad2",
    76: "exp_angry+mtnBody_angry",
    77: "exp_angry+mtnBody_no",
    78: "exp_laugh3",
    79: "exp_1+mtnBody_point",
    80: "pose_cross",
    81: "exp_sad2",
    82: "exp_laugh2",
    83: "exp_laugh+mtnBody_yes",
    # 10. まとめ
    84: "exp_1+mtnBody_point",
    85: "exp_1",
    86: "exp_wink",
    87: "exp_sad",
    88: "exp_sad4+mtnFace_sad",
    89: "exp_laugh2+mtnBody_laugh",
    90: "pose_peacesign",
    91: "exp_shy+mtnBody_no",
    92: "exp_smile+mtnBody_wave",
}


def main():
    assert len(LINES) == 92, f"expected 92 lines, got {len(LINES)}"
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
