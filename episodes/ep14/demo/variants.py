#!/usr/bin/env python3
"""立ち絵 1 枚から、顔や服を変えずに表情違い・タッチ違いを作る（FLUX.2 klein 4B の参照画像つき編集、stable-diffusion.cpp）。

  python3 episodes/ep14/demo/variants.py IN.png OUTDIR [--only expr|style]

1 枚 10 秒ほど。表情とタッチのそれぞれで、元の絵を先頭にして並べた一覧（<name>_expr.png / <name>_style.png）も作る。
"""
import argparse, os, subprocess
from PIL import Image

SD = os.path.expanduser('~/src/oss/stable-diffusion.cpp/build/bin/sd-cli')
K = os.path.expanduser('~/.local/share/sd-models/flux2-klein-4b')
KEEP = 'Keep everything else exactly the same: the same person, face, hair, glasses, clothes, pose, framing, background and art style.'
EXPR = {
    'talk': 'The man is talking, with his mouth open mid-sentence.',
    'laugh': 'The man is laughing heartily with his eyes narrowed and mouth wide open.',
    'surprise': 'The man looks surprised, with wide eyes, raised eyebrows and an open mouth.',
    'troubled': 'The man looks troubled and embarrassed, with a wry, awkward smile and a drop of sweat on his temple.',
    'think': 'The man is thinking hard, frowning slightly, with his eyes looking up and to the side and his mouth closed.',
}
STYLE = {
    'watercolor': 'Redraw the same character in a soft watercolor illustration style.',
    'retro': 'Redraw the same character in the style of a 1980s TV anime, with retro cel shading and a slightly faded film look.',
    'gekiga': 'Redraw the same character in a gritty Japanese gekiga manga style, black ink with heavy hatching, monochrome.',
    'chibi': 'Redraw the same character as a cute chibi (super-deformed) mascot with a big head and small body, same clothes.',
}
ap = argparse.ArgumentParser()
ap.add_argument('src'); ap.add_argument('out'); ap.add_argument('--only')
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
name = os.path.splitext(os.path.basename(a.src))[0]
w, h = Image.open(a.src).size
for kind, table in (('expr', EXPR), ('style', STYLE)):
    if a.only and a.only != kind:
        continue
    paths = [a.src]
    for key, prompt in table.items():
        path = os.path.join(a.out, f'{name}_{kind}_{key}.png')
        text = f'Edit the image: {prompt} ' + (KEEP if kind == 'expr' else 'Keep the same person, face, hair, clothes and pose.')
        subprocess.run([SD, '--diffusion-model', f'{K}/flux-2-klein-4b-Q8_0.gguf', '--llm', f'{K}/Qwen3-4B-Q6_K.gguf',
                        '--vae', f'{K}/vae.safetensors', '--cfg-scale', '1.0', '--steps', '4', '-W', str(w), '-H', str(h),
                        '-s', '1', '-r', a.src, '-o', path, '-p', text],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        paths.append(path); print(path, flush=True)
    ims = [Image.open(p).resize((w, h)) for p in paths]
    sheet = Image.new('RGB', (w * len(ims), h), 'white')
    for i, im in enumerate(ims):
        sheet.paste(im, (i * w, 0))
    sheet.resize((w * len(ims) * 2 // 5, h * 2 // 5)).save(os.path.join(a.out, f'{name}_{kind}.png'))
