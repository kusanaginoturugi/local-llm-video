#!/usr/bin/env python3
"""第14弾の出演者（Nano くん・伊達さん）の立ち絵の候補を、ローカルの Z-Image-Turbo（stable-diffusion.cpp）で描く。

  python3 episodes/ep14/demo/portraits.py OUTDIR [--seeds 1,2,3,4] [--only nano]

モデルは ~/.local/share/sd-models/（download.sh）、sd-cli は ~/src/oss/stable-diffusion.cpp/build/bin/。
1 枚 12 秒ほど（RTX 4070、832x1216、8 ステップ）。キャラごとに 4 枚を並べた一覧（<key>_sheet.png）も作る。
"""
import argparse, os, subprocess
from PIL import Image

SD = os.path.expanduser('~/src/oss/stable-diffusion.cpp/build/bin/sd-cli')
M = os.path.expanduser('~/.local/share/sd-models/z-image')
COMMON = 'Anime illustration, character portrait for a video, upper body, facing the viewer, plain light gray background. '
STYLE = ' Clean line art, soft cel shading.'
# 1 回目（2026-12-12）は Nano が「清潔感はあるが整いすぎ」、伊達さんが「伊達男すぎる、裏方にしてはかっこよすぎる」（制作者）。
# Nano は普通の新人らしく少し崩し、伊達さんは翻訳の裏方らしく地味にした。
# 耳にかけた鉛筆は外した（眼鏡の人はやらない、制作者）。決めた絵（3 回目の seed 3）の鉛筆は make_cast.py で消している。
# 2 回目は伊達さんが 4 枚ともウインク（sly knowing smile のせい）で、髪も若く見えたので、両目を開けて白髪を増やした
PROMPTS = {
    'nano': 'An ordinary, friendly young Japanese man in his early twenties, a new office employee who grew up abroad. '
            'Slightly messy short brown hair with a cowlick, an average-looking face, a cheeky confident grin with closed mouth. '
            'Slightly wrinkled white shirt with the sleeves pushed up unevenly, a loosened and slightly crooked navy tie, '
            'an employee ID card on a lanyard, a small green-and-yellow beginner badge pinned on his chest.',
    'date': 'A modest, good-humored Japanese man in his late fifties, a behind-the-scenes translator who has written Japanese dubbing scripts '
            'for old Hollywood films for decades. Short, slightly unkempt hair that is mostly white with some gray, a little stubble, reading glasses pushed up on his forehead, '
            'both eyes open, a calm, slight smile with closed mouth, laugh lines around the eyes. A worn beige cardigan over a plain collared shirt, '
            'no tie, holding a thick dog-eared script.',
}

ap = argparse.ArgumentParser()
ap.add_argument('out')
ap.add_argument('--seeds', default='1,2,3,4')
ap.add_argument('--only')
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
seeds = [int(s) for s in a.seeds.split(',')]
for key in (a.only.split(',') if a.only else PROMPTS):
    for s in seeds:
        path = os.path.join(a.out, f'{key}_seed{s}.png')
        subprocess.run([SD, '--diffusion-model', f'{M}/z_image_turbo-Q8_0.gguf', '--llm', f'{M}/Qwen3-4B-Instruct-2507-Q6_K.gguf',
                        '--vae', f'{M}/vae.safetensors', '--cfg-scale', '1.0', '--steps', '8', '-W', '832', '-H', '1216',
                        '-s', str(s), '-o', path, '-p', COMMON + PROMPTS[key] + STYLE],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(path, flush=True)
    ims = [Image.open(os.path.join(a.out, f'{key}_seed{s}.png')) for s in seeds]
    w, h = ims[0].size
    sheet = Image.new('RGB', (w * len(ims), h), 'white')
    for i, im in enumerate(ims):
        sheet.paste(im, (i * w, 0))
    sheet.resize((w * len(ims) // 2, h // 2)).save(os.path.join(a.out, f'{key}_sheet.png'))
