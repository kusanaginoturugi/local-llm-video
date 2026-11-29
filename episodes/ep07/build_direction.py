"""第7弾（抜粋版）の台本から、章（screens.tsv）と演出（direction.tsv）を生成する。

見た目は Live2D（番外編と同じ。characters.md の「見た目」）。react には Live2D の表情・モーションの名前を書く。
読者のミオとユカ（HumanLM が演じた読者に VOICEVOX の声を当てたもの）は Live2D がないので react を付けない。
話しているあいだは画面に読者のカードを出す（slides.py）。
速さは空欄にして synth.py の既定を使う（ミオ 1.2、ユカ 1.4 は 2026-11-29 のオーディションで決めた）。
"""
import csv
from pathlib import Path

from build_script import parse

HERE = Path(__file__).parent
LINES, CHAPTERS = parse()
STARTS = dict(CHAPTERS)
READERS = {"ミオ", "ユカ"}

# 画面が変わる行。絵は slides.py の SLIDES で作る（名前はその目印）
SCREENS = {
    1: "タイトル", 4: "後半に SF 小説の話（軽い注意）", 10: "HumanLM（Hugging Face のページ）",
    12: "アシスタントと人間役", 15: "人物を渡すと、その人として返事", 19: "「できんの？」の押し問答",
    31: "三層の図（人間 → Claude → Gemini → HumanLM）", 37: "transformers ＋ bitsandbytes 4 ビット（6.3GB）",
    40: "run.py の先頭（uv のスクリプト形式）", 42: "試しのペルソナ", 47: "実録：週5出社への返事",
    51: "架空の読者会", 54: "『星を継ぐもの』（書名と著者）", 57: "ハントとダンチェッカー", 61: "読者は3人",
    64: "本文は出さない", 65: "3場面で試す（12回・3分）", 67: "見積もり（Claude 5〜10分／Gemini 3〜4分）",
    69: "嘘の完了通知", 72: "性格の書き分け", 75: "ボロ（センスマーケット、根拵、Star Born）", 80: "Gemini の修正",
    82: "入らない（20万字）", 85: "あらすじは Claude", 87: "続きを読みたい度（1〜5）", 89: "推移表：全部 4",
    91: "頼み方の例「SCORE: 4」", 96: "キャラを濃くした", 99: "飲み会", 100: "だんだん不機嫌（3、2、2）",
    102: "口癖", 104: "ダンチェッカーは「ウザい」", 106: "好きな登場人物「ジョージ・ハント」",
    109: "直すたびに振れる", 111: "黙って付けさせる", 112: "推移グラフ（章は番号だけ）",
    117: "心の中と口（4割）", 121: "読者の声：ミオとユカ", 126: "本音タイム",
    133: "7回やり直し（17:30〜23:00）", 135: "まとめ", 140: "humanlm-opinion（GitHub）",
    141: "完全版の案内", 142: "本気のお願い（未読なら完全版は見ないで）", 147: "それでは、また次回", 148: "次回も見てね",
}

# 行の前の間（秒）。ふだんは synth.py の 0.35 秒
GAP = {
    6: 0.6,              # 「……まだ読んでる」
    8: 0.5, 9: 0.15,     # 「代わりに、読者を作った」→ すかさず「は？」
    12: 0.4,             # 「何もしてくれない」
    22: 0.5, 24: 0.4, 28: 0.4, 29: 0.2, 30: 0.6,   # 「できる」の押し問答 → 「お任せするのだ」
    35: 0.8, 36: 0.2,    # 「……頼んだ」
    44: 0.5, 45: 0.8, 46: 0.15,   # 「この人、誰？」→「……作った人」
    50: 0.5,             # 「言いそうなのだ……」
    70: 0.15, 71: 0.3,   # 嘘の報告
    89: 0.8, 90: 0.3,    # 全部 4
    94: 0.4,
    107: 0.6, 108: 0.2,  # ジョージ・ハント
    110: 0.15, 112: 0.6,
    122: 0.6, 124: 0.5,  # 読者の声の前後
    129: 0.5, 131: 0.2, 132: 0.4,
    142: 0.8, 143: 0.6, 144: 0.4,   # 本気のお願い
    146: 0.8, 147: 0.6,  # 「前回の紙の本は？」→「……考えとく」
}

MOTION = {9: "shake", 36: "jump", 46: "jump", 66: "jump", 70: "jump", 89: "shake", 110: "jump", 112: "jump"}

# 表情（Live2D の「表情+モーション」。その行のあいだだけ）
REACT = {
    # 1. はじめに
    1: "pose_microphone", 2: "exp_surprise+mtnFace_surprise", 3: "exp_wink", 4: "exp_1",
    5: "pose_pointing", 6: "exp_sad+mtnFace_sad", 7: "pose_cross", 8: "exp_laugh+mtnBody_point", 9: "exp_surprise2",
    # 2. 人間を演じる AI
    10: "exp_1+mtnBody_point", 11: "exp_smile", 12: "exp_wink", 14: "exp_1+mtnBody_think",
    16: "exp_laugh", 17: "exp_1",
    # 3. できんの？
    18: "exp_1", 19: "exp_sad2", 21: "pose_Jaw+mtnBody_think", 22: "exp_laugh", 23: "exp_angry",
    24: "exp_laugh", 25: "pose_Jaw+mtnBody_think", 26: "exp_sad3", 28: "exp_laugh2+mtnFace_laugh",
    29: "exp_laugh", 30: "exp_sad2",
    # 4. Gemini がやったこと
    31: "exp_1+mtnBody_point", 32: "exp_surprise", 33: "exp_surprise2+mtnBody_tremble",
    34: "exp_angry+mtnBody_point", 35: "exp_shy2+mtnFace_shy", 36: "exp_angry3+mtnBody_angry",
    37: "exp_1", 38: "exp_laugh+mtnBody_yes", 39: "exp_surprise", 40: "exp_laugh2+mtnBody_laugh",
    41: "exp_laugh+mtnBody_laugh",
    # 5. 試しのペルソナ
    42: "exp_wink", 43: "exp_1", 44: "exp_surprise2+mtnFace_surprise", 45: "exp_shy+mtnFace_shy",
    46: "exp_surprise+mtnFace_surprise", 48: "exp_laugh", 49: "exp_1", 50: "exp_sad",
    # 6. 架空の読者会
    51: "exp_laugh+mtnBody_point", 52: "exp_1", 53: "exp_1+mtnBody_think", 54: "exp_1",
    55: "exp_surprise2+mtnBody_tremble", 56: "exp_laugh", 57: "exp_1+mtnBody_point", 58: "exp_angry",
    59: "exp_laugh", 60: "exp_laugh+mtnBody_yes", 61: "exp_1", 62: "exp_1+mtnBody_think", 63: "exp_wink",
    64: "exp_1",
    # 7. 3場面で試す
    65: "exp_laugh", 66: "exp_surprise+mtnFace_surprise", 67: "exp_1", 68: "pose_peacesign",
    69: "exp_sad3", 70: "exp_angry+mtnBody_point", 71: "exp_laugh2+mtnFace_laugh", 72: "exp_laugh",
    73: "exp_sad", 74: "exp_laugh+mtnBody_yes", 75: "exp_sad2", 76: "pose_cross", 77: "exp_sad3",
    78: "exp_sad4", 79: "exp_laugh2+mtnFace_laugh", 80: "exp_laugh+mtnBody_yes",
    # 8. 全部読ませたい
    81: "exp_1+mtnBody_point", 82: "exp_sad2+mtnBody_no", 84: "pose_Jaw+mtnBody_think",
    85: "exp_1", 86: "exp_angry2", 87: "exp_1",
    # 9. 全員 4 事件
    88: "exp_laugh", 89: "exp_surprise2+mtnBody_tremble", 90: "exp_surprise2", 91: "exp_sad3+mtnFace_sad",
    92: "exp_surprise", 93: "exp_1", 94: "exp_sad3", 95: "exp_sad",
    # 10. キャラを濃くする
    96: "exp_1+mtnBody_point", 97: "exp_angry", 98: "exp_angry+mtnBody_yes", 99: "exp_laugh",
    100: "exp_sad3+mtnFace_sad", 101: "exp_laugh2+mtnBody_laugh", 102: "exp_sad2", 103: "exp_sad2",
    104: "exp_1", 105: "exp_surprise+mtnBody_point", 106: "exp_sad4", 107: "exp_surprise2+mtnBody_tremble",
    108: "exp_angry+mtnBody_no",
    # 11. やっと動く
    109: "exp_sad3", 110: "exp_sad3", 111: "exp_1", 112: "exp_laugh+mtnBody_laugh", 113: "exp_1",
    114: "exp_laugh+mtnBody_yes", 115: "exp_laugh", 116: "exp_smile", 117: "exp_1",
    118: "pose_Jaw+mtnBody_think", 119: "exp_1", 120: "exp_1+mtnBody_point",
    121: "exp_laugh+mtnBody_point", 124: "exp_surprise", 125: "exp_angry+mtnBody_no",
    126: "exp_1", 127: "exp_wink", 128: "exp_1", 129: "pose_cross", 130: "exp_sad", 131: "exp_angry2+mtnFace_angry",
    132: "exp_sad2",
    133: "exp_sad3", 134: "exp_sad3",
    # 12. まとめ
    135: "exp_1", 136: "exp_laugh", 137: "exp_1+mtnBody_think", 138: "exp_wink", 139: "exp_laugh+mtnBody_laugh",
    140: "exp_laugh+mtnBody_point", 141: "exp_laugh", 142: "exp_sad", 143: "exp_surprise2",
    144: "exp_sad+mtnFace_sad", 145: "exp_wink", 146: "pose_pointing", 147: "exp_shy", 148: "exp_smile+mtnBody_wave",
}

# Live2D のモデルにある名前（characters.md の「見た目」と、sp01 の build_direction.py）。書き間違いをここで止める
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
EXTRA_MOTIONS = {"ずんだもん": {"mtnBody_wave"}, "つむぎ": {"mtnFace_angry", "mtnBody_peacesign"}}
MOTION_NAMES = {"mtnBody_angry", "mtnBody_laugh", "mtnBody_no", "mtnBody_point", "mtnBody_think", "mtnBody_tremble",
                "mtnBody_yes", "mtnFace_laugh", "mtnFace_sad", "mtnFace_shy", "mtnFace_surprise"}


def check(no, speaker, react):
    if speaker in READERS:
        assert not react, (no, speaker, "読者は Live2D がないので react を付けない")
        return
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
for d in (GAP, MOTION, REACT):
    assert set(d) <= set(range(1, len(LINES) + 1)), sorted(set(d) - set(range(1, len(LINES) + 1)))
section = ""
screens = []
for no, (speaker, text) in enumerate(LINES, 1):
    section = STARTS.get(no, section)
    screens.append((no, section, speaker, SCREENS.get(no, "")))
    check(no, speaker, REACT.get(no, ""))
write("screens.tsv", ("no", "section", "speaker", "screen"), screens)
write("direction.tsv",
      ("no", "speaker", "style", "intonation", "speed", "gap", "motion", "react", "sound", "yomi", "kana", "memo"),
      ((no, speaker, "", "", "", GAP.get(no, ""), MOTION.get(no, ""), REACT.get(no, ""), "", "", "",
        "読者（HumanLM）" if speaker in READERS else "")
       for no, (speaker, text) in enumerate(LINES, 1)))
