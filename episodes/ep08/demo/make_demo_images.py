#!/usr/bin/env python3
"""Generate real before/after comparison slides for ep08 using Kandinsky-ImageSR-2.0-GGUF."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, "/home/onoue/src/kandinsky-imagesr")
from upscale import load_pipeline, upscale_image

ROOT = Path("/home/onoue/src/local-llm-video")
EP = ROOT / "episodes" / "ep08"
DEMO = EP / "demo"
SLIDES = EP / "slides"
DEMO.mkdir(parents=True, exist_ok=True)
SLIDES.mkdir(parents=True, exist_ok=True)

FONT_PATH = "/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc"


def get_font(size: int):
    try:
        return ImageFont.truetype(FONT_PATH, size)
    except Exception:
        return ImageFont.load_default()


def make_compare_pair(
    left_img: Image.Image,
    right_img: Image.Image,
    title: str,
    left_label: str,
    right_label: str,
    out_path: Path,
):
    W, H = 1600, 900
    canvas = Image.new("RGB", (W, H), (14, 18, 26))
    d = ImageDraw.Draw(canvas)
    f_title = get_font(36)
    f_lbl = get_font(26)

    d.text((60, 34), title, fill=(235, 240, 248), font=f_title)

    box = 680
    gap = 60
    x0 = (W - (box * 2 + gap)) // 2
    y0 = 130

    l_res = left_img.resize((box, box), Image.Resampling.NEAREST)
    r_res = right_img.resize((box, box), Image.Resampling.LANCZOS)

    canvas.paste(l_res, (x0, y0))
    canvas.paste(r_res, (x0 + box + gap, y0))

    d.rectangle([x0 - 2, y0 - 2, x0 + box + 2, y0 + box + 2], outline=(255, 209, 102), width=3)
    d.rectangle(
        [x0 + box + gap - 2, y0 - 2, x0 + box * 2 + gap + 2, y0 + box + 2],
        outline=(56, 217, 169),
        width=3,
    )

    # Labels
    d.rectangle([x0, y0, x0 + 380, y0 + 46], fill=(11, 14, 20))
    d.text((x0 + 14, y0 + 7), left_label, fill=(255, 209, 102), font=f_lbl)

    rx = x0 + box + gap
    d.rectangle([rx, y0, rx + 460, y0 + 46], fill=(11, 14, 20))
    d.text((rx + 14, y0 + 7), right_label, fill=(56, 217, 169), font=f_lbl)

    canvas.save(out_path)


def make_creativity_trio(imgs: list[tuple[str, Image.Image]], out_path: Path):
    W, H = 1600, 900
    canvas = Image.new("RGB", (W, H), (14, 18, 26))
    d = ImageDraw.Draw(canvas)
    f_title = get_font(36)
    f_lbl = get_font(26)

    d.text((60, 34), "Creativity の違い（×4 出力の中央を拡大）", fill=(235, 240, 248), font=f_title)

    box = 470
    gap = 35
    x0 = (W - (box * 3 + gap * 2)) // 2
    y0 = 175

    for idx, (label, im) in enumerate(imgs):
        x = x0 + idx * (box + gap)
        crop = im.crop((320, 420, 704, 804)).resize((box, box), Image.Resampling.LANCZOS)
        canvas.paste(crop, (x, y0))
        d.rectangle([x - 2, y0 - 2, x + box + 2, y0 + box + 2], outline=(91, 156, 255), width=3)
        d.rectangle([x, y0, x + 280, y0 + 44], fill=(11, 14, 20))
        d.text((x + 12, y0 + 6), label, fill=(230, 238, 250), font=f_lbl)

    canvas.save(out_path)


def main():
    src_full = Image.open(ROOT / "assets" / "bg" / "rgb_desk.jpg").convert("RGB")
    # Crop 1024x1024 region covering monitor and keyboard
    cx, cy = src_full.width // 2, int(src_full.height * 0.58)
    crop_gt = src_full.crop((cx - 512, cy - 512, cx + 512, cy + 512))
    input_256 = crop_gt.resize((256, 256), Image.Resampling.BICUBIC)
    input_256.save(DEMO / "input_256.png")

    t0 = time.perf_counter()
    pipe = load_pipeline("cuda")
    load_sec = round(time.perf_counter() - t0, 2)

    bench = {"load_seconds": load_sec, "runs": {}}
    outputs = {}
    for c in (4, 1, 7):
        t1 = time.perf_counter()
        out = upscale_image(pipe, input_256, scale=4, creativity=c)
        sec = round(time.perf_counter() - t1, 2)
        out.save(DEMO / f"output_x4_c{c}.png")
        outputs[c] = out
        bench["runs"][f"x4_c{c}"] = {
            "in": [256, 256],
            "out": list(out.size),
            "seconds": sec,
        }
        print(f"x4 c={c}: {sec}s -> {out.size}")

    (DEMO / "bench.json").write_text(json.dumps(bench, indent=2, ensure_ascii=False))

    # 1. Whole comparison
    make_compare_pair(
        input_256,
        outputs[4],
        "実測：256×256 → 1024×1024（×4 / Creativity 4）",
        "BEFORE: 256×256",
        "AFTER: 1024×1024 (ImageSR 2.0)",
        SLIDES / "compare-x4.png",
    )

    # 2. 400% zoom crop comparison (taskbar / cable detail)
    b_crop = input_256.crop((80, 105, 176, 201))  # 96x96
    a_crop = outputs[4].crop((320, 420, 704, 804))  # 384x384
    make_compare_pair(
        b_crop,
        a_crop,
        "ディテール拡大比較（タスクバーとケーブル付近を 400% クロップ）",
        "BEFORE (256px 拡大)",
        "AFTER (×4 超解像)",
        SLIDES / "compare-zoom.png",
    )

    # 3. Creativity comparison
    make_creativity_trio(
        [
            ("Creativity 1（忠実）", outputs[1]),
            ("Creativity 4（標準）", outputs[4]),
            ("Creativity 7（描き込み強）", outputs[7]),
        ],
        SLIDES / "compare-creativity.png",
    )
    print("Saved slides successfully:", bench)


if __name__ == "__main__":
    main()
