"""第7弾の推移のグラフを slides/ に描く。

  uv run --no-project --with matplotlib python episodes/ep07/demo/charts.py

数字は ~/src/humanlm-opinion/bookclub_hoshi_full_v1.md・_v3.md・_v7.md の見出しから取った「続きを読みたい度」（git には入れていない）。
v1・v3 は口で言った数字、v7 は黙って付けさせた点数の確率から出した期待値。
章の名前は伏せて番号（1〜26。1 がプロローグ、26 がエピローグ）だけにする（ネタバレ対策）。
"""
from pathlib import Path

import matplotlib
from matplotlib import font_manager

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "slides"
FONT = "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()

BG = "#282b36"     # render.py の PANEL (40, 43, 54)
TEXT = "#eceef4"
MUTED = "#969cac"
# 読者の色（ミオとユカは render.py の字幕の色に合わせる）
READERS = [("ケンジ（SF オタク）", "#78c88c"), ("ミオ（院生）", "#64aae6"), ("ユカ（苦手な人）", "#e67878")]

V1 = [
    [4] * 15 + [5, 5, 4, 4, 4, 5, 4, 4, 5, 4, 4],
    [4] * 26,
    [4] * 26,
]
V3 = [
    [5, 5, 4, 5, 5, 4, 3, 4, 3, 4, 3, 4, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 4, 5, 4, 3],
    [5, 4, 3, 3, 3, 3, 3, 2, 3, 2, 3, 3, 2, 3, 2, 2, 2, 2, 2, 2, 3, 3, 2, 3, 2, 2],
    [5, 4, 3, 4, 4, 4, 3, 4, 3, 4, 3, 4, 3, 2, 2, 2, 3, 2, 3, 3, 4, 3, 4, 4, 3, 2],
]
V7 = [
    [4.01, 4.0, 4.0, 4.0, 4.0, 4.0, 4.0, 4.15, 4.0, 4.0, 4.0, 4.0, 4.78, 4.27, 4.01, 4.0, 4.0, 4.99, 4.0, 4.0,
     5.0, 4.0, 5.0, 5.0, 5.0, 4.0],
    [4.0, 4.0, 4.0, 2.08, 3.0, 4.01, 4.0, 4.0, 5.0, 4.0, 4.85, 4.0, 4.0, 4.0, 4.0, 5.0, 4.0, 5.0, 3.0, 5.0,
     4.94, 4.0, 4.1, 5.0, 4.0, 3.0],
    [4.01, 4.27, 2.15, 4.06, 3.0, 4.0, 4.0, 4.0, 4.0, 4.0, 4.0, 4.0, 4.0, 2.0, 3.0, 4.0, 5.0, 3.0, 4.0, 4.0,
     4.0, 4.0, 4.0, 5.0, 5.0, 4.0],
]
CHAPTERS = list(range(1, 27))


def figure():
    """下の 4 分の 1 は空けておく（動画では Live2D のめたんとずんだもんが画面の下の角にかぶる）。"""
    fig = plt.figure(figsize=(17.6, 7.48), dpi=100, facecolor=BG)   # SLIDE_BOX（1760×748）
    return fig


def grid(name, title, data):
    """3 人 × 26 章の表。数字を升目に書く（全部 4 が一目で分かるように）。"""
    fig = figure()
    ax = fig.add_axes([0.17, 0.34, 0.81, 0.5], facecolor=BG)
    for r, (who, color) in enumerate(READERS):
        for c, v in enumerate(data[r]):
            hot = v != 4
            ax.add_patch(plt.Rectangle((c, 2 - r), 0.92, 0.88, color=color if hot else "#3a3e4c"))
            ax.text(c + 0.46, 2 - r + 0.44, f"{v:g}", ha="center", va="center", fontsize=22,
                    color=BG if hot else TEXT)
        ax.text(-0.3, 2 - r + 0.44, who, ha="right", va="center", fontsize=20, color=color)
    ax.set_xlim(0, 26)
    ax.set_ylim(0, 3)
    ax.axis("off")
    for c in CHAPTERS:
        ax.text(c - 0.54, -0.2, str(c), ha="center", va="center", fontsize=13, color=MUTED)
    fig.text(0.5, 0.9, title, ha="center", fontsize=30, color=TEXT)
    fig.savefig(OUT / name, facecolor=BG)
    plt.close(fig)


def lines(name, title, data, note="", readers=READERS):
    fig = figure()
    ax = fig.add_axes([0.06, 0.36, 0.7, 0.48], facecolor=BG)
    for (who, color), ys in zip(readers, data):
        ax.plot(CHAPTERS, ys, color=color, linewidth=4, marker="o", markersize=8, label=who)
    ax.set_xlim(0.5, 26.5)
    ax.set_ylim(0.8, 5.4)
    ax.set_xticks(CHAPTERS)
    ax.set_yticks([1, 2, 3, 4, 5])
    ax.tick_params(colors=MUTED, labelsize=15)
    ax.grid(axis="y", color="#3a3e4c")
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_xlabel("章（番号だけ）", color=MUTED, fontsize=16)
    leg = ax.legend(loc="upper left", bbox_to_anchor=(1.02, 1.0), frameon=False, fontsize=20)
    for t, (_, color) in zip(leg.get_texts(), readers):
        t.set_color(color)
    if note:
        fig.text(0.785, 0.55, note, fontsize=17, color=MUTED, va="top", linespacing=1.6)
    fig.text(0.5, 0.9, title, ha="center", fontsize=30, color=TEXT)
    fig.savefig(OUT / name, facecolor=BG)
    plt.close(fig)


OUT.mkdir(exist_ok=True)
grid("v1-all4.png", "続きを読みたい度（1 回目）", V1)
lines("v3-grumpy.png", "キャラを濃くして、飲み会にしたら", V3, "前の人の愚痴を聞いて、\nだんだん不機嫌に")
# v7 では、ケンジは SF オタクから計測機器の技術者に設定を変えている
lines("v7-final.png", "黙って付けさせた点数（確率から出した平均）", V7,
      readers=[("ケンジ（技術者）", READERS[0][1])] + READERS[1:])
print("ok:", ", ".join(p.name for p in sorted(OUT.glob("v*.png"))))
