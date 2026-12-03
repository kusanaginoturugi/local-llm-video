#!/usr/bin/env python3
"""第9弾用の 5 モデル比較グラフ（slides/bench-chart.png）を生成する。"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "slides" / "bench-chart.png"
OUT.parent.mkdir(parents=True, exist_ok=True)

BOLD = "/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc"
BLACK = "/usr/share/fonts/noto-cjk/NotoSansCJK-Black.ttc"
REG = "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc"


def font(path, size):
    return ImageFont.truetype(path, size, index=0)


def main():
    W, H = 1200, 680
    img = Image.new("RGB", (W, H), (24, 28, 36))
    d = ImageDraw.Draw(img)

    d.text((50, 32), "5 モデル横並び比較（正解済み 61 問）", font=font(BLACK, 40), fill=(255, 255, 255))
    d.text((50, 88), "実効正解率（%）と 1 冊あたり API コスト目安", font=font(REG, 24), fill=(180, 195, 215))

    rows = [
        ("1位  Gemini Flash",      98.4, "約 2〜3 円",  (80, 220, 150)),
        ("2位  Claude Opus",       96.7, "約 125 円",   (110, 175, 255)),
        ("3位  Claude Haiku",      82.0, "約 5 円",     (180, 185, 200)),
        ("3位  Gemini Flash-Lite", 82.0, "約 0.5 円",   (180, 185, 200)),
        ("5位  Claude Sonnet",     77.0, "約 63 円",    (240, 115, 115)),
    ]

    bar_x = 390
    bar_max_w = 540
    y0 = 155
    step = 94

    # Grid lines
    for pct in (0, 25, 50, 75, 100):
        gx = bar_x + round(bar_max_w * pct / 100)
        d.line([(gx, y0 - 15), (gx, y0 + step * len(rows) - 25)], fill=(50, 58, 72), width=2)
        d.text((gx, y0 + step * len(rows) - 10), f"{pct}%", font=font(REG, 20), fill=(140, 155, 175), anchor="mt")

    for i, (name, pct, cost, color) in enumerate(rows):
        y = y0 + i * step
        # Label
        d.text((50, y + 26), name, font=font(BOLD, 28), fill=(245, 248, 255), anchor="lm")
        # Bar background
        d.rounded_rectangle((bar_x, y, bar_x + bar_max_w, y + 52), 10, fill=(38, 44, 56))
        # Bar fill
        bw = round(bar_max_w * pct / 100)
        d.rounded_rectangle((bar_x, y, bar_x + bw, y + 52), 10, fill=color)
        # Percentage inside bar
        d.text((bar_x + bw - 14, y + 26), f"{pct:.1f}%", font=font(BLACK, 26), fill=(18, 22, 28), anchor="rm")
        # Cost pill on right
        pill_x = bar_x + bar_max_w + 26
        pill_fill = (45, 95, 70) if i == 0 else ((85, 45, 45) if i == 1 else (48, 54, 68))
        d.rounded_rectangle((pill_x, y + 4, W - 40, y + 48), 10, fill=pill_fill)
        d.text(((pill_x + W - 40) // 2, y + 26), cost, font=font(BOLD, 24), fill=(255, 245, 200) if i == 0 else (235, 240, 248), anchor="mm")

    d.text((50, H - 36), "※ Sonnet は固有名詞 10 問を除くと 97.7%。Opus / Flash の誤り 1 問はインク汚れ箇所。", font=font(REG, 20), fill=(160, 175, 195))
    img.save(OUT)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
