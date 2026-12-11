#!/usr/bin/env python3
"""出場 6 体の絵文字アバターの試作（画像生成を使わない。characters.md）。

  python3 voice/asr_bench/avatars.py            # → voice/asr_bench/out/avatars.png（1920x1080）
  python3 voice/asr_bench/avatars.py --talk 1   # 話している子（0〜5）を変える

丸いバッジに Noto Color Emoji の絵文字、下に名札。話している子は大きくして光らせ、吹き出しを出す。
"""
import argparse
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
JP = "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc"   # video/render.py と同じ
JP_BOLD = "/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc"
EMOJI = "/usr/share/fonts/noto/NotoColorEmoji.ttf"           # 109px のビットマップだけを持つ
W, H = 1920, 1080
BG = (24, 26, 33)       # video/render.py の BG・PANEL・TEXT・MUTED
PANEL = (40, 43, 54)
TEXT = (236, 238, 244)
MUTED = (150, 156, 172)

# 色は、めたん（ピンク）・ずんだもん（緑）・つむぎと見分けがつくように選ぶ
CAST = [
    {"emoji": "🏮", "name": "ゲンさん", "role": "町内会長", "model": "Haas", "color": (226, 78, 64)},
    {"emoji": "🧮", "name": "帳簿係のおねえさん", "role": "昭和の帳簿係", "model": "Kanaria", "color": (246, 206, 60)},
    {"emoji": "🔰", "name": "ナノ", "role": "帰国子女の新人", "model": "Transcribe 2 Nano", "color": (74, 162, 232)},
    {"emoji": "🌹", "name": "ウィスパー", "role": "往年のスター", "model": "Whisper large-v3", "color": (156, 98, 214)},
    {"emoji": "🦜", "name": "インコ", "role": "早口のインコ", "model": "Parakeet ja", "color": (52, 196, 186)},
    {"emoji": "📿", "name": "小坊主", "role": "お寺育ち", "model": "Qwen3-ASR", "color": (206, 132, 64)},
]
LINES = [  # 吹き出しの試し（誤字ゼリフ）
    "大西さんとこのqb、それから根本ロンスリーナノ！",
    "……四十四万四千四百四十。全部、四なのだ。",
    "おめえ返上なのだ！",
    "試すのがウィスパーし言える愛……。",
    "だまサーバーにつっこむまえに！",
    "おふるって地蔵。屋台、仏像過ぎ。",
]


def font(path, size):
    return ImageFont.truetype(path, size, index=0)


def emoji(ch, size):
    """絵文字を 109px で描いてから size に縮める（Noto Color Emoji はビットマップなので、この大きさでしか描けない）。"""
    g = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(g).text((8, 8), ch, font=font(EMOJI, 109), embedded_color=True)
    g = g.crop(g.getbbox())
    s = size / max(g.size)
    return g.resize((round(g.width * s), round(g.height * s)), Image.LANCZOS)


def badge(c, d, talking):
    """丸いバッジ（直径 d）。話しているときは外側を光らせる。返すのは (画像, 光の余白)。"""
    pad = 40 if talking else 8
    img = Image.new("RGBA", (d + pad * 2, d + pad * 2), (0, 0, 0, 0))
    if talking:
        glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse((pad - 14, pad - 14, pad + d + 14, pad + d + 14), fill=c["color"] + (200,))
        img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(18)))
    dr = ImageDraw.Draw(img)
    dr.ellipse((pad, pad, pad + d, pad + d), fill=PANEL, outline=c["color"], width=10 if talking else 6)
    e = emoji(c["emoji"], int(d * 0.58))
    img.alpha_composite(e, (pad + (d - e.width) // 2, pad + (d - e.height) // 2))
    return img, pad


def nameplate(img, cx, y, c, talking):
    dr = ImageDraw.Draw(img)
    f1 = font(JP_BOLD, 34 if talking else 28)
    f2 = font(JP, 22)
    w = max(f1.getlength(c["name"]), f2.getlength(c["model"])) + 44
    x0 = cx - w / 2
    dr.rounded_rectangle((x0, y, x0 + w, y + 92), 16, fill=PANEL)
    dr.rounded_rectangle((x0, y, x0 + 10, y + 92), 5, fill=c["color"])
    dr.text((cx + 5, y + 30), c["name"], font=f1, fill=c["color"] if talking else TEXT, anchor="mm")
    dr.text((cx + 5, y + 70), c["model"], font=f2, fill=MUTED, anchor="mm")


def bubble(img, cx, top, c, text):
    """話している子の上に出す吹き出し。"""
    dr = ImageDraw.Draw(img)
    f = font(JP_BOLD, 48)
    w = f.getlength(text) + 80
    x0 = max(40, min(W - 40 - w, cx - w / 2))
    y1 = top - 30
    y0 = y1 - 110
    dr.rounded_rectangle((x0, y0, x0 + w, y1), 28, fill=(250, 250, 252), outline=c["color"], width=6)
    dr.polygon([(cx - 22, y1 - 3), (cx + 22, y1 - 3), (cx, y1 + 30)], fill=(250, 250, 252))
    dr.line([(cx - 22, y1), (cx, y1 + 30), (cx + 22, y1)], fill=c["color"], width=6)
    dr.text((x0 + w / 2, (y0 + y1) / 2), text, font=f, fill=(30, 32, 40), anchor="mm")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--talk", type=int, default=1, help="話している子（0〜5）")
    ap.add_argument("--out", default=os.path.join(OUT, "avatars.png"))
    args = ap.parse_args()

    img = Image.new("RGBA", (W, H), BG + (255,))
    dr = ImageDraw.Draw(img)
    dr.text((W / 2, 90), "音声認識ガチバトル・地獄耳はどいつだ", font=font(JP_BOLD, 60), fill=TEXT, anchor="mm")
    dr.text((W / 2, 160), "出場 6 体（試作）", font=font(JP, 30), fill=MUTED, anchor="mm")

    step = W / len(CAST)
    base_y = 640
    for i, c in enumerate(CAST):
        talking = i == args.talk
        d = 250 if talking else 190
        b, pad = badge(c, d, talking)
        cx = int(step * (i + 0.5))
        top = base_y - d - (40 if talking else 0)   # 話している子は少し跳ねる
        img.alpha_composite(b, (cx - b.width // 2, top - pad))
        nameplate(img, cx, base_y + 20, c, talking)
        dr.text((cx, base_y + 130), c["role"], font=font(JP, 24), fill=MUTED, anchor="mm")
        if talking:
            bubble(img, cx, top, c, LINES[i])

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    img.convert("RGB").save(args.out)
    print(args.out)


if __name__ == "__main__":
    main()
