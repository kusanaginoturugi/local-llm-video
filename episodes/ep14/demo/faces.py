#!/usr/bin/env python3
"""立ち絵（cast/<who>.png）から、FLUX.2 klein で口の半開き・開き・目を閉じた差分を 2 seed ずつ作る → OUT/<who>_<half|open|blink>_s<seed>.png

  python3 episodes/ep14/demo/faces.py episodes/ep14/out/faces date,nano

指示文に「眼鏡はそのまま」と書くと、眼鏡のない Nano に眼鏡を描き足すので、伊達さんのときだけ書く。どの差分を使うかは make_cast.py で選ぶ。
"""
import os, subprocess, sys
SD = os.path.expanduser('~/src/oss/stable-diffusion.cpp/build/bin/sd-cli'); K = os.path.expanduser('~/.local/share/sd-models/flux2-klein-4b')
KEEP = 'Keep everything else exactly the same: the same person, face shape, hair, GLASSESclothes, pose, framing, background and art style. Change only the mouth or eyes as described.'
V = {'half': 'The man is speaking softly, with his mouth slightly open.',
     'open': 'The man is talking, with his mouth open mid-sentence.',
     'blink': 'The man has his eyes gently closed, as in a blink. The mouth stays exactly as it is.'}
out = sys.argv[1]
for who in sys.argv[2].split(','):
    for k, p in V.items():
        for seed in (1, 2):
            subprocess.run([SD, '--diffusion-model', f'{K}/flux-2-klein-4b-Q8_0.gguf', '--llm', f'{K}/Qwen3-4B-Q6_K.gguf', '--vae', f'{K}/vae.safetensors',
                            '--cfg-scale', '1.0', '--steps', '4', '-W', '832', '-H', '1216', '-s', str(seed), '-r', f'episodes/ep14/cast/{who}.png',
                            '-o', f'{out}/{who}_{k}_s{seed}.png', '-p', f'Edit the image: {p} ' + KEEP.replace('GLASSES', 'glasses, ' if who == 'date' else '')], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print(who, k, seed, flush=True)
