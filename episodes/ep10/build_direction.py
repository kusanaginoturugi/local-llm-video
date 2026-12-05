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
    8: "割れてボロボロのキャップ（写真 3 枚）",
    12: "封筒の裏の見取り図",
    14: "写真と見取り図 → Claude → OpenSCAD",
    16: "OpenSCAD のモデルと断面",
    18: "試作の経緯（1 回目）",
    22: "試作の経緯（2 回目）",
    27: "試作の経緯（3 回目）",
    29: "3 回目の底の刻印（読めない）",
    33: "刻印の直し方（3 回目と 4 回目）",
    34: "完成品（4 回目）",
    37: "最大径 37.6mm が見取り図と一致",
    43: "……ローカル LLM は？",
    45: "だれが何をしたか（ローカル LLM は出番なし）",
    49: "慌ててベンチマーク",
    52: "お題 5 問",
    56: "採点の仕組み",
    58: "挑戦者 4 モデル",
    60: "点数のグラフ",
    62: "問題ごとの ○×",
    66: "sprintf の言い訳",
    68: "念押しの効果（点数のグラフ）",
    70: "Nemotron の考えすぎ",
    72: "5 問目を解けたモデル",
    73: "まとめ",
    80: "エンディング",
    81: "次回も見てね",
}

GAP = {
    7: 0.3,   # 「……だから、しばらく Claude に戻ってきたの。」
    20: 0.6,  # 「……ゆるゆる。」
    29: 0.6,  # 「……ほとんど読めない。」
    34: 0.3,  # 「じゃん。これが完成品。」
    41: 0.6,  # 「……ねえ、めたん先輩。」
    44: 0.8,  # 「……。」
    47: 0.3,  # 「……い、今から使うの！」
    60: 0.5,  # 「じゃあ、結果。……」
    61: 0.15, # 「4 点なのだ！？」
    76: 0.5,  # 「……ねえ、めたん。」
    77: 0.8,  # 「……。」
    80: 0.4,  # 「……つ、次はちゃんと……」
}

MOTION = {
    35: "jump",
    46: "shake",
    47: "shake",
    61: "jump",
    63: "shake",
    78: "jump",
}

YOMI = {
    9: "竿=サオ",
    16: "1 ミリ=いちミリ",
    17: "縁=ふち",
    22: "3 個=さんこ",
    35: "ID32.8=アイディーサンジュウニテンハチ;W2.0=ダブリューニーテンゼロ",
    52: "1 問目=いちもんめ;2 問目=にもんめ",
    53: "3 問目=さんもんめ;4 問目=よんもんめ",
    54: "5 問目=ごもんめ",
    56: "1 問 2 点=いちもんにてん;10 点満点=じってんまんてん",
    60: "10 点中 4 点=じってんちゅうよんてん",
    61: "4 点=よんてん",
    62: "1 問目=いちもんめ;3 問目=さんもんめ;4 問目=よんもんめ",
    66: "3 問目=さんもんめ",
    68: "2 点から 4 点=にてんからよんてん",
    72: "5 問目=ごもんめ",
    73: "4 回=よんかい",
}

REACT = {
    # 1. はじめに
    1: "pose_microphone",
    2: "exp_1+mtnBody_think",
    3: "exp_sad2+mtnFace_sad",
    4: "exp_surprise",
    5: "exp_sad3",
    6: "exp_angry",
    7: "exp_shy",
    # 2. 物干し竿のキャップが割れた
    8: "exp_sad+mtnBody_point",
    9: "exp_surprise+mtnFace_surprise",
    10: "exp_1",
    11: "exp_laugh+mtnBody_point",
    # 3. 写真と見取り図から設計
    12: "exp_1+mtnBody_point",
    13: "exp_laugh2",
    14: "exp_laugh+mtnBody_point",
    15: "pose_Jaw+mtnBody_think",
    16: "exp_1",
    17: "exp_surprise",
    # 4. 試作 1・2：ゆるゆる
    18: "exp_laugh+mtnBody_point",
    19: "exp_1",
    20: "exp_sad3+mtnFace_sad",
    21: "exp_sad3",
    22: "exp_1+mtnBody_point",
    23: "exp_laugh",
    24: "exp_laugh2+mtnBody_laugh",
    # 5. 試作 3・4：ペラペラと刻印
    25: "exp_sad2",
    26: "pose_cross",
    27: "exp_laugh+mtnBody_point",
    28: "pose_peacesign",
    29: "exp_sad4+mtnFace_sad",
    30: "exp_laugh2",
    31: "exp_1+mtnBody_point",
    32: "exp_sad2",
    33: "exp_laugh+mtnBody_yes",
    # 6. 完成
    34: "exp_laugh2+mtnBody_laugh",
    35: "exp_laugh+mtnBody_laugh",
    36: "exp_surprise2",
    37: "exp_wink",
    38: "pose_Jaw+mtnBody_think",
    39: "exp_laugh",
    40: "exp_laugh2+mtnBody_laugh",
    # 7. ……で、ローカル LLM は？
    41: "exp_1+mtnBody_think",
    42: "exp_laugh",
    43: "pose_pointing",
    44: "exp_surprise+mtnBody_tremble",
    45: "exp_01",
    46: "exp_angry+mtnFace_angry",
    47: "exp_shy2+mtnBody_no",
    48: "exp_wink",
    # 8. 慌ててベンチマーク
    49: "exp_1+mtnBody_point",
    50: "exp_1",
    51: "exp_smile",
    52: "exp_1+mtnBody_point",
    53: "exp_1",
    54: "exp_1+mtnBody_point",
    55: "exp_2",
    56: "exp_laugh+mtnBody_yes",
    57: "pose_Upper",
    58: "exp_1+mtnBody_point",
    59: "exp_laugh",
    # 9. 結果
    60: "exp_1",
    61: "exp_surprise2+mtnBody_tremble",
    62: "exp_sad",
    63: "exp_surprise",
    64: "exp_sad2",
    65: "exp_angry+mtnBody_angry",
    66: "exp_angry+mtnBody_no",
    67: "exp_laugh3",
    68: "exp_1+mtnBody_point",
    69: "pose_cross",
    70: "exp_sad2",
    71: "exp_laugh2",
    72: "exp_laugh+mtnBody_yes",
    # 10. まとめ
    73: "exp_1+mtnBody_point",
    74: "exp_1",
    75: "exp_wink",
    76: "exp_sad",
    77: "exp_sad4+mtnFace_sad",
    78: "exp_laugh2+mtnBody_laugh",
    79: "pose_peacesign",
    80: "exp_shy+mtnBody_no",
    81: "exp_smile+mtnBody_wave",
}


def main():
    assert len(LINES) == 81, f"expected 81 lines, got {len(LINES)}"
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
