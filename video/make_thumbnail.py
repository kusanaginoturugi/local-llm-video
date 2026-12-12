#!/usr/bin/env python3
"""YouTube のサムネイル（1280x720）を作る。その回の out/video/thumbnail.png に保存する。

文言と色はその回の meta.py の THUMBNAIL で決める。

  THUMBNAIL = {
      "number": 3,                       # 第何弾か（左上の札に「#3」と出る）。番外編は "番外"（「#番外」）
      "color": (164, 222, 70),           # 背景の色（回ごとに変えて、一覧で見分けられるようにする）
      "title": "ずんだもんと",            # 1 行目
      "title2": "声で会話",               # 2 行目（いちばん大きく）
      "pill": ("返事まで", "0.2秒"),      # 下の黒い札（小さい言葉、黄色で大きく見せる言葉）
      "metan": "met_s214",               # 左下に置くめたんの SD 絵
      "zundamon": "zunmon_3022",         # 右下に置くずんだもんの SD 絵
  }

作りは「一色の背景に、大きな黒い文字と、黒い札が 1 つ」。小さい文字は一覧の大きさ（320x180）では読めないので入れない。

"style": "bold" にすると、押しの強い型になる（題材は上の帯に、押しの言葉を大きく、キャラは 1 人を大きく）。
シリーズ名と回数の札は、一覧の大きさでは読めないので出さない。

  THUMBNAIL = {
      "number": 11,
      "color": (235, 170, 200),
      "style": "bold",
      "topic": "手元のLLMで英語字幕",          # 上の帯（何の話か）
      "hook": ("YouTubeに", "勝った!?"),       # 大きい 2 行。2 行目が強調色
      "accent": (230, 30, 60),                 # 強調色（1 色だけ）
      "hero": ("zundamon", "exp_surprise2"),   # 大きく出すキャラ（Live2D）と表情。("cast", "nano_mouth2") ならその回の cast/ の立ち絵
      "variants": {                            # 別案。out/video/thumbnail_<名前>.png に作る（「テストと比較」用）
          "metan": {"hero": ("metan", "exp_sad4")},
          "tsumugi": {"hero": ("tsumugi", "exp_surprise2"), "hero_shift": (100, 40)},
      },
  }

主役は話に応じて、めたん・つむぎにしても、崩した顔（exp_sad4 など）にしてもよい。めたんは左、ほかは右に置き、文字は反対側に寄せる。
置く側・大きさ・位置は hero_side・hero_height・hero_shift で回ごとに調整する（bold() の説明）。
表情の名前は assets/live2d/<キャラ>/*.model3.json の Expressions にある。

--style で型を、--out で保存先を、--hero で主役（metan:exp_angry3 のように）を、--shift・--height で主役の位置と高さを、
その場だけ変えられる（見比べ用。YouTube の「テストと比較」に出す別案もこれで作る）。
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import episode  # noqa: E402

META = episode.module("meta")
THUMB = META.THUMBNAIL
OUT = os.path.join(episode.VIDEO_OUT, "thumbnail.png")
SD = os.path.join(ROOT, "assets", "official", "sd")
BLACK = "/usr/share/fonts/noto-cjk/NotoSansCJK-Black.ttc"
BOLD = "/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc"
W, H = 1280, 720
INK = (17, 17, 17)
WHITE = (255, 255, 255)
YELLOW = (255, 220, 0)
CATCH = "ちょっといいゲーミング PC でできる"  # シリーズのキャッチフレーズ。毎回同じ位置・同じ形で右上に置く


def font(path, size):
    return ImageFont.truetype(path, size, index=0)


def fit(text, size, max_width):
    """横幅に収まるまで文字を小さくする。"""
    while font(BLACK, size).getlength(text) > max_width:
        size -= 4
    return font(BLACK, size)


def sd(name, height):
    im = Image.open(os.path.join(SD, name + ".png")).convert("RGBA")
    im = im.crop(im.getbbox())
    return im.resize((round(im.width * height / im.height), height), Image.LANCZOS)


def live2d_portraits(specs):
    """Live2D モデルから静止画を切り出して {slug: Image} で返す。"""
    py = os.path.join(ROOT, ".venv-live2d", "bin", "python")
    script = os.path.join(ROOT, "video", "live2d_frames.py")
    with tempfile.TemporaryDirectory() as td:
        plan = []
        for s in specs:
            out = os.path.join(td, f"{s['slug']}.png")
            plan.append({**s, "out": out})
        spec_path = os.path.join(td, "spec.json")
        with open(spec_path, "w") as f:
            json.dump(plan, f)
        subprocess.run([py, script, "--snapshot", spec_path], check=True)
        imgs = {}
        for item in plan:
            im = Image.open(item["out"]).convert("RGBA")
            bbox = im.getbbox()
            if bbox:
                im = im.crop(bbox)
            h = item["height"]
            imgs[item["slug"]] = im.resize((round(im.width * h / im.height), h), Image.LANCZOS)
        return imgs


def badges(d):
    """左上にシリーズ名と回数、右上にキャッチフレーズ。どちらも黒い角丸の札に白い文字。"""
    # 回数の札は「#8」のような数字なら今までどおりの幅。番外編（"番外"）のように長いときは、シリーズ名とのあいだを空けて札を広げる
    series, number = "ローカル LLM で遊ぼう", f"#{THUMB['number']}"
    right = max(470, round(48 + font(BOLD, 30).getlength(series) + 24 + font(BLACK, 30).getlength(number) + 30))
    d.rounded_rectangle((24, 22, right, 74), 26, fill=INK)
    d.text((48, 48), series, font=font(BOLD, 30), fill=WHITE, anchor="lm")
    d.text((right - 30, 48), number, font=font(BLACK, 30), fill=WHITE, anchor="rm")
    f = font(BLACK, 26)
    w = f.getlength(CATCH)
    d.rounded_rectangle((W - 24 - w - 48, 22, W - 24, 74), 26, fill=INK)
    d.text((W - 24 - w / 2 - 24, 48), CATCH, font=f, fill=WHITE, anchor="mm")


def pill(img, small, big):
    """下の真ん中に、黒い角丸の札。小さい言葉は白、大きく見せる言葉は黄色。札の下に影を落とす。"""
    f1, f2 = font(BLACK, 44), font(BLACK, 92)
    gap = f1.getlength(" ")
    w = f1.getlength(small) + gap + f2.getlength(big)
    box = (W / 2 - w / 2 - 40, 500, W / 2 + w / 2 + 40, 640)
    shade = Image.new("RGBA", (W, H))
    ImageDraw.Draw(shade).rounded_rectangle(box, 30, fill=(0, 0, 0, 110))
    img.alpha_composite(shade.filter(ImageFilter.GaussianBlur(14)), (0, 10))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(box, 30, fill=INK)
    d.text((box[0] + 40, 586), small, font=f1, fill=WHITE, anchor="ls")
    d.text((box[0] + 40 + f1.getlength(small) + gap, 600), big, font=f2, fill=YELLOW, anchor="ls")


def stroked(d, xy, text, f, fill, stroke, width, anchor="lm"):
    d.text(xy, text, font=f, fill=fill, anchor=anchor, stroke_width=width, stroke_fill=stroke)


def outline(im, width, color=WHITE):
    """透明部分の外側に縁を付ける（キャラを背景から浮かせる）。"""
    pad = width + 2
    base = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2))
    base.alpha_composite(im, (pad, pad))
    a = base.getchannel("A").point(lambda v: 255 if v > 40 else 0).filter(ImageFilter.MaxFilter(width * 2 + 1))
    edge = Image.new("RGBA", base.size, color + (0,))
    edge.putalpha(a)
    edge.alpha_composite(base)
    return edge


def gradient(color):
    """回ごとの色で、右上が明るく左下が濃い（彩度を上げた）グラデーション。"""
    import colorsys

    import numpy as np
    h, sat, v = colorsys.rgb_to_hsv(*(c / 255 for c in color))
    light = colorsys.hsv_to_rgb(h, sat * 0.55, min(1, v + 0.08))
    dark = colorsys.hsv_to_rgb(h, min(1, sat * 1.9 + 0.15), v * 0.88)
    y, x = np.mgrid[0:H, 0:W]
    t = np.clip((x / W) * 0.55 + (1 - y / H) * 0.45, 0, 1)[..., None]
    arr = (np.array(dark) * (1 - t) + np.array(light) * t) * 255
    return Image.fromarray(arr.astype("uint8"), "RGB").convert("RGBA")


def cast_portrait(name, height):
    """その回の cast/<name>.png（一色の背景の立ち絵、第14弾）を、背景を抜いて返す。

    四隅と上辺の真ん中から背景の色を塗りつぶして、そこを透明にする（線画の縁で止まる）。
    """
    src = Image.open(episode.path(os.path.join("cast", name + ".png"))).convert("RGB")
    key = (255, 0, 255)
    work = src.copy()
    w, h = work.size
    for xy in ((0, 0), (w - 1, 0), (0, h // 2), (w - 1, h // 2), (w // 2, 0)):
        if work.getpixel(xy) != key:
            ImageDraw.floodfill(work, xy, key, thresh=40)
    alpha = Image.new("L", work.size, 0)
    px, out = work.load(), alpha.load()
    for y in range(h):
        for x in range(w):
            out[x, y] = 0 if px[x, y] == key else 255
    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1))
    im = src.convert("RGBA")
    im.putalpha(alpha)
    im = im.crop(im.getbbox())
    return im.resize((round(im.width * height / im.height), height), Image.LANCZOS)


def bold(hero=None):
    """押しの強い型。主役は既定で、めたんは左、ずんだもん・つむぎは右。文字は反対側に寄せる。

    回ごとの調整（その都度、画像を見て決める）:
      "hero_side": "left" / "right"   主役を置く側
      "hero_height": 640              主役の高さ（px）
      "hero_shift": (dx, dy)          主役をずらす（右・下が正）
    """
    hero_slug, hero_exp = hero or THUMB["hero"]
    side = THUMB.get("hero_side") if not hero else None
    side = side or ("left" if hero_slug == "metan" else "right")
    height = THUMB.get("hero_height", 640)
    dx, dy = THUMB.get("hero_shift", (0, 0))

    img = gradient(THUMB["color"])
    if side == "left":
        img = ImageOps.mirror(img)  # 明るい側を主役の後ろに
    if hero_slug == "cast":  # Live2D でない立ち絵（その回の cast/。第14弾）
        im = cast_portrait(hero_exp, height)
    else:
        im = live2d_portraits([{"slug": hero_slug, "exp": hero_exp, "mouth": 0.6, "height": height}])[hero_slug]
    # つむぎは切り出しが横長（顔のアップ）なので、文字にかからない幅に収める
    if im.width > 560:
        im = im.resize((560, round(im.height * 560 / im.width)), Image.LANCZOS)
    # めたんは動画用に左右反転して切り出している（live2d_frames.py の flip）。左に置くときは元の向きに戻して、文字のほうを向かせる。
    # つむぎは規約で反転しない（characters.md）
    if side == "left" and hero_slug == "metan":
        im = ImageOps.mirror(im)
    im = outline(im, 10)
    x = (-70 if side == "left" else W - im.width + 70) + dx
    y = H - im.height + 40 + dy
    shadow = Image.new("RGBA", im.size, (0, 0, 0, 0))
    shadow.putalpha(im.getchannel("A").point(lambda v: 90 if v else 0))
    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(12)), (x + 12, y + 12))
    img.alpha_composite(im, (x, y))

    d = ImageDraw.Draw(img)
    left = side == "right"  # 文字を左に寄せるか
    tx, anchor = (40, "lm") if left else (W - 40, "rm")
    # 題材の帯（シリーズ名と回数の札は一覧の大きさで読めないので出さない）
    topic = THUMB["topic"]
    ft = fit(topic, 80, 800)
    tw = ft.getlength(topic)
    band = (0, 50, 40 + tw + 40, 160) if left else (W - 40 - tw - 40, 50, W, 160)
    d.rectangle(band, fill=INK)
    d.text((tx, 105), topic, font=ft, fill=YELLOW, anchor=anchor)
    # 押しの言葉 2 行。太い白フチ＋外側に黒い細フチで、どの背景でも立つ
    l1, l2 = THUMB["hook"]
    accent = tuple(THUMB.get("accent", (230, 30, 60)))
    f1 = fit(l1, 150, 820)
    f2 = fit(l2, 230, 860)
    for text, fnt, ty, fill in ((l1, f1, 300, INK), (l2, f2, 515, accent)):
        layer = Image.new("RGBA", (W, H))
        stroked(ImageDraw.Draw(layer), (tx + 4, ty), text, fnt, INK, INK, 22, anchor)
        img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(6)), (6, 8))
        d = ImageDraw.Draw(img)
        stroked(d, (tx, ty), text, fnt, fill, INK, 18, anchor)
        stroked(d, (tx, ty), text, fnt, fill, WHITE, 11, anchor)
        d.text((tx, ty), text, font=fnt, fill=fill, anchor=anchor)
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--style", help="meta.py の style を上書き（plain / bold）")
    ap.add_argument("--out", help="保存先（既定は out/video/thumbnail.png）")
    ap.add_argument("--hero", help="bold の主役を上書き（metan:exp_angry3 のように。表情の見比べ用）")
    ap.add_argument("--shift", help="bold の主役の位置を上書き（60,20 のように。右・下が正）")
    ap.add_argument("--height", type=int, help="bold の主役の高さを上書き")
    args = ap.parse_args()
    style = args.style or THUMB.get("style", "plain")
    if args.shift:
        THUMB["hero_shift"] = tuple(int(v) for v in args.shift.split(","))
    if args.height:
        THUMB["hero_height"] = args.height
    out = args.out or OUT
    if style == "bold":
        img = bold(args.hero.split(":", 1) if args.hero else None)
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        img.convert("RGB").save(out)
        print(out)
        # 別案（YouTube の「テストと比較」用）。--hero などで見比べているときは作らない
        if not (args.hero or args.out or args.shift or args.height):
            base = {k: v for k, v in THUMB.items() if not k.startswith("hero_")}
            for name, v in THUMB.get("variants", {}).items():
                THUMB.clear()
                THUMB.update({**base, **v})
                path = os.path.join(os.path.dirname(OUT), f"thumbnail_{name}.png")
                bold().convert("RGB").save(path)
                print(path)
        return
    img = Image.new("RGBA", (W, H), tuple(THUMB["color"]) + (255,))
    d = ImageDraw.Draw(img)
    badges(d)
    # 見出し（2 行）。左右のキャラにかからない幅に収める
    if THUMB.get("live2d"):
        d.text((W // 2, 165), THUMB["title"], font=fit(THUMB["title"], 112, 1020), fill=INK, anchor="mm")
        d.text((W // 2, 315), THUMB["title2"], font=fit(THUMB["title2"], 188, 1020), fill=INK, anchor="mm")
    else:
        d.text((W // 2, 185), THUMB["title"], font=fit(THUMB["title"], 116, 1000), fill=INK, anchor="mm")
        d.text((W // 2, 345), THUMB["title2"], font=fit(THUMB["title2"], 200, 1060), fill=INK, anchor="mm")
    pill(img, *THUMB["pill"])
    # キャラクター: 左下にめたん、右下にずんだもん（live2d 指定時は坂本アヒル式 Live2D）
    if THUMB.get("live2d"):
        specs = [
            {"slug": "metan", "exp": THUMB.get("metan", "exp_wink"), "mouth": 0.4, "height": 330},
            {"slug": "zundamon", "exp": THUMB.get("zundamon", "exp_surprise"), "mouth": 0.6, "height": 330},
        ]
        if THUMB.get("tsumugi"):
            specs.append({"slug": "tsumugi", "exp": THUMB["tsumugi"], "mouth": 0.35, "height": 185})
        chars = live2d_portraits(specs)
        metan, zun = chars["metan"], chars["zundamon"]
        img.alpha_composite(metan, (-15, H - metan.height + 20))
        img.alpha_composite(zun, (W - zun.width + 20, H - zun.height + 20))
        if "tsumugi" in chars:
            tsumugi = chars["tsumugi"]
            img.alpha_composite(tsumugi, (W - zun.width - tsumugi.width + 150, H - tsumugi.height + 15))
    else:
        metan = sd(THUMB["metan"], 300)
        zun = sd(THUMB["zundamon"], 290)
        img.alpha_composite(metan, (10, H - metan.height + 80))
        img.alpha_composite(zun, (W - zun.width - 20, H - zun.height + 20))

    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    img.convert("RGB").save(out)
    print(out)


if __name__ == "__main__":
    main()
