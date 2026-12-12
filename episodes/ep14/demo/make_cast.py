#!/usr/bin/env python3
"""第14弾の出演者の口パク・まばたき用の絵を作る。

元の立ち絵（cast/<who>.png、Z-Image-Turbo）に、FLUX.2 klein で作った差分（out/faces/）の口のまわりと目のまわりだけを貼る。
差分は顔の位置が数ピクセルずれるので、貼る前に顔の部分で位置を合わせる。差分を丸ごと使うと顔が揺れて見える。

  python3 episodes/ep14/demo/make_cast.py   # → cast/<who>_mouth0.png（閉じ。差分から貼るときだけ）・_mouth1.png（半開き）・_mouth2.png（開き）・_blink.png・_mouth1_blink.png・_mouth2_blink.png、out/faces/<who>_cast.png（確認用）
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAST, FACES = os.path.join(HERE, 'cast'), os.path.join(HERE, 'out', 'faces')
# 選んだ差分と、口・目の位置（中心 x, y, 幅, 高さ。832x1216 の元の絵の座標）
SETUP = {
    # 伊達さんの口は out/faces2/（年配の男性の口として作り直した、faces.py の MAN_MOUTH）の seed 3。
    # ひげの濃さを 3 つの口でそろえるため、閉じた口（mouth0）も差分から貼る。元の絵の口は使わない
    'date': {'dir': 'faces2', 'mouth0': 'closed_s3', 'mouth1': 'half_s3', 'mouth2': 'open_s3', 'blink': 'blink_s1',
             'mouth': (420, 560, 260, 190),
             # 耳にかけた鉛筆は要らない（眼鏡の人はやらない、制作者 2026-12-12）。klein で消した絵（faces2/date_nopencil_s1）の耳のまわりを貼る
             'fix': [('nopencil_s1', (615, 390, 140, 180))], 'eyes': (420, 400, 330, 130), 'face': (250, 250, 580, 600)},
    'nano': {'mouth1': 'half_s1', 'mouth2': 'open_s1', 'blink': 'blink_s1',
             'mouth': (415, 412, 140, 90), 'eyes': (412, 305, 340, 150), 'face': (270, 150, 560, 480)},
}


def align(base, var, face, reach=12):
    """var を base に重ねたときに、顔の部分の差がいちばん小さくなるずらし（dx, dy）"""
    b = np.asarray(base.convert('L').crop(face), dtype=float)
    best = (1e18, 0, 0)
    for dy in range(-reach, reach + 1, 2):
        for dx in range(-reach, reach + 1, 2):
            x0, y0, x1, y1 = face
            v = np.asarray(var.convert('L').crop((x0 - dx, y0 - dy, x1 - dx, y1 - dy)), dtype=float)
            best = min(best, (np.abs(b - v).mean(), dx, dy))
    return best[1], best[2]


def patch(base, var, face, region):
    dx, dy = align(base, var, face)
    shifted = Image.new('RGB', base.size)
    shifted.paste(var, (dx, dy))
    cx, cy, w, h = region
    mask = Image.new('L', base.size, 0)
    ImageDraw.Draw(mask).ellipse((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), fill=255)
    out = base.copy()
    out.paste(shifted, (0, 0), mask.filter(ImageFilter.GaussianBlur(12)))
    return out, (dx, dy)


for who, s in SETUP.items():
    base = Image.open(os.path.join(CAST, f'{who}.png')).convert('RGB')
    for name, region in s.get('fix', []):  # 元の絵の直し（伊達さんの耳の鉛筆を消す）
        var = Image.open(os.path.join(HERE, 'out', s['dir'], f'{who}_{name}.png')).convert('RGB').resize(base.size)
        base, shift = patch(base, var, s['face'], region)
        print(who, 'fix', name, 'shift', shift)
    keys = [('mouth1', 'mouth'), ('mouth2', 'mouth'), ('blink', 'eyes')]
    if 'mouth0' in s:  # 閉じた口も差分に替え、それをほかの絵の土台にする
        var = Image.open(os.path.join(HERE, 'out', s['dir'], f"{who}_{s['mouth0']}.png")).convert('RGB').resize(base.size)
        base, shift = patch(base, var, s['face'], s['mouth'])
        base.save(os.path.join(CAST, f'{who}_mouth0.png'))
        print(who, 'mouth0', s['mouth0'], 'shift', shift)
    made = [base]
    for key, region in keys:
        d = os.path.join(HERE, 'out', s['dir']) if key != 'blink' and 'dir' in s else FACES
        var = Image.open(os.path.join(d, f'{who}_{s[key]}.png')).convert('RGB').resize(base.size)
        im, shift = patch(base, var, s['face'], s[region])
        im.save(os.path.join(CAST, f'{who}_{key}.png'))
        made.append(im)
        print(who, key, s[key], 'shift', shift)
    # しゃべりながらのまばたき用に、半開き・開きの口に、目を閉じた目を貼った絵も作る（_mouth1_blink・_mouth2_blink）
    var = Image.open(os.path.join(FACES, f"{who}_{s['blink']}.png")).convert('RGB').resize(base.size)
    for i in (1, 2):
        im, _ = patch(made[i], var, s['face'], s['eyes'])
        im.save(os.path.join(CAST, f'{who}_mouth{i}_blink.png'))
        made.append(im)
    x0, y0, x1, y1 = s['face']
    crops = [m.crop((x0 - 40, y0 - 40, x1 + 40, y1 + 40)) for m in made]
    w, h = crops[0].size
    sheet = Image.new('RGB', (w * len(crops), h))
    for i, c in enumerate(crops):
        sheet.paste(c, (i * w, 0))
    sheet.save(os.path.join(FACES, f'{who}_cast.png'))
