"""第8弾の台本から、章（screens.tsv）と演出（direction.tsv）を生成する。

Live2D の表情・モーション名は characters.md および ep07/build_direction.py に準拠。
"""
import csv
from pathlib import Path

from build_script import parse

HERE = Path(__file__).parent
LINES, CHAPTERS = parse()
STARTS = dict(CHAPTERS)

SCREENS = {
    1: "タイトル",
    3: "制作担当の変遷（Claude / Codex → Gemini）",
    7: "Kandinsky ImageSR 2.0 GGUF",
    9: "Gemini に丸投げした会話",
    13: "GGUF の中身の違い（LLM vs Diffusion）",
    16: "今回 LLM の出番ゼロ",
    20: "Kandinsky ImageSR 2.0 の特徴",
    24: "1 ファイルで ×1 / ×2 / ×4（Q8_0・約 4GB）",
    26: "Creativity (0〜8) と自動タイリング",
    29: "専用フォルダと uv sync",
    35: "CUDA Out of Memory（VRAM の内訳）",
    41: "自動 CPU offload の仕組み",
    45: "実測タイム（読み込み 1.72 秒 / 推論 3.13 秒）",
    49: "テスト入力（背景写真を 256×256 に縮小）",
    51: "実測：256×256 → 1024×1024（×4 比較）",
    53: "400% 拡大比較（タスクバーとケーブル）",
    56: "Creativity 1 / 4 / 7 の違い",
    59: "Web デモ（FastAPI + 単一 HTML）",
    63: "3 つの比較モード（Split / Loupe / Hold）",
    69: "まとめ",
    75: "エンディング",
    77: "次回も見てね",
}

GAP = {
    5: 0.6,   # 「……それはまだ。」
    6: 0.15,  # 「遅っ！」
    11: 0.4,  # 「そしたら、バッサリ断られた。」
    12: 0.2,  # 「えっ！？」
    16: 0.5,  # 「……ちょっと待つのだ。」
    18: 0.2,  # 「ないがしろの極みなのだ！」
    34: 0.25, # 「どうなったのだ！？」
    35: 0.6,  # 「CUDA Out of Memory。落ちた。」
    46: 0.2,  # 「3 秒！？」
    50: 0.4,  # 「ひどいことをするのだ……。」
    52: 0.2,  # 「おおっ！？」
    54: 0.2,  # 「うわあああ！」
    75: 0.7,  # 「で、めたん先輩。」
    76: 0.6,  # 「……案外、ちゃんとやるわね。」
}

MOTION = {
    4: "jump",
    12: "shake",
    18: "jump",
    35: "shake",
    46: "jump",
    54: "jump",
    74: "jump",
}

YOMI = {
    67: "長押し=ながおし",
}

REACT = {
    # 1. はじめに
    1: "pose_microphone",
    2: "exp_1+mtnBody_think",
    3: "exp_wink",
    4: "exp_surprise+mtnFace_surprise",
    5: "exp_sad+mtnFace_sad",
    6: "exp_angry",
    7: "exp_laugh+mtnBody_point",
    8: "exp_laugh+mtnBody_laugh",
    # 2. GGUF なのに llama-server で動かない
    9: "exp_1",
    10: "exp_laugh",
    11: "exp_sad2",
    12: "exp_surprise2+mtnBody_tremble",
    13: "exp_1+mtnBody_point",
    14: "exp_surprise",
    15: "exp_1",
    16: "exp_surprise+mtnFace_surprise",
    17: "exp_laugh2",
    18: "exp_angry3+mtnBody_angry",
    19: "exp_wink",
    # 3. Kandinsky ImageSR 2.0 の特徴
    20: "exp_laugh+mtnBody_point",
    21: "pose_Jaw+mtnBody_think",
    22: "exp_1",
    23: "exp_surprise2",
    24: "exp_laugh+mtnBody_yes",
    25: "exp_smile",
    26: "exp_1+mtnBody_point",
    27: "exp_1+mtnBody_think",
    28: "exp_laugh",
    # 4. Python と uv で動かす、そして OOM
    29: "exp_1",
    30: "exp_sad",
    31: "exp_laugh+mtnBody_point",
    32: "exp_laugh+mtnBody_yes",
    33: "exp_1",
    34: "exp_surprise",
    35: "exp_sad3+mtnFace_sad",
    36: "exp_surprise2+mtnFace_surprise",
    37: "exp_sad2",
    38: "exp_surprise+mtnFace_surprise",
    39: "exp_sad",
    40: "exp_angry+mtnBody_no",
    # 5. 自動 CPU offload で 3 秒台に
    41: "exp_wink",
    42: "pose_Jaw+mtnBody_think",
    43: "exp_1+mtnBody_point",
    44: "exp_1+mtnBody_think",
    45: "exp_laugh2+mtnBody_laugh",
    46: "exp_surprise2+mtnBody_tremble",
    47: "exp_laugh+mtnBody_yes",
    48: "pose_peacesign",
    # 6. 実測：いつもの背景写真を ×4 で蘇らせる
    49: "exp_1+mtnBody_point",
    50: "exp_sad3",
    51: "exp_laugh+mtnBody_point",
    52: "exp_surprise2",
    53: "exp_wink",
    54: "exp_surprise+mtnFace_surprise",
    55: "exp_laugh2+mtnFace_laugh",
    56: "exp_1+mtnBody_point",
    57: "exp_laugh+mtnBody_laugh",
    58: "exp_1+mtnBody_yes",
    # 7. グイグイ動かせる Web デモを作った
    59: "exp_laugh+mtnBody_point",
    60: "exp_laugh",
    61: "exp_1",
    62: "pose_Jaw+mtnBody_think",
    63: "exp_1+mtnBody_point",
    64: "exp_laugh2+mtnBody_laugh",
    65: "exp_wink",
    66: "exp_laugh+mtnBody_yes",
    67: "exp_1",
    68: "exp_laugh",
    # 8. まとめ
    69: "exp_1+mtnBody_point",
    70: "pose_cross",
    71: "exp_laugh",
    72: "exp_laugh+mtnBody_yes",
    73: "exp_wink",
    74: "exp_laugh2+mtnBody_laugh",
    75: "pose_pointing",
    76: "exp_shy",
    77: "exp_smile+mtnBody_wave",
}

EXP = {
    "めたん": {
        "exp_laugh", "exp_laugh2", "exp_sad", "exp_sad2", "exp_sad3", "exp_sad4",
        "exp_angry", "exp_angry2", "exp_angry3", "exp_shy", "exp_shy2",
        "exp_surprise", "exp_wink", "exp_1", "exp_2", "exp_3", "exp_4",
        "exp_5", "exp_6", "pose_Middle", "pose_Waist", "pose_manju", "pose_microphone",
    },
    "ずんだもん": {
        "exp_smile", "exp_laugh", "exp_laugh2", "exp_sad", "exp_sad2", "exp_sad3",
        "exp_angry", "exp_angry2", "exp_angry3", "exp_shy", "exp_shy2",
        "exp_surprise", "exp_surprise2", "exp_sleep", "exp_01", "exp_02",
        "exp_03", "exp_04", "exp_05", "pose_Upper", "pose_cross", "pose_chop", "pose_Jaw",
    },
    "つむぎ": {
        "exp_1", "exp_2", "exp_3", "exp_4", "exp_angry", "exp_angry2",
        "exp_laugh", "exp_laugh2", "exp_laugh3", "exp_sad", "exp_sad2", "exp_sad3",
        "exp_shy", "exp_shy2", "exp_surprise", "exp_surprise2", "exp_wink",
        "pose_Middle", "pose_Middle2", "pose_Middle3",
        "pose_peacesign", "pose_peacesign2", "pose_peacesign3", "pose_pointing",
    },
}
EXTRA_MOTIONS = {"ずんだもん": {"mtnBody_wave"}, "つむぎ": {"mtnFace_angry", "mtnBody_peacesign"}}
MOTION_NAMES = {
    "mtnBody_angry", "mtnBody_laugh", "mtnBody_no", "mtnBody_point",
    "mtnBody_think", "mtnBody_tremble", "mtnBody_yes",
    "mtnFace_laugh", "mtnFace_sad", "mtnFace_shy", "mtnFace_surprise",
}


def check(no, speaker, react):
    if not react:
        return
    names = react.split("+")
    exps = [n for n in names if n in EXP[speaker]]
    motions = [n for n in names if n in MOTION_NAMES | EXTRA_MOTIONS.get(speaker, set())]
    assert len(exps) + len(motions) == len(names) and len(exps) <= 1 and len(motions) <= 1, (no, speaker, react)


def write(name, header, rows):
    with (HERE / name).open("w", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


assert set(SCREENS) <= set(range(1, len(LINES) + 1)) and 1 in SCREENS
for d in (GAP, MOTION, REACT, YOMI):
    assert set(d) <= set(range(1, len(LINES) + 1)), sorted(set(d) - set(range(1, len(LINES) + 1)))

section = ""
screens = []
for no, (speaker, text) in enumerate(LINES, 1):
    section = STARTS.get(no, section)
    screens.append((no, section, speaker, SCREENS.get(no, "")))
    check(no, speaker, REACT.get(no, ""))

write("screens.tsv", ("no", "section", "speaker", "screen"), screens)
write(
    "direction.tsv",
    ("no", "speaker", "style", "intonation", "speed", "gap", "motion", "react", "sound", "yomi", "kana", "memo"),
    (
        (no, speaker, "", "", "", GAP.get(no, ""), MOTION.get(no, ""), REACT.get(no, ""), "", YOMI.get(no, ""), "", "")
        for no, (speaker, text) in enumerate(LINES, 1)
    ),
)
print(f"wrote screens.tsv and direction.tsv ({len(LINES)} lines)")
