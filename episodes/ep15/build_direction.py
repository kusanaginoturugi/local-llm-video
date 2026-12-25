"""第15弾の台本から、章（screens.tsv）と演出（direction.tsv）を生成する。

Luna（声は冥鳴ひまり）には Live2D がないので、react は付けない（第3弾のひまり・第7弾の読者と同じ扱い）。
"""
import csv
from pathlib import Path

from build_script import parse

HERE = Path(__file__).parent
LINES, CHAPTERS = parse()
STARTS = dict(CHAPTERS)

SCREENS = {
    1: "タイトル",
    3: "クラウド LLM ガチバトル",
    4: "お題：スキャンした文庫本を ePub に",
    5: "5 モデル × 3 段 × 2 台",
    7: "満点級：速い PC 2 本、遅い PC 7 本",
    10: "手順",
    11: "頭はクラウド、手はローカル",
    13: "出場モデル",
    14: "料金表",
    17: "お手本：Sonnet",
    18: "採点：正解テキストと比べる",
    21: "全 30 本の得点",
    24: "ピザン と ビザン",
    27: "2 つの山",
    28: "最高点：Hydrogen high",
    32: "2 台の PC",
    34: "1 本にかかった時間",
    36: "ビザンに触れるまでの呼び出し",
    39: "ピザンとビザンが並んで出た回数",
    42: "速い PC の Haiku",
    49: "遅い PC の Haiku",
    50: "前の日の評価メモ",
    53: "助言役",
    55: "Haiku：自力で気づいたのは 0 本",
    56: "Sol：全体を数えたか",
    58: "気づきガチャ",
    59: "カンニング調査",
    61: "Claude の裏メモ",
    67: "Luna たん",
    70: "本戦：Luna medium",
    78: "Luna low の答案",
    86: "留年の危機",
    88: "補習の時刻表",
    97: "補習 6 回目",
    100: "成績：可",
    106: "逆告発",
    113: "決着の再実行",
    117: "再実行：5 本とも直した",
    119: "外れを 2 回続けて引く確率",
    121: "遅い PC にだけあったメモ",
    125: "パイプラインの宿題",
    128: "Luna たんの成績表",
    130: "エンディング",
}

GAP = {
    3: 0.3,
    9: 0.4,
    20: 0.4,
    21: 0.3,
    30: 0.5,
    35: 0.2,
    37: 0.3,
    41: 0.4,
    46: 0.2,
    48: 0.3,
    51: 0.2,
    58: 0.5,
    63: 0.3,
    66: 0.6,
    68: 0.3,
    71: 0.3,
    75: 0.3,
    82: 0.3,
    85: 0.5,
    98: 0.3,
    99: 0.2,
    101: 0.3,
    104: 0.4,
    109: 0.3,
    112: 0.6,
    117: 0.3,
    124: 0.5,
    127: 0.4,
    129: 0.4,
}

MOTION = {
    3: "jump",
    8: "jump",
    35: "jump",
    38: "shake",
    51: "jump",
    99: "jump",
    101: "jump",
    117: "jump",
}

# 読み（synth.py と check.py --kana で確かめて足す）
YOMI = {
    125: "行の=ぎょうの;「ビザ」=「びざ」;「ン」=「うん」",
}

# 行ごとのカナ（AquesTalk 風）。合成して聞いてから足す
KANA = {}

REACT = {
    # 1. つかみ
    1: "exp_laugh",
    2: "pose_Jaw+mtnBody_think",
    3: "exp_laugh2+mtnBody_point",
    4: "exp_1",
    5: "exp_1+mtnBody_point",
    6: "exp_1",
    7: "exp_1+mtnBody_point",
    8: "exp_surprise+mtnFace_surprise",
    9: "exp_wink",
    # 2. ルール
    10: "exp_1+mtnBody_point",
    11: "exp_1",
    12: "exp_laugh",
    13: "exp_1+mtnBody_point",
    14: "exp_1",
    15: "exp_1",
    16: "pose_Jaw+mtnBody_think",
    17: "exp_1",
    18: "exp_1+mtnBody_point",
    19: "exp_surprise",
    20: "exp_laugh",
    # 3. 結果
    21: "exp_1+mtnBody_point",
    22: "exp_1",
    23: "exp_surprise",
    24: "exp_1+mtnBody_point",
    25: "exp_sad",
    26: "exp_sad2",
    27: "exp_1",
    28: "exp_laugh2+mtnBody_point",
    29: "exp_laugh2",
    30: "exp_wink",
    # 4. 謎解き①
    31: "pose_Jaw+mtnBody_think",
    32: "exp_1",
    33: "exp_1",
    34: "exp_1",
    35: "exp_laugh+mtnBody_laugh",
    36: "exp_1+mtnBody_point",
    37: "exp_laugh",
    38: "exp_surprise2+mtnBody_tremble",
    39: "exp_1",
    40: "exp_surprise",
    41: "exp_sad",
    # 5. 謎解き②
    42: "exp_1+mtnBody_point",
    43: "exp_1",
    44: "exp_smile",
    45: "exp_sad2",
    46: "exp_angry",
    47: "exp_sad3",
    48: "exp_sad3",
    49: "exp_1+mtnBody_point",
    50: "exp_1",
    51: "exp_angry+mtnFace_angry",
    52: "exp_shy",
    53: "exp_1",
    54: "exp_laugh",
    55: "exp_1+mtnBody_point",
    56: "exp_1",
    57: "exp_laugh2",
    58: "exp_wink",
    # 6. カンニング調査
    59: "pose_Jaw+mtnBody_think",
    60: "exp_1",
    61: "exp_1+mtnBody_point",
    62: "exp_1",
    63: "exp_laugh",
    64: "exp_surprise+mtnFace_surprise",
    65: "exp_angry",
    66: "exp_sad3+mtnFace_sad",
    # 7. Luna たんの補習
    67: "exp_1+mtnBody_point",
    69: "exp_surprise",
    70: "exp_sad",
    71: "exp_sad2",
    73: "exp_1",
    74: "exp_angry",
    75: "exp_sad3",
    77: "pose_cross",
    78: "exp_wink",
    80: "exp_sad",
    81: "exp_angry",
    82: "exp_surprise2",
    83: "exp_sad3",
    85: "exp_laugh",
    86: "exp_sad",
    87: "exp_surprise",
    88: "exp_1+mtnBody_point",
    89: "exp_sad",
    91: "exp_angry",
    92: "exp_laugh2",
    93: "exp_sad2",
    95: "exp_sad3+mtnFace_sad",
    96: "exp_sad",
    97: "exp_laugh+mtnBody_point",
    99: "exp_surprise2",
    100: "exp_laugh2",
    102: "exp_laugh+mtnBody_laugh",
    103: "exp_1",
    105: "exp_1",
    106: "exp_sad3",
    108: "exp_shy",
    109: "exp_laugh3",
    110: "exp_shy2",
    112: "exp_angry2",
    # 8. 決着の再実行
    113: "exp_1",
    114: "exp_1+mtnBody_point",
    115: "exp_1",
    116: "pose_Jaw+mtnBody_think",
    117: "exp_laugh2+mtnBody_point",
    118: "exp_surprise",
    119: "exp_1",
    120: "exp_1",
    121: "exp_shy",
    122: "exp_1+mtnBody_point",
    123: "exp_laugh",
    124: "exp_laugh+mtnBody_point",
    # 9. 締め
    125: "exp_1",
    126: "exp_1",
    127: "exp_shy",
    128: "exp_laugh+mtnBody_laugh",
    130: "exp_laugh",
}


def main():
    assert len(LINES) == 130, f"expected 130 lines, got {len(LINES)}"
    for i, (speaker, _) in enumerate(LINES, 1):
        assert speaker != "Luna" or i not in REACT, f"line {i}: Luna has no Live2D"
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
                "", YOMI.get(i, ""), KANA.get(i, ""), "",
            ))
    print(f"wrote screens.tsv and direction.tsv ({len(LINES)} lines)")


if __name__ == "__main__":
    main()
