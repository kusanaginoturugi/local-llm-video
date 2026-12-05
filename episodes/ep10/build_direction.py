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
    15: "割れてボロボロのキャップ（写真 3 枚）",
    19: "封筒の裏の見取り図",
    21: "写真と見取り図 → Claude → OpenSCAD",
    23: "OpenSCAD のモデルと断面",
    25: "試作の経緯（1 回目）",
    29: "試作の経緯（2 回目）",
    34: "試作の経緯（3 回目）",
    36: "3 回目の底の刻印（読めない）",
    40: "刻印の直し方（3 回目と 4 回目）",
    41: "完成品（4 回目）",
    44: "最大径 37.6mm が見取り図と一致",
    50: "……ローカル LLM は？",
    52: "だれが何をしたか（ローカル LLM は出番なし）",
    56: "慌ててベンチマーク",
    59: "お題 5 問",
    63: "採点の仕組み",
    65: "挑戦者 4 モデル",
    67: "点数のグラフ",
    69: "問題ごとの ○×",
    73: "sprintf の言い訳",
    75: "念押しの効果（点数のグラフ）",
    77: "Nemotron の考えすぎ",
    79: "5 問目を解けたモデル",
    80: "まとめ",
    87: "エンディング",
    88: "次回も見てね",
}

GAP = {
    14: 0.3,  # 「……だから、しばらく Claude に戻ってきたの。」
    27: 0.6,  # 「……ゆるゆる。」
    36: 0.6,  # 「……ほとんど読めない。」
    41: 0.3,  # 「じゃん。これが完成品。」
    48: 0.6,  # 「……ねえ、めたん先輩。」
    51: 0.8,  # 「……。」
    54: 0.3,  # 「……い、今から使うの！」
    67: 0.5,  # 「じゃあ、結果。……」
    68: 0.15, # 「4 点なのだ！？」
    83: 0.5,  # 「……ねえ、めたん。」
    84: 0.8,  # 「……。」
    87: 0.4,  # 「……つ、次はちゃんと……」
}

MOTION = {
    42: "jump",
    53: "shake",
    54: "shake",
    68: "jump",
    70: "shake",
    85: "jump",
}

YOMI = {
    23: "1 ミリ=いちミリ",
    24: "縁=ふち",
    29: "3 個=さんこ",
    42: "ID32.8=アイディーサンジュウニテンハチ;W2.0=ダブリューニーテンゼロ",
    59: "1 問目=いちもんめ;2 問目=にもんめ",
    60: "3 問目=さんもんめ;4 問目=よんもんめ",
    61: "5 問目=ごもんめ",
    63: "1 問 2 点=いちもんにてん;10 点満点=じってんまんてん",
    67: "10 点中 4 点=じってんちゅうよんてん",
    68: "4 点=よんてん",
    69: "1 問目=いちもんめ;3 問目=さんもんめ;4 問目=よんもんめ",
    73: "3 問目=さんもんめ",
    75: "2 点から 4 点=にてんからよんてん",
    79: "5 問目=ごもんめ",
    80: "4 回=よんかい",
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
    12: "exp_sad",
    13: "exp_angry",
    14: "exp_shy",
    # 2. 物干し竿のキャップが割れた
    15: "exp_sad+mtnBody_point",
    16: "exp_surprise+mtnFace_surprise",
    17: "exp_1",
    18: "exp_laugh+mtnBody_point",
    # 3. 写真と見取り図から設計
    19: "exp_1+mtnBody_point",
    20: "exp_laugh2",
    21: "exp_laugh+mtnBody_point",
    22: "pose_Jaw+mtnBody_think",
    23: "exp_1",
    24: "exp_surprise",
    # 4. 試作 1・2：ゆるゆる
    25: "exp_laugh+mtnBody_point",
    26: "exp_1",
    27: "exp_sad3+mtnFace_sad",
    28: "exp_sad3",
    29: "exp_1+mtnBody_point",
    30: "exp_laugh",
    31: "exp_laugh2+mtnBody_laugh",
    # 5. 試作 3・4：ペラペラと刻印
    32: "exp_sad2",
    33: "pose_cross",
    34: "exp_laugh+mtnBody_point",
    35: "pose_peacesign",
    36: "exp_sad4+mtnFace_sad",
    37: "exp_laugh2",
    38: "exp_1+mtnBody_point",
    39: "exp_sad2",
    40: "exp_laugh+mtnBody_yes",
    # 6. 完成
    41: "exp_laugh2+mtnBody_laugh",
    42: "exp_laugh+mtnBody_laugh",
    43: "exp_surprise2",
    44: "exp_wink",
    45: "pose_Jaw+mtnBody_think",
    46: "exp_laugh",
    47: "exp_laugh2+mtnBody_laugh",
    # 7. ……で、ローカル LLM は？
    48: "exp_1+mtnBody_think",
    49: "exp_laugh",
    50: "pose_pointing",
    51: "exp_surprise+mtnBody_tremble",
    52: "exp_01",
    53: "exp_angry+mtnFace_angry",
    54: "exp_shy2+mtnBody_no",
    55: "exp_wink",
    # 8. 慌ててベンチマーク
    56: "exp_1+mtnBody_point",
    57: "exp_1",
    58: "exp_smile",
    59: "exp_1+mtnBody_point",
    60: "exp_1",
    61: "exp_1+mtnBody_point",
    62: "exp_2",
    63: "exp_laugh+mtnBody_yes",
    64: "pose_Upper",
    65: "exp_1+mtnBody_point",
    66: "exp_laugh",
    # 9. 結果
    67: "exp_1",
    68: "exp_surprise2+mtnBody_tremble",
    69: "exp_sad",
    70: "exp_surprise",
    71: "exp_sad2",
    72: "exp_angry+mtnBody_angry",
    73: "exp_angry+mtnBody_no",
    74: "exp_laugh3",
    75: "exp_1+mtnBody_point",
    76: "pose_cross",
    77: "exp_sad2",
    78: "exp_laugh2",
    79: "exp_laugh+mtnBody_yes",
    # 10. まとめ
    80: "exp_1+mtnBody_point",
    81: "exp_1",
    82: "exp_wink",
    83: "exp_sad",
    84: "exp_sad4+mtnFace_sad",
    85: "exp_laugh2+mtnBody_laugh",
    86: "pose_peacesign",
    87: "exp_shy+mtnBody_no",
    88: "exp_smile+mtnBody_wave",
}


def main():
    assert len(LINES) == 88, f"expected 88 lines, got {len(LINES)}"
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
