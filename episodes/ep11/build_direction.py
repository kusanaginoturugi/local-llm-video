"""第11弾の台本から、章（screens.tsv）と演出（direction.tsv）を生成する。"""
import csv
from pathlib import Path

from build_script import parse

HERE = Path(__file__).parent
LINES, CHAPTERS = parse()
STARTS = dict(CHAPTERS)

SCREENS = {
    1: "タイトル",
    3: "今回の主役：英語字幕を手元の LLM で",
    7: "この動画のファイル（台本・演出・画面）",
    8: "組み立ての流れ",
    10: "だれが何をしているか",
    12: "手元の LLM の係（読みの確認は見送り、隠れた文字探しは採用）",
    16: "PLaMo 3 Translate 0.8B で 92 行を 4 秒",
    18: "訳すときに一緒に渡すもの",
    19: "Claude が全行見て 71 行直した（意味が変わったのは 15 行）",
    22: "料金の行（7 行目）の PLaMo の訳",
    24: "Cloud's AI",
    26: "制作者のツッコミ",
    29: "案 1：3 モデルで訳して、割れた行だけ見る",
    32: "割れた順に見たときに拾えた数",
    34: "I estimated と it estimated",
    37: "意味が変わった訳：PLaMo 15 行、Hy-MT3 9 行",
    39: "料金の行を 3 モデルがどう訳したか",
    42: "no da 事件",
    46: "訳は Hy-MT3-7B",
    48: "案 2：見直しを Gemini 4 Hydrogen に",
    50: "見直しで拾えた行（Hydrogen low / medium、Sonnet）",
    53: "役割分担",
    56: "ずんだもんの英語",
    59: "YouTube Studio の「言語」（自動翻訳・自動吹き替えが公開済み）",
    62: "YouTube の自動吹き替え",
    67: "YouTube の自動翻訳とも比べる",
    69: "ゆるゆる → very relaxed",
    72: "料金の行（YouTube の訳）",
    74: "まとめ",
    75: "字幕の設定で English",
    81: "エンディング",
    82: "次回も見てね",
}

GAP = {
    19: 0.3,  # 「で、Claude が全行を……」
    26: 0.4,  # 「そしたら、制作者に言われたの。」
    39: 0.4,  # 「Hydrogen が抜けた。」
    42: 0.3,  # 「ちなみに Hy-MT3 は……」
    56: 0.4,  # 「Hello everyone. ……」
    57: 0.6,  # 「……エヴェリョオネ？」
    60: 0.5,  # 「……そうなのよ。」
    62: 0.4,  # YouTube の吹き替え
    63: 0.8,  # 「……だれなのだ、この人。」
    65: 0.3,  # 「声まで、ないがしろに……」
    69: 0.3,  # 「傑作はこれ。」
    71: 0.1,  # 「ゆるかったのは、キャップ！」
    77: 0.5,  # 「……ねえ、めたん。」
    82: 0.3,  # 「Please watch the next one too!」
    83: 0.5,  # 「最後まで英語なんだ。」
}

MOTION = {
    20: "jump",
    23: "shake",
    33: "shake",
    54: "jump",
    56: "jump",
    63: "shake",
    71: "shake",
    82: "jump",
}

YOMI = {
    16: "92 行=きゅうじゅうにぎょう",
    18: "3 行=さんぎょう",
    19: "71 行=ななじゅういちぎょう",
    21: "15 行=じゅうごぎょう",
    24: "Cloud's=クラウズ",
    30: "同じ 92 行=おなじきゅうじゅうにぎょう",
    32: "41 行=よんじゅういちぎょう;15 行=じゅうごぎょう;12 行=じゅうにぎょう",
    37: "92 行=きゅうじゅうにぎょう;9 行=きゅうぎょう;15 行=じゅうごぎょう",
    42: "You're a liar, no da.=ユーアー ア ライアー、ノー ダ",
    48: "直した訳=なおしたやく",
    46: "92 行=きゅうじゅうにぎょう",
    47: "9 行=きゅうぎょう",
    50: "7 行=ななぎょう;6 行=ろくぎょう;2 行=にぎょう",
    52: "十数行=じゅうすうぎょう",
    67: "12 行=じゅうにぎょう",
    68: "9 行=きゅうぎょう",
}

# 62 行目は声の代わりに、YouTube が付けた第10弾の英語の吹き替え（92 行目「次回も見てほしいのだ！」）を鳴らす。
# out/ はリポジトリに入れないので、notes.md の yt-dlp のコマンドで取ってから合成する。
# 吹き替えは声より 7 dB ほど大きくてうるさかった（制作者）ので、-25 LUFS に下げた dub_92_quiet.wav を使う（notes.md）。
SOUND = {
    62: "out/dub/dub_92_quiet.wav",
}

REACT = {
    # 1. はじめに
    1: "pose_microphone",
    2: "pose_Upper",
    3: "exp_laugh+mtnBody_yes",
    4: "exp_1",
    5: "exp_1+mtnBody_point",
    # 2. この動画の作り方
    6: "exp_1",
    7: "exp_1+mtnBody_point",
    8: "exp_laugh",
    9: "pose_Jaw+mtnBody_think",
    10: "exp_1",
    11: "exp_laugh2",
    12: "exp_sad2",
    13: "exp_laugh+mtnBody_point",
    14: "exp_laugh",
    15: "exp_wink",
    # 3. 1 回目：PLaMo で 4 秒
    16: "exp_1+mtnBody_point",
    17: "exp_surprise",
    18: "exp_1",
    19: "exp_sad2",
    20: "exp_surprise+mtnFace_surprise",
    21: "exp_1",
    22: "exp_sad3+mtnFace_sad",
    23: "exp_surprise2",
    24: "exp_sad2",
    25: "pose_Jaw+mtnBody_think",
    # 4. それじゃ意味がない
    26: "exp_sad4+mtnFace_sad",
    27: "pose_pointing",
    28: "exp_sad3",
    29: "exp_1+mtnBody_think",
    # 5. 割れた行だけ見る
    30: "exp_1+mtnBody_point",
    31: "exp_1",
    32: "exp_sad2",
    33: "exp_sad2",
    34: "exp_1+mtnBody_point",
    35: "exp_angry",
    36: "exp_laugh+mtnBody_point",
    # 6. PLaMo と Hy-MT3
    37: "exp_laugh+mtnBody_yes",
    38: "pose_Jaw+mtnBody_think",
    39: "exp_sad",
    40: "exp_laugh3",
    41: "exp_1",
    42: "exp_laugh2",
    43: "exp_surprise",
    44: "exp_laugh",
    45: "exp_laugh2",
    46: "exp_laugh+mtnBody_point",
    # 7. 見直しは軽いクラウドに
    47: "exp_1",
    48: "exp_1+mtnBody_point",
    49: "pose_cross",
    50: "exp_laugh2+mtnBody_laugh",
    51: "exp_surprise2",
    52: "exp_wink",
    53: "exp_laugh+mtnBody_yes",
    # 8. この動画の英語字幕も
    54: "exp_laugh2+mtnBody_laugh",
    55: "pose_Upper",
    56: "exp_laugh+mtnBody_wave",
    57: "exp_2",
    58: "exp_laugh2",
    # 9. YouTube がもう訳していた
    59: "pose_pointing",
    60: "exp_sad2+mtnFace_sad",
    61: "exp_laugh3",
    62: "exp_surprise",
    63: "exp_surprise2+mtnBody_tremble",
    64: "exp_1",
    65: "zunmon_3017",
    66: "exp_1",
    67: "exp_1+mtnBody_point",
    68: "exp_1",
    69: "exp_laugh+mtnBody_point",
    70: "exp_laugh3",
    71: "exp_angry+mtnBody_angry",
    72: "exp_1",
    73: "exp_laugh",
    # 10. まとめ
    74: "exp_1+mtnBody_point",
    75: "exp_laugh+mtnBody_point",
    76: "pose_peacesign",
    77: "exp_laugh",
    78: "exp_laugh2+mtnBody_laugh",
    79: "exp_sad3",
    80: "exp_laugh2",
    81: "exp_laugh",
    82: "exp_laugh+mtnBody_wave",
    83: "exp_laugh3",
}


def main():
    assert len(LINES) == 83, f"expected 83 lines, got {len(LINES)}"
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
                SOUND.get(i, ""), YOMI.get(i, ""), "", "",
            ))
    print(f"wrote screens.tsv and direction.tsv ({len(LINES)} lines)")


if __name__ == "__main__":
    main()
