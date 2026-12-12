"""第13弾の画面に出す画像を作る（episodes/ep13/slides/）。

使い方: python3 make_slides.py   （demo/ で。issun/ と doc/ の OCR の結果が要る。notes.md の「作り直す手順」）

- issun-spread.jpg   『一寸法師』の見開き（第5弾と同じ 40 コマ）
- issun-15.png       ページ番号の「15」と、Stockmark の「第百五章」
- issun-line.png     1 行の切り出しと、2 つの OCR の読み（旧字の 氣 と、ぱ）
- doc-p181.png       白書 181 ページ（図表Ⅱ-2-5-1 は二次利用の対象外のリストに入っていない）
- doc-p181-blocks.png  同じページに、Stockmark が返したブロックの枠と種類を描いたもの
"""
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
OUT = HERE.parent / "slides"
JP = "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc"
JP_BOLD = "/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc"
BG = (24, 26, 33)
TEXT = (236, 238, 244)
MUTED = (150, 156, 172)
HL = (255, 214, 102)
RED = (255, 110, 100)
W, H = 1760, 748   # render.py の SLIDE_BOX と同じ大きさ


def font(path, size):
    return ImageFont.truetype(path, size)


def fit(im, w, h):
    r = min(w / im.width, h / im.height)
    return im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)


def spread():
    im = Image.open(HERE.parent.parent / "ep05" / "demo" / "ndl" / "raw" / "040.jpg").convert("RGB")
    fit(im, 1920, 1080).save(OUT / "issun-spread.jpg", quality=90)


def page15():
    page = Image.open(HERE / "issun" / "pages" / "p012-2.jpg").convert("RGB")
    crop = page.crop((300, 420, 2340, 760))          # 柱の「一寸法師」とノンブルの「15」
    img = Image.new("RGB", (W, H), BG)
    c = fit(crop, W - 80, 330)
    img.paste(c, ((W - c.width) // 2, 40))
    d = ImageDraw.Draw(img)
    # 原本の「15」を囲む（切り出しの中の位置から計算）
    sx = c.width / crop.width
    x0 = (W - c.width) // 2
    d.rounded_rectangle((x0 + 1840 * sx, 40 + 140 * sx, x0 + 1990 * sx, 40 + 260 * sx), 10, outline=HL, width=5)
    d.text((W // 2, 450), "原本：ページ番号の「15」", font=font(JP_BOLD, 52), fill=TEXT, anchor="mm")
    d.text((W // 2, 560), "Stockmark-OCR：「第百五章」", font=font(JP_BOLD, 64), fill=RED, anchor="mm")
    d.text((W // 2, 660), "（そのページの本文の前に、見出しとして書いた）", font=font(JP, 36), fill=MUTED, anchor="mm")
    img.save(OUT / "issun-15.png")


def line():
    """キャラ（左下・右下）と字幕にかからないよう、文字は上の帯に、切り出しは右寄りの中央に置く。"""
    page = Image.open(HERE / "issun" / "pages" / "p012-2.jpg").convert("RGB")
    strip = fit(page.crop((2110, 700, 2215, 2000)), 200, 520)   # 1 行目の上半分（縦書き）
    img = Image.new("RGB", (W, H), BG)
    img.paste(strip, (1250, 10))
    d = ImageDraw.Draw(img)
    f, fb = font(JP, 44), font(JP_BOLD, 34)
    rows = [
        ("NDLOCR-Lite 2.0", [("振返つて、『バア』といひ相な", TEXT), ("氣", HL), ("がした。だが、何か妙な力が彼を引つ", TEXT), ("ぱ", HL), ("つて", TEXT)]),
        ("Stockmark-OCR", [("振返つて『バア』といひ相な", TEXT), ("気", RED), ("がした。だが、何か妙な力が彼を引つ", TEXT), ("ば", RED), ("つて", TEXT)]),
    ]
    d.text((40, 10), "原本は旧字の「氣」と、半濁点の「ぱ」", font=font(JP_BOLD, 40), fill=MUTED)
    y = 90
    for name, segs in rows:
        d.text((40, y), name, font=fb, fill=MUTED)
        y += 50
        x = 40
        for i, (t, c) in enumerate(segs):
            if i == 2:      # 「がした。」で折り返す
                d.text((x, y), "がした。", font=f, fill=TEXT)
                x, y = 40, y + 60
                t = t[len("がした。"):]
            d.text((x, y), t, font=f, fill=c)
            x += f.getlength(t)
        y += 90
    img.save(OUT / "issun-line.png")


COLORS = {"title": (230, 38, 31), "text": (10, 92, 255), "figure": (0, 160, 90),
          "page_header": (255, 140, 0), "page_footer": (255, 140, 0), "page_number": (255, 140, 0),
          "caption": (160, 80, 200), "table": (160, 80, 200)}


def doc():
    """白書 181 ページの上半分（段落・図の上・横の縦書きの飾りが入る）を、横長に切って大きく見せる。"""
    page = Image.open(HERE / "doc" / "pages" / "n2250000-5.png").convert("RGB")
    blocks = json.loads((HERE / "doc" / "stockmark" / "p0005.json").read_text())["page"]
    im = page.copy()
    d = ImageDraw.Draw(im)
    f = font(JP_BOLD, 44)
    seen = set()
    for b in sorted(blocks, key=lambda b: b.get("order", 0)):
        key = tuple(b["bbox"])
        if key in seen:      # 同じブロックを 2 回書いたところ（notes.md）は 1 回だけ描く
            continue
        seen.add(key)
        x0, y0, x1, y1 = (v / 1000 * s for v, s in zip(b["bbox"], (im.width, im.height, im.width, im.height)))
        c = COLORS.get(b["class"], MUTED)
        d.rectangle((x0, y0, x1, y1), outline=c, width=8)
        label = b["class"]
        tw = f.getlength(label)
        d.rectangle((x0, y0 - 52, x0 + tw + 16, y0), fill=c)
        d.text((x0 + 8, y0 - 54), label, font=f, fill=(255, 255, 255))
    box = (int(page.width * 0.05), int(page.height * 0.04), page.width, int(page.height * 0.50))
    page.crop(box).save(OUT / "doc-p181.png")
    im.crop(box).save(OUT / "doc-p181-blocks.png")


def main():
    OUT.mkdir(exist_ok=True)
    spread()
    page15()
    line()
    doc()
    print("wrote", sorted(p.name for p in OUT.iterdir()))


if __name__ == "__main__":
    main()
