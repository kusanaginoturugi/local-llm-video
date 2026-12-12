"""第13弾の台本から、章（screens.tsv）と演出（direction.tsv）を生成する。"""
import csv
from pathlib import Path

from build_script import parse

HERE = Path(__file__).parent
LINES, CHAPTERS = parse()
STARTS = dict(CHAPTERS)

SCREENS = {
    1: "タイトル",
    3: "OCR 頂上決戦",
    5: "王者：NDLOCR-Lite",
    6: "挑戦者：Stockmark-OCR",
    7: "選手紹介",
    10: "選手紹介（弱点）",
    17: "3 試合",
    18: "『一寸法師』の見開き",
    21: "答え合わせ（青空文庫）",
    23: "第1試合の結果",
    26: "ページ番号の 15 → 第百五章",
    29: "旧字を原本どおりに書いたか",
    31: "1 行の読み比べ（氣・ぱ）",
    32: "止まらなくなった 2 ページ",
    34: "第1試合：NDLOCR の圧勝",
    35: "第2試合：自炊本",
    39: "第2試合の結果",
    41: "第2試合の結果（同点の行）",
    43: "NDLOCR の誤り",
    45: "Stockmark の誤り（書き換え）",
    48: "どっちの誤りが見つけやすい",
    50: "第2試合：Stockmark（作文の反則つき）",
    52: "第3試合：情報通信白書",
    55: "白書 181 ページ",
    57: "第3試合の結果",
    59: "NDLOCR の誤り（英字）",
    61: "Stockmark の誤り",
    64: "pdftotext で抜き出すと",
    69: "Stockmark のブロック",
    72: "Stockmark の土俵：PDF の下ごしらえ",
    76: "第3試合：Stockmark の圧勝",
    77: "判定",
    78: "勝者：Stockmark-OCR",
    83: "制作者の注文：検索できる PDF",
    92: "パ／バの判定に 3 人目の読み",
    96: "見つかったパ／バの誤り",
    99: "全部作り直し中",
    101: "パとバを見落とす理由",
    106: "まとめ",
    114: "エンディング",
}

GAP = {
    3: 0.3,
    24: 0.2,
    27: 0.2,
    28: 0.2,
    34: 0.4,
    35: 0.4,
    42: 0.2,
    47: 0.3,
    50: 0.4,
    51: 0.4,
    58: 0.2,
    65: 0.3,
    76: 0.4,
    77: 0.5,
    78: 0.3,
    81: 0.6,
    82: 0.2,
    87: 0.3,
    88: 0.4,
    90: 0.5,
    98: 0.2,
    106: 0.5,
    111: 0.6,
    113: 0.4,
}

MOTION = {
    3: "jump",
    14: "jump",
    27: "shake",
    34: "jump",
    58: "shake",
    78: "jump",
    79: "jump",
    98: "shake",
}

# 読み（synth.py と check.py --kana で確かめて足す）
YOMI = {
    6: "日本の=にほんの",
    8: "行を=ぎょうを",
    29: "樣=さま",
    41: "行は=ぎょうは",
    52: "節で=せつで",
    60: "wwww=だぶりゅーよっつ",
    61: "関議=かんぎ",
    82: "勝った=かった",
    83: "行に=ぎょうに",
    85: "行に=ぎょうに",
}

REACT = {
    # 1. はじめに
    1: "exp_laugh",
    2: "exp_1",
    3: "exp_laugh2+mtnBody_point",
    4: "pose_Jaw+mtnBody_think",
    5: "exp_1+mtnBody_point",
    6: "exp_laugh+mtnBody_point",
    # 2. 選手紹介
    7: "exp_laugh2+mtnBody_point",
    8: "exp_1",
    9: "exp_laugh",
    10: "exp_sad",
    11: "exp_sad2",
    12: "exp_laugh+mtnBody_point",
    13: "exp_laugh3",
    14: "exp_laugh+mtnBody_laugh",
    15: "exp_1",
    16: "exp_angry",
    17: "exp_wink",
    # 3. 第1試合
    18: "exp_1+mtnBody_point",
    19: "exp_1",
    20: "pose_cross",
    21: "exp_1",
    22: "exp_1",
    23: "exp_1+mtnBody_point",
    24: "exp_surprise",
    25: "exp_angry",
    26: "exp_1+mtnBody_point",
    27: "exp_surprise2+mtnBody_tremble",
    28: "exp_laugh2",
    29: "exp_1+mtnBody_point",
    30: "exp_sad",
    31: "exp_angry2",
    32: "exp_sad3+mtnFace_sad",
    33: "exp_surprise2",
    34: "exp_laugh2+mtnBody_laugh",
    # 4. 第2試合
    35: "exp_1+mtnBody_point",
    36: "exp_1",
    37: "exp_1",
    38: "exp_1",
    39: "exp_1+mtnBody_point",
    40: "exp_laugh+mtnBody_laugh",
    41: "exp_1",
    42: "exp_surprise",
    43: "exp_1+mtnBody_point",
    44: "exp_sad2",
    45: "exp_1+mtnBody_point",
    46: "exp_1",
    47: "exp_sad3",
    48: "exp_1",
    49: "pose_Jaw+mtnBody_think",
    50: "exp_wink",
    # 5. 第3試合
    51: "exp_1+mtnBody_point",
    52: "exp_1",
    53: "exp_1",
    54: "exp_1",
    55: "exp_laugh",
    56: "exp_laugh",
    57: "exp_1+mtnBody_point",
    58: "exp_surprise2",
    59: "exp_sad",
    60: "exp_laugh2",
    61: "exp_laugh+mtnBody_point",
    62: "exp_1",
    63: "exp_laugh",
    64: "exp_1+mtnBody_point",
    65: "exp_surprise",
    66: "exp_1",
    67: "exp_1",
    68: "exp_surprise+mtnFace_surprise",
    69: "exp_laugh+mtnBody_point",
    70: "exp_1",
    71: "exp_laugh",
    72: "exp_1+mtnBody_point",
    73: "exp_laugh",
    74: "exp_smile",
    75: "exp_laugh3",
    76: "exp_laugh2+mtnBody_laugh",
    # 6. 判定
    77: "exp_1+mtnBody_point",
    78: "exp_laugh2+mtnBody_point",
    79: "exp_laugh+mtnBody_laugh",
    80: "exp_1",
    81: "exp_sad3",
    82: "exp_surprise",
    83: "exp_1",
    84: "exp_1+mtnBody_point",
    85: "exp_1",
    86: "exp_1",
    87: "exp_wink",
    88: "exp_sad3",
    89: "exp_laugh2",
    # 7. タッグ
    90: "exp_laugh+mtnBody_point",
    91: "exp_laugh",
    92: "exp_1",
    93: "exp_1+mtnBody_point",
    94: "exp_1",
    95: "exp_laugh",
    96: "exp_laugh2+mtnBody_point",
    97: "exp_1",
    98: "exp_laugh2",
    99: "exp_laugh",
    100: "exp_laugh3",
    101: "exp_1",
    102: "exp_1+mtnBody_point",
    103: "exp_laugh",
    104: "pose_cross",
    105: "exp_wink",
    # 8. まとめ
    106: "exp_1+mtnBody_point",
    107: "exp_1",
    108: "exp_1",
    109: "exp_1",
    110: "exp_laugh+mtnBody_point",
    111: "exp_laugh+mtnBody_laugh",
    112: "exp_laugh3",
    113: "exp_sad3",
    114: "exp_laugh",
}


def main():
    assert len(LINES) == 114, f"expected 114 lines, got {len(LINES)}"
    react = REACT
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
                GAP.get(i, ""), MOTION.get(i, ""), react.get(i, ""),
                "", YOMI.get(i, ""), "", "",
            ))
    print(f"wrote screens.tsv and direction.tsv ({len(LINES)} lines)")


if __name__ == "__main__":
    main()
