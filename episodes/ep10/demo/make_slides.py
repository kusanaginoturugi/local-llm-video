"""第10弾のスライド用の画像を作る。

素材は pole_cap リポジトリ（https://github.com/kusanaginoturugi/pole_cap）の写真・設計・ベンチの記録。
写真は位置情報を落として切り抜き済みのもの（pole_cap の docs/）を使う。

  python3 episodes/ep10/demo/make_slides.py   # episodes/ep10/slides/*.png を書き出す
  POLE_CAP=~/src/pole_cap で素材の場所を変えられる。OpenSCAD が要る（レンダリングと断面）。
"""
import csv
import os
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "slides"
POLE = Path(os.environ.get("POLE_CAP", "~/src/pole_cap")).expanduser()
DOCS = POLE / "docs"

# render.py の配色とスライドの枠（SLIDE_BOX の大きさ）に合わせる
W, H = 1760, 748
BG = (24, 26, 33)
PANEL = (40, 43, 54)
TEXT = (236, 238, 244)
MUTED = (150, 156, 172)
HL = (255, 214, 102)
BLUE = (96, 160, 255)
BOLD = "/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc"
REG = "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc"


def font(path, size):
    return ImageFont.truetype(path, size)


def canvas(head=None):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    if head:
        d.text((40, 28), head, font=font(BOLD, 48), fill=TEXT)
    return im, d


def fit(im, w, h):
    """縦横比を保って w×h に収める。"""
    im = im.convert("RGB")
    r = min(w / im.width, h / im.height)
    return im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)


def panel(im, d, src, box, caption=None):
    """box（x0, y0, x1, y1）の中に画像を置き、下に説明を書く。"""
    x0, y0, x1, y1 = box
    ch = 56 if caption else 0
    pic = fit(Image.open(src) if not isinstance(src, Image.Image) else src, x1 - x0, y1 - y0 - ch)
    px = x0 + (x1 - x0 - pic.width) // 2
    im.paste(pic, (px, y0))
    if caption:
        d.text(((x0 + x1) // 2, y0 + pic.height + 14), caption, font=font(REG, 30), fill=MUTED, anchor="mt")


def arrow(d, x, y, label=None):
    d.polygon([(x, y - 26), (x + 44, y), (x, y + 26)], fill=HL)
    if label:
        d.text((x + 22, y + 44), label, font=font(BOLD, 26), fill=HL, anchor="mt")


def openscad(args, scad, out):
    subprocess.run(["openscad", "-q", "-o", str(out), *args, str(scad)], check=True)


def render_model(tmp):
    """完成形（pole_cap.scad）の斜め上からの絵と、中心で切った断面。"""
    scad = POLE / "pole_cap.scad"
    iso = tmp / "iso.png"
    openscad(["--imgsize=1200,1200", "--camera=0,0,0,55,0,25,0", "--viewall", "--autocenter",
              "--colorscheme=Tomorrow Night"], scad, iso)
    stl = tmp / "cap.stl"
    openscad([], scad, stl)
    sec = tmp / "sec.scad"
    sec.write_text(f'color("SteelBlue") projection(cut = true) rotate([-90, 0, 0]) import("{stl}");\n')
    secpng = tmp / "sec.png"
    openscad(["--imgsize=1200,1200", "--projection=o", "--camera=0,0,0,0,0,0,100", "--viewall", "--autocenter",
              "--colorscheme=Tomorrow Night"], sec, secpng)
    return iso, secpng


def slide_broken():
    im, d = canvas("割れてボロボロになったキャップ")
    names = ["broken_inside.jpg", "broken_side.jpg", "broken_bottom.jpg"]
    caps = ["内側", "横（壁が大きく欠けている）", "底"]
    w = (W - 80) // 3
    for i, (n, c) in enumerate(zip(names, caps)):
        x = 40 + i * w
        panel(im, d, DOCS / n, (x + 10, 110, x + w - 10, H - 20), c)
    im.save(OUT / "broken.png")


def slide_sketch():
    im, d = canvas()
    panel(im, d, DOCS / "sketch.jpg", (40, 20, 560, H - 20))
    d.text((640, 60), "封筒の裏に描いた見取り図", font=font(BOLD, 52), fill=TEXT)
    rows = [("内径", "35"), ("壁の厚さ", "1.3"), ("高さ", "30"), ("底の厚さ", "3"),
            ("いちばん太いところ", "37.6"), ("底の面取り・張り出し", "高さ 2・1.4")]
    y = 180
    for k, v in rows:
        d.text((660, y), k, font=font(REG, 40), fill=MUTED)
        d.text((1180, y), v, font=font(BOLD, 44), fill=TEXT)
        y += 80
    d.text((660, y + 10), "単位は mm", font=font(REG, 30), fill=MUTED)
    im.save(OUT / "sketch.png")


def slide_design(iso):
    im, d = canvas("写真と見取り図から、AI が OpenSCAD で形を起こす")
    y0, y1 = 130, H - 30
    thumbs = ["broken_inside.jpg", "broken_side.jpg", "broken_bottom.jpg"]
    th = (y1 - y0 - 40) // 3
    for i, n in enumerate(thumbs):
        panel(im, d, DOCS / n, (40, y0 + i * (th + 20), 40 + th, y0 + i * (th + 20) + th))
    panel(im, d, DOCS / "sketch.jpg", (40 + th + 30, y0, 40 + th + 30 + 330, y1), "見取り図")
    ax = 40 + th + 30 + 360
    arrow(d, ax, (y0 + y1) // 2, None)
    bx0, bx1 = ax + 80, ax + 520
    d.rounded_rectangle((bx0, 300, bx1, 480), 24, fill=PANEL)
    d.text(((bx0 + bx1) // 2, 350), "Claude", font=font(BOLD, 56), fill=TEXT, anchor="mm")
    d.text(((bx0 + bx1) // 2, 425), "（クラウドの AI）", font=font(REG, 34), fill=MUTED, anchor="mm")
    arrow(d, bx1 + 30, (y0 + y1) // 2, None)
    panel(im, d, iso, (bx1 + 100, y0, W - 30, y1), "OpenSCAD のモデル")
    im.save(OUT / "design.png")


def slide_model(iso, sec):
    im, d = canvas("OpenSCAD で起こした形（寸法を数字で書く）")
    half = (W - 120) // 2
    panel(im, d, iso, (40, 120, 40 + half, H - 20), "斜め上から")
    panel(im, d, sec, (80 + half, 120, W - 40, H - 20), "真ん中で切った断面（壁と底の厚さ）")
    im.save(OUT / "model.png")


def slide_v3():
    im, d = canvas("3 回目：底の刻印（文字 4.5mm・深さ 0.6mm）")
    panel(im, d, DOCS / "finished_bottom.jpg", (40, 110, 900, H - 20), "1 層目が押しつぶされて、溝が埋まった")
    d.text((960, 200), "底はプリンタの台に接する面", font=font(BOLD, 44), fill=TEXT)
    lines = ["1 層目は台に食いつかせるため", "わざと押しつぶして刷る",
             "→ 細い溝は横から埋まる"]
    for i, l in enumerate(lines):
        d.text((960, 300 + i * 70), l, font=font(REG, 40), fill=MUTED if i < 2 else HL)
    im.save(OUT / "v3_bottom.png")


def slide_finished():
    im, d = canvas("完成：4 回目（文字 6.5mm・いちばん太い書体・深さ 1mm）")
    half = (W - 120) // 2
    panel(im, d, DOCS / "finished_v4_bottom.jpg", (40, 110, 40 + half, H - 20), "底の刻印「ID32.8 W2.0」が読める")
    panel(im, d, DOCS / "finished_side.jpg", (80 + half, 110, W - 40, H - 20), "開口側（壁 2mm）")
    im.save(OUT / "finished.png")


def render_tasks(tmp):
    """llm-bench の参考解（ref/T*.scad）を描く。断面は中心で切った輪郭。"""
    ref = POLE / "llm-bench/ref"
    dark = "--colorscheme=Tomorrow Night"
    out = {}
    for t in ("T1", "T2", "T5"):
        stl = tmp / f"{t}.stl"
        openscad([], ref / f"{t}.scad", stl)
        sec = tmp / f"{t}_sec.scad"
        sec.write_text(f'color("SteelBlue") projection(cut = true) rotate([-90, 0, 0]) import("{stl}");\n')
        png = tmp / f"{t}.png"
        if t == "T2":   # 開口の内側の角を拡大
            openscad(["--imgsize=900,900", "--projection=o", "--camera=-17,28,0,0,0,0,9", dark], sec, png)
        else:
            openscad(["--imgsize=900,900", "--projection=o", "--camera=0,0,0,0,0,0,100", "--viewall", "--autocenter", dark], sec, png)
        out[t] = png
    out["T3"] = tmp / "T3.png"
    openscad(["--imgsize=900,900", "--projection=o", "--camera=0,0,0,0,180,0,105", dark], ref / "T3.scad", out["T3"])
    out["T4"] = tmp / "T4.png"
    openscad(["--imgsize=900,900", "--projection=o", "--camera=0,0,16,90,0,0,110", dark], ref / "T4.scad", out["T4"])
    return out


def slide_tasks(renders):
    im, d = canvas("お題 5 問（絵は正解の形）")
    items = [("T1", "壁を 2.4mm に"), ("T2", "口の内側を面取り"), ("T3", "刻印のバグを直す"),
             ("T4", "刻印を側面へ"), ("T5", "文章からゼロで")]
    notes = {"T1": "断面", "T2": "角を拡大", "T3": "底を下から", "T4": "円筒に沿わせる", "T5": "寸法を全部書いた文章だけ"}
    w = (W - 80) // 5
    for i, (t, label) in enumerate(items):
        x = 40 + i * w
        d.text((x + w // 2, 120), f"{i + 1} 問目", font=font(BOLD, 34), fill=HL, anchor="mt")
        d.text((x + w // 2, 170), label, font=font(BOLD, 34), fill=TEXT, anchor="mt")
        panel(im, d, renders[t], (x + 20, 240, x + w - 20, H - 20), notes[t])
    im.save(OUT / "tasks.png")


def slide_scores():
    """モデルごとに「ツールのみ」「確かめ強制」の 2 本の横棒。点数は pole_cap の runs/scores.tsv から計算する。"""
    rows = list(csv.DictReader(open(POLE / "llm-bench/runs/scores.tsv"), delimiter="\t"))
    total = {}
    for r in rows:
        total[r["model"]] = total.get(r["model"], 0) + int(r["auto_pt"])
    models = [("gemma-4-12B-it-qat", "Gemma 4 12B"), ("nemotron-3-nano-30b-a3b", "Nemotron 3 Nano 30B"),
              ("ornith-1.0-9b", "Ornith 9B"), ("gemma-4-E4B-it-qat", "Gemma 4 E4B")]
    im, d = canvas("OpenSCAD ベンチの点数（10 点満点）")
    left, unit, y0, band, bh = 470, 110, 190, 130, 44
    d.rectangle((left, 118, left + 26, 144), fill=MUTED)
    d.text((left + 38, 131), "ツールのみ", font=font(REG, 32), fill=TEXT, anchor="lm")
    d.rectangle((left + 300, 118, left + 326, 144), fill=BLUE)
    d.text((left + 338, 131), "「報告前に必ず確かめて」と念押し", font=font(REG, 32), fill=TEXT, anchor="lm")
    x10 = left + 10 * unit
    d.line((x10, y0 - 20, x10, y0 + band * 4), fill=MUTED, width=2)
    d.text((x10, y0 - 26), "満点 10", font=font(REG, 26), fill=MUTED, anchor="mb")
    d.line((left, y0 - 20, left, y0 + band * 4), fill=MUTED, width=2)
    for i, (key, label) in enumerate(models):
        y = y0 + i * band
        d.text((left - 20, y + bh), label, font=font(BOLD, 36), fill=TEXT, anchor="rm")
        for j, (suffix, color) in enumerate((("", MUTED), ("_verify", BLUE))):
            v = total[key + suffix]
            yy = y + j * (bh + 8)
            d.rectangle((left, yy, left + max(v * unit, 2), yy + bh), fill=color)
            d.text((left + v * unit + 14, yy + bh // 2), f"{v} 点", font=font(BOLD, 34), fill=TEXT, anchor="lm")
    im.save(OUT / "scores.png")


def slide_results(name, head, hl_col=None):
    """問題ごとの ○×。キャラが下の両端にかぶるので、表は真ん中の上側に収める。○ のマスは緑。"""
    rows = list(csv.DictReader(open(POLE / "llm-bench/runs/scores.tsv"), delimiter="\t"))
    res = {(r["model"], r["task"]): r["result"] for r in rows}
    total = {}
    for r in rows:
        total[r["model"]] = total.get(r["model"], 0) + int(r["auto_pt"])
    models = [("gemma-4-12B-it-qat", "Gemma 4 12B"), ("nemotron-3-nano-30b-a3b", "Nemotron 3 Nano 30B"),
              ("ornith-1.0-9b", "Ornith 9B"), ("gemma-4-E4B-it-qat", "Gemma 4 E4B")]
    im, d = canvas()
    d.text((W // 2, 20), head, font=font(BOLD, 44), fill=TEXT, anchor="mt")
    x0, rh = 290, 52
    cols = [x0, x0 + 380, x0 + 560]          # モデル・条件・1 問目の左端
    cw = 92
    xs = [cols[2] + i * cw for i in range(6)]  # 1〜5 問目と点数
    y = 96
    f, fb = font(REG, 30), font(BOLD, 30)
    d.text((cols[0], y + rh // 2), "モデル", font=fb, fill=MUTED, anchor="lm")
    d.text((cols[1], y + rh // 2), "条件", font=fb, fill=MUTED, anchor="lm")
    for i, lab in enumerate(["1", "2", "3", "4", "5", "点"]):
        d.text((xs[i] + cw // 2, y + rh // 2), lab, font=fb, fill=HL if hl_col == i + 1 else MUTED, anchor="mm")
    y += rh
    green, red = (54, 110, 74), (60, 40, 46)
    for key, label in models:
        for suffix, cond in (("", "ツールのみ"), ("_verify", "念押し")):
            m = key + suffix
            d.rectangle((x0 - 16, y + 2, xs[-1] + cw, y + rh - 2), fill=PANEL)
            d.text((cols[0], y + rh // 2), label if not suffix else "", font=f, fill=TEXT, anchor="lm")
            d.text((cols[1], y + rh // 2), cond, font=f, fill=TEXT, anchor="lm")
            for i in range(5):
                ok = res[(m, f"T{i + 1}")] == "PASS"
                cx = xs[i] + cw // 2
                if ok:
                    d.rectangle((xs[i] + 4, y + 4, xs[i] + cw - 4, y + rh - 4), fill=green)
                if hl_col == i + 1:
                    d.rectangle((xs[i] + 2, y + 2, xs[i] + cw - 2, y + rh - 2), outline=HL, width=3)
                d.text((cx, y + rh // 2), "○" if ok else "×", font=fb, fill=TEXT if ok else MUTED, anchor="mm")
            d.text((xs[5] + cw // 2, y + rh // 2), str(total[m]), font=fb, fill=TEXT, anchor="mm")
            y += rh
    im.save(OUT / name)


def main():
    OUT.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        iso, sec = render_model(tmp)
        slide_broken()
        slide_sketch()
        slide_design(iso)
        slide_model(iso, sec)
        slide_v3()
        slide_finished()
        slide_tasks(render_tasks(tmp))
        slide_scores()
        slide_results("results.png", "問題ごとの結果（○ 正解・× 不正解）")
        slide_results("results_t5.png", "5 問目（文章からゼロで）を解けたのは", hl_col=5)
    print("wrote", sorted(p.name for p in OUT.glob("*.png")))


if __name__ == "__main__":
    main()
