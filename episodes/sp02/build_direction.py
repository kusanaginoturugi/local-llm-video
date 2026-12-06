"""第7弾外伝（sp02）の台本から、章（screens.tsv）と演出（direction.tsv）を生成する。

見た目は Live2D（ep07・ep08・sp01 と同じ）。
対談パートの「ミオ」（離途）と「オレ」（剣崎雌雄）は Live2D がないため react を付けず、
画面側（slides.py）のチャット吹き出しで掛け合いを見せる。
"""
import csv
from pathlib import Path

from build_script import parse

HERE = Path(__file__).parent
LINES, CHAPTERS = parse()
STARTS = dict(CHAPTERS)
TALKERS = {"ミオ", "オレ"}

# 画面が変わる行。slides.py の SLIDES と一致させる
SCREENS = {
    1: "タイトル",
    3: "第7弾の振り返り",
    5: "ローカル 12GB の限界",
    7: "今回の企画：Colab で1冊丸ごと＋サシ飲み",
    9: "冒頭のネタバレ注意",
    12: "HumanLM の壁（8B / 32K）",
    16: "Google AI Pro の Colab 特典（374 CU）",
    18: "なぜ Gemini アプリではなく Colab か",
    23: "Colab ハマり祭り①：A100 満員 → T4",
    29: "Colab ハマり祭り②：本文 134,971 トークン",
    34: "対策：Qwen3-2507（ネイティブ 256K）＋ L4",
    37: "vLLM Prefix Caching",
    39: "Colab ハマり祭り③：cutlass モジュール罠",
    43: "ネタバレ警告（本気）",
    46: "対談の配役（ミオ＝離途／オレ＝剣崎雌雄）",
    # 対談パート（毎行、吹き出しを1つずつ増やしてチャット形式で表示）
    **{no: f"対談（{LINES[no - 1][0]}）" for no in range(48, 74)},
    # 振り返りとまとめ
    74: "振り返り：4B で 13.5万トークン読めた！",
    77: "4B らしいお茶目さ（死の直前を擦りすぎ）",
    79: "まとめ・ノートブック案内（humanlm-opinion）",
    83: "それでは、また次回",
    84: "次回も見てね",
}

# 行の前の間（秒）
GAP = {
    9: 0.6,     # 冒頭のネタバレ注意
    11: 0.25,
    17: 0.15,   # 「374！？」
    24: 0.25,   # 「けど？」
    25: 0.5,    # 「A100、満員で繋がらなかった」
    26: 0.15,   # 「えっ、374ユニットもあるのに！？」
    30: 0.6,    # 「本文だけで、13万4971トークン」
    31: 0.15,   # 「じゅうさんまん！？」
    33: 0.4,    # 「詰んだのだ……」
    39: 0.6,    # 「……と思ったら」
    43: 0.7,    # ここからネタバレ注意
    44: 0.5,
    47: 0.4,
    48: 0.8,    # 対談パート開始
    50: 0.5,
    56: 0.5,
    60: 0.5,
    63: 0.5,
    66: 0.5,
    68: 0.5,
    72: 0.6,
    74: 0.9,    # 対談終了 → 3人に戻る
    77: 0.4,
    83: 0.6,    # 「……それはまた今度」
}

MOTION = {
    2: "jump",
    11: "jump",
    17: "jump",
    25: "shake",
    26: "jump",
    28: "jump",
    31: "jump",
    33: "shake",
    38: "jump",
    39: "shake",
    42: "jump",
    74: "jump",
}

# Live2D 表情＋モーション
REACT = {
    # 1. はじめに
    1: "pose_microphone",
    2: "exp_laugh+mtnBody_laugh",
    3: "exp_1+mtnBody_point",
    4: "exp_laugh",
    5: "exp_sad2+mtnBody_no",
    6: "pose_Jaw+mtnBody_think",
    7: "exp_laugh+mtnBody_point",
    8: "exp_surprise+mtnFace_surprise",
    9: "exp_sad",
    10: "exp_1",
    11: "exp_surprise2+mtnBody_tremble",
    # 2. Colab なら一冊丸ごと入るのか？
    12: "exp_1+mtnBody_think",
    13: "exp_wink",
    14: "exp_1+mtnBody_point",
    15: "pose_Jaw+mtnBody_think",
    16: "exp_laugh",
    17: "exp_surprise2+mtnFace_surprise",
    18: "exp_1",
    19: "pose_Jaw+mtnBody_think",
    20: "exp_sad2",
    21: "exp_laugh+mtnBody_yes",
    22: "exp_laugh",
    # 3. 13.5万トークンの壁とハマり祭り
    23: "exp_1+mtnBody_point",
    24: "exp_surprise",
    25: "exp_sad3+mtnFace_sad",
    26: "exp_surprise2",
    27: "exp_sad2",
    28: "exp_angry+mtnBody_angry",
    29: "exp_1",
    30: "exp_surprise",
    31: "exp_surprise2+mtnFace_surprise",
    32: "exp_sad3",
    33: "exp_sad3",
    34: "exp_laugh+mtnBody_point",
    35: "exp_1",
    36: "exp_laugh+mtnBody_yes",
    37: "exp_laugh2+mtnBody_laugh",
    38: "exp_laugh+mtnBody_laugh",
    39: "exp_sad3+mtnFace_sad",
    40: "exp_sad2",
    41: "exp_wink",
    42: "exp_laugh+mtnBody_laugh",
    # 4. ここからネタバレ注意
    43: "exp_1+mtnBody_point",
    44: "exp_sad",
    45: "pose_pointing",
    46: "exp_laugh",
    47: "exp_laugh+mtnBody_laugh",
    # 6. 振り返りとまとめ
    74: "exp_surprise+mtnFace_surprise",
    75: "exp_laugh2+mtnBody_laugh",
    76: "exp_laugh+mtnBody_yes",
    77: "pose_cross",
    78: "exp_wink",
    79: "exp_1+mtnBody_point",
    80: "exp_laugh",
    81: "exp_smile+mtnBody_laugh",
    82: "pose_pointing",
    83: "exp_shy+mtnFace_shy",
    84: "exp_smile+mtnBody_wave",
}

YOMI = {
    72: "良い=いい",
}

# Live2D のモデルにある名前（ep07 と同じ検証セット）
EXP = {
    "めたん": {"exp_laugh", "exp_laugh2", "exp_sad", "exp_sad2", "exp_sad3", "exp_sad4", "exp_angry", "exp_angry2",
              "exp_angry3", "exp_shy", "exp_shy2", "exp_surprise", "exp_wink", "exp_1", "exp_2", "exp_3", "exp_4",
              "exp_5", "exp_6", "pose_Middle", "pose_Waist", "pose_manju", "pose_microphone"},
    "ずんだもん": {"exp_smile", "exp_laugh", "exp_laugh2", "exp_sad", "exp_sad2", "exp_sad3", "exp_angry", "exp_angry2",
                "exp_angry3", "exp_shy", "exp_shy2", "exp_surprise", "exp_surprise2", "exp_sleep", "exp_01", "exp_02",
                "exp_03", "exp_04", "exp_05", "pose_Upper", "pose_cross", "pose_chop", "pose_Jaw"},
    "つむぎ": {"exp_1", "exp_2", "exp_3", "exp_4", "exp_angry", "exp_angry2", "exp_laugh", "exp_laugh2", "exp_laugh3",
              "exp_sad", "exp_sad2", "exp_sad3", "exp_shy", "exp_shy2", "exp_surprise", "exp_surprise2", "exp_wink",
              "pose_Middle", "pose_Middle2", "pose_Middle3", "pose_peacesign", "pose_peacesign2", "pose_peacesign3",
              "pose_pointing"},
}
MTN_COMMON = {"mtnBody_angry", "mtnBody_laugh", "mtnBody_no", "mtnBody_point", "mtnBody_think", "mtnBody_tremble",
              "mtnBody_yes", "mtnFace_laugh", "mtnFace_sad", "mtnFace_shy", "mtnFace_surprise"}
MTN = {
    "めたん": MTN_COMMON,
    "ずんだもん": MTN_COMMON | {"mtnBody_wave"},
    "つむぎ": MTN_COMMON | {"mtnFace_angry", "mtnBody_peacesign"},
}


def check_react():
    for no, spec in REACT.items():
        speaker = LINES[no - 1][0]
        if speaker in TALKERS:
            raise SystemExit(f"行 {no} は {speaker} なのに react が付いている")
        for part in spec.split("+"):
            valid = MTN[speaker] if part.startswith("mtn") else EXP[speaker]
            if part not in valid:
                raise SystemExit(f"行 {no}（{speaker}）にない名前: {part}")


def main():
    check_react()
    with (HERE / "screens.tsv").open("w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(("no", "section", "speaker", "screen"))
        sec = ""
        for no, (speaker, _) in enumerate(LINES, 1):
            if no in STARTS:
                sec = STARTS[no]
            w.writerow((no, sec, speaker, SCREENS.get(no, "")))

    with (HERE / "direction.tsv").open("w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(("no", "style", "intonation", "speed", "gap", "motion", "react", "yomi", "kana", "sound"))
        for no in range(1, len(LINES) + 1):
            w.writerow((
                no, "", "", "", GAP.get(no, ""), MOTION.get(no, ""),
                REACT.get(no, ""), YOMI.get(no, ""), "", "",
            ))
    print(f"wrote screens.tsv and direction.tsv ({len(LINES)} lines)")


if __name__ == "__main__":
    main()
