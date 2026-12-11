"""第12弾の台本から、章（screens.tsv）と演出（direction.tsv）を生成する。

6 台のモデル（Haas など）の行は Irodori-TTS で作る声なので、react（Live2D の表情）は付けない。
めたんがインタビューの聞き手（Q）の行は、マイクを持つ pose_microphone にする。
"""
import csv
from pathlib import Path

from build_script import IRODORI, parse

HERE = Path(__file__).parent
LINES, CHAPTERS = parse()
STARTS = dict(CHAPTERS)

# めたんがインタビューの聞き手（Q）の行
Q = {52, 56, 74, 76, 91, 93, 95, 102, 114, 116, 122, 124, 132, 134, 136}

SCREENS = {
    1: "タイトル",
    3: "今回の主役：わたくしたちの声",
    5: "コース：このシリーズの全セリフ",
    6: "読みの確認（check.py）",
    8: "音声認識ガチバトル・地獄耳はどいつだ",
    10: "ルール：ラリー",
    12: "ステージの種類",
    16: "エントリーリスト",
    17: "Haas の癖（のだ → 野田）",
    20: "Haas のひとこと",
    21: "Kanaria の癖（四十四万…）",
    24: "Kanaria のひとこと",
    25: "Nano の癖（おめえ返上）",
    28: "Nano のひとこと",
    29: "Whisper の癖（大規模ゲームモデル）",
    32: "Whisper のひとこと",
    33: "Parakeet の癖（だまサーバー）",
    36: "Parakeet のひとこと",
    37: "Qwen の癖（地蔵・仏像）",
    40: "Qwen のひとこと",
    41: "6 台の声：Irodori-TTS",
    43: "Haas の声の設定",
    46: "Haas のひとこと（二行で生まれた）",
    47: "声の作り方",
    49: "シェイクダウンの結果",
    52: "シェイクダウンのインタビュー",
    59: "シェイクダウンの結果",
    61: "SSS GPU スーパースペシャル",
    65: "SS1 めたんステージ",
    66: "SS2 ずんだもんステージ",
    69: "SS3 つむぎステージ",
    71: "全車が外した「あーしは？」",
    74: "Day 1 首位インタビュー（Haas）",
    79: "SS4 ひとことステージ",
    83: "SS5 英字ステージ",
    86: "同タイムの 2 台、書き取りは別もの",
    87: "SS6 用語ステージ",
    91: "Day 2 首位インタビュー（Whisper）",
    97: "SSS2 VRAM スーパースペシャル",
    102: "首位から落ちて（Whisper）",
    105: "SS7 一字一句ステージ",
    109: "SS8 地獄耳ステージ",
    114: "SS8 優勝インタビュー（Nano）",
    119: "SS9 辞書持ち込みステージ（キャンセル）",
    120: "用語集の持ち込み方",
    122: "SS9 キャンセル（Whisper・Qwen）",
    129: "最終順位",
    132: "総合優勝インタビュー（Nano）",
    139: "ゴールのあとで（6 台）",
    144: "まとめ",
    147: "ルールで優勝が変わる",
    150: "用語集をプロンプトで渡した Whisper",
    152: "制作者の音声入力",
    155: "Nano 乱入",
    157: "どれもすごい",
    162: "エンディング",
}

GAP = {
    8: 0.3,    # 「題して、……」
    19: 0.2,   # 「野田さんって、だれなのだ！」
    41: 0.4,   # 「ちなみに、6 台の声は……」
    54: 0.4,   # 「てか先輩、なんで敬語なの。」
    55: 0.1,   # 「インタビューだから。」
    73: 0.2,   # 「おしまいって何。」
    76: 0.4,   # 「……ずんだもんの『のだ』ですよね？」
    78: 0.3,   # 「足の具合は、聞いてないから。」
    100: 0.4,   # 「あ、逆転。」
    112: 0.3,  # 「2 字差なのだ！」
    113: 0.3,  # 写真判定
    116: 0.6,  # 「わかりません。」
    118: 0.3,  # 「わかんないんだ。」
    119: 0.3,  # 「……だったんだけど。」
    124: 0.5,  # 「でも、入っていても……」
    125: 0.4,  # 「それは、言わなくていい。」
    129: 0.5,  # 最終順位
    155: 0.2,  # Nano 乱入
    156: 0.3,  # 「理由、そこ？」
    158: 0.6,  # 「……ゲンさん、……」
    160: 0.5,  # 「……てことは、……」
    161: 0.3,  # 「野田さんって呼ばれてたけどね。」
}

MOTION = {
    8: "jump",
    19: "shake",
    42: "jump",
    73: "shake",
    100: "jump",
    112: "jump",
    113: "shake",
    129: "jump",
    160: "jump",
}

# 読み（2026-12-11 に VOICEVOX の読みを全行見て足した。「行」は、くだりと読まれる行がある）
YOMI = {
    39: "信心深く=しんじんぶかく",
    70:"の声=のこえ",
    71: "行が=ぎょうが",
    79: "行が=ぎょうが",
    104: "高すぎ=たかすぎ",
    105: "行の=ぎょうの",
    107: "行は=ぎょうは",
    128: "行で=ぎょうで",
}

REACT = {
    # 1. はじめに
    1: "pose_microphone",
    2: "exp_sad3",
    3: "exp_laugh+mtnBody_point",
    4: "exp_surprise",
    5: "exp_1+mtnBody_point",
    6: "exp_1",
    7: "exp_surprise+mtnFace_surprise",
    8: "exp_laugh2+mtnBody_laugh",
    # 2. ルールはラリー
    9: "exp_1",
    10: "exp_laugh+mtnBody_point",
    11: "pose_Jaw+mtnBody_think",
    12: "exp_1+mtnBody_point",
    13: "exp_1",
    14: "exp_1",
    15: "exp_wink",
    # 3. エントリー
    16: "exp_laugh+mtnBody_point",
    17: "exp_1+mtnBody_point",
    18: "exp_laugh",
    19: "exp_angry+mtnBody_angry",
    21: "exp_1+mtnBody_point",
    22: "exp_laugh",
    23: "exp_surprise",
    25: "exp_1+mtnBody_point",
    26: "exp_laugh2",
    27: "exp_angry",
    29: "exp_1+mtnBody_point",
    30: "exp_laugh",
    31: "pose_cross",
    33: "exp_1+mtnBody_point",
    34: "exp_laugh2",
    35: "exp_laugh3",
    37: "exp_1+mtnBody_point",
    38: "exp_laugh",
    39: "exp_sad2",
    # 3. エントリー（声を当てた Irodori-TTS）
    41: "exp_1+mtnBody_point",
    42: "exp_surprise",
    43: "exp_1",
    44: "exp_laugh",
    45: "pose_Jaw+mtnBody_think",
    47: "exp_1",
    48: "exp_laugh3",
    # 4. シェイクダウン
    49: "exp_1+mtnBody_point",
    50: "exp_laugh",
    51: "exp_surprise",
    54: "exp_1",
    55: "exp_wink",
    59: "exp_surprise",
    60: "exp_1",
    # 5. Day 1
    61: "exp_laugh+mtnBody_point",
    62: "exp_1",
    63: "exp_surprise+mtnFace_surprise",
    64: "exp_1",
    65: "exp_laugh2+mtnBody_point",
    66: "exp_1+mtnBody_point",
    67: "exp_sad2",
    68: "exp_1",
    69: "exp_1+mtnBody_point",
    70: "exp_1",
    71: "exp_1",
    72: "exp_laugh",
    73: "exp_surprise2",
    78: "exp_angry",
    # 6. Day 2
    79: "exp_1+mtnBody_point",
    80: "exp_laugh",
    81: "exp_surprise",
    82: "exp_1",
    83: "exp_1+mtnBody_point",
    84: "exp_1",
    85: "exp_laugh3",
    86: "exp_1+mtnBody_point",
    87: "exp_1+mtnBody_point",
    88: "exp_laugh",
    89: "exp_sad2",
    90: "exp_1",
    # 7. Day 3
    97: "exp_1+mtnBody_point",
    98: "exp_1",
    99: "exp_1",
    100: "exp_surprise2",
    101: "exp_laugh+mtnBody_point",
    104: "exp_laugh+mtnBody_laugh",
    105: "exp_1+mtnBody_point",
    106: "exp_1",
    107: "exp_1",
    108: "exp_1",
    109: "exp_laugh2+mtnBody_point",
    110: "exp_1",
    111: "exp_1",
    112: "exp_surprise2+mtnBody_tremble",
    113: "exp_laugh2+mtnBody_laugh",
    118: "exp_laugh3",
    119: "exp_1+mtnBody_point",
    120: "exp_1",
    121: "exp_sad",
    127: "pose_Jaw+mtnBody_think",
    128: "exp_laugh",
    # 8. 最終順位
    129: "exp_laugh2+mtnBody_point",
    130: "exp_1",
    131: "exp_1",
    138: "pose_cross",
    # 9. まとめ
    144: "exp_1+mtnBody_point",
    145: "exp_1",
    146: "exp_1",
    147: "exp_1+mtnBody_point",
    148: "exp_1",
    149: "pose_Jaw+mtnBody_think",
    150: "exp_laugh+mtnBody_point",
    151: "exp_1",
    152: "exp_1",
    153: "pose_Jaw+mtnBody_think",
    154: "exp_shy",
    156: "exp_surprise2",
    157: "exp_laugh+mtnBody_yes",
    158: "exp_sad3",
    159: "exp_laugh3",
    160: "exp_laugh+mtnBody_laugh",
    161: "exp_laugh3",
    162: "exp_laugh",
}


def main():
    assert len(LINES) == 162, f"expected 162 lines, got {len(LINES)}"
    for i, (speaker, _) in enumerate(LINES, 1):
        assert not (speaker in IRODORI and i in REACT), f"{i}: Irodori の行に react がある"
        if i in Q:
            assert speaker == "めたん", f"{i}: Q はめたんの行"
    react = {**REACT, **{i: "pose_microphone" for i in Q}}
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
