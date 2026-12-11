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
Q = {44, 48, 66, 68, 83, 85, 87, 94, 106, 108, 114, 116, 124, 126, 128}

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
    41: "シェイクダウンの結果",
    44: "シェイクダウンのインタビュー",
    51: "シェイクダウンの結果",
    53: "SSS GPU スーパースペシャル",
    57: "SS1 めたんステージ",
    58: "SS2 ずんだもんステージ",
    61: "SS3 つむぎステージ",
    63: "全車が外した「あーしは？」",
    66: "Day 1 首位インタビュー（Haas）",
    71: "SS4 ひとことステージ",
    75: "SS5 英字ステージ",
    78: "同タイムの 2 台、書き取りは別もの",
    79: "SS6 用語ステージ",
    83: "Day 2 首位インタビュー（Whisper）",
    89: "SSS2 VRAM スーパースペシャル",
    94: "首位から落ちて（Whisper）",
    97: "SS7 一字一句ステージ",
    101: "SS8 地獄耳ステージ",
    106: "SS8 優勝インタビュー（Nano）",
    111: "SS9 辞書持ち込みステージ（キャンセル）",
    112: "用語集の持ち込み方",
    114: "SS9 キャンセル（Whisper・Qwen）",
    121: "最終順位",
    124: "総合優勝インタビュー（Nano）",
    131: "ゴールのあとで（6 台）",
    136: "まとめ",
    139: "ルールで優勝が変わる",
    142: "用語集をプロンプトで渡した Whisper",
    144: "制作者の音声入力",
    148: "どれもすごい",
    153: "エンディング",
}

GAP = {
    8: 0.3,    # 「題して、……」
    19: 0.2,   # 「野田さんって、だれなのだ！」
    46: 0.4,   # 「てか先輩、なんで敬語なの。」
    47: 0.1,   # 「インタビューだから。」
    65: 0.2,   # 「おしまいって何。」
    68: 0.4,   # 「……ずんだもんの『のだ』ですよね？」
    70: 0.3,   # 「足の具合は、聞いてないから。」
    92: 0.4,   # 「あ、逆転。」
    104: 0.3,  # 「2 字差なのだ！」
    105: 0.3,  # 写真判定
    108: 0.6,  # 「わかりません。」
    110: 0.3,  # 「わかんないんだ。」
    111: 0.3,  # 「……だったんだけど。」
    116: 0.5,  # 「でも、入っていても……」
    117: 0.4,  # 「それは、言わなくていい。」
    121: 0.5,  # 最終順位
    147: 0.3,  # 「理由、そこ？」
    149: 0.6,  # 「……ゲンさん、……」
    151: 0.5,  # 「……てことは、……」
    152: 0.3,  # 「野田さんって呼ばれてたけどね。」
}

MOTION = {
    8: "jump",
    19: "shake",
    65: "shake",
    92: "jump",
    104: "jump",
    105: "shake",
    121: "jump",
    151: "jump",
}

# 読み（2026-12-11 に VOICEVOX の読みを全行見て足した。「行」は、くだりと読まれる行がある）
YOMI = {
    39: "信心深く=しんじんぶかく",
    62:"の声=のこえ",
    63: "行が=ぎょうが",
    71: "行が=ぎょうが",
    96: "高すぎ=たかすぎ",
    97: "行の=ぎょうの",
    99: "行は=ぎょうは",
    120: "行で=ぎょうで",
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
    # 4. シェイクダウン
    41: "exp_1+mtnBody_point",
    42: "exp_laugh",
    43: "exp_surprise",
    46: "exp_1",
    47: "exp_wink",
    51: "exp_surprise",
    52: "exp_1",
    # 5. Day 1
    53: "exp_laugh+mtnBody_point",
    54: "exp_1",
    55: "exp_surprise+mtnFace_surprise",
    56: "exp_1",
    57: "exp_laugh2+mtnBody_point",
    58: "exp_1+mtnBody_point",
    59: "exp_sad2",
    60: "exp_1",
    61: "exp_1+mtnBody_point",
    62: "exp_1",
    63: "exp_1",
    64: "exp_laugh",
    65: "exp_surprise2",
    70: "exp_angry",
    # 6. Day 2
    71: "exp_1+mtnBody_point",
    72: "exp_laugh",
    73: "exp_surprise",
    74: "exp_1",
    75: "exp_1+mtnBody_point",
    76: "exp_1",
    77: "exp_laugh3",
    78: "exp_1+mtnBody_point",
    79: "exp_1+mtnBody_point",
    80: "exp_laugh",
    81: "exp_sad2",
    82: "exp_1",
    # 7. Day 3
    89: "exp_1+mtnBody_point",
    90: "exp_1",
    91: "exp_1",
    92: "exp_surprise2",
    93: "exp_laugh+mtnBody_point",
    96: "exp_laugh+mtnBody_laugh",
    97: "exp_1+mtnBody_point",
    98: "exp_1",
    99: "exp_1",
    100: "exp_1",
    101: "exp_laugh2+mtnBody_point",
    102: "exp_1",
    103: "exp_1",
    104: "exp_surprise2+mtnBody_tremble",
    105: "exp_laugh2+mtnBody_laugh",
    110: "exp_laugh3",
    111: "exp_1+mtnBody_point",
    112: "exp_1",
    113: "exp_sad",
    119: "pose_Jaw+mtnBody_think",
    120: "exp_laugh",
    # 8. 最終順位
    121: "exp_laugh2+mtnBody_point",
    122: "exp_1",
    123: "exp_1",
    130: "pose_cross",
    # 9. まとめ
    136: "exp_1+mtnBody_point",
    137: "exp_1",
    138: "exp_1",
    139: "exp_1+mtnBody_point",
    140: "exp_1",
    141: "pose_Jaw+mtnBody_think",
    142: "exp_laugh+mtnBody_point",
    143: "exp_1",
    144: "exp_1",
    145: "pose_Jaw+mtnBody_think",
    146: "exp_shy",
    147: "exp_surprise2",
    148: "exp_laugh+mtnBody_yes",
    149: "exp_sad3",
    150: "exp_laugh3",
    151: "exp_laugh+mtnBody_laugh",
    152: "exp_laugh3",
    153: "exp_laugh",
}


def main():
    assert len(LINES) == 153, f"expected 153 lines, got {len(LINES)}"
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
