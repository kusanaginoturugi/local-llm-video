#!/usr/bin/env python3
"""公開する前に、キャラに隠れて読めないスライドの文字がないかを、手元の gemma-4-12B に探させる。

  python3 video/look_check.py            # いちばん新しい回
  EPISODE=ep11 python3 video/look_check.py
  python3 video/look_check.py --no-stills  # 静止画を書き出し直さない（render.py --stills 済みのとき）

1. render.py --stills で全行の 1 コマを out/video/stills/ に書き出す
2. llama-server に載っているほかのモデルを下ろす（12B を載せる VRAM を空ける）
3. キャラの立つ左下と右下を切り抜いて「隠れている文字はあるか」を聞き、あると言ったものは
   「キャラが隠している／画像の端で切れている／切れていない」を聞き直す（video/look_bench/notes.md）
4. 怪しいコマを一覧にし、out/video/look.tsv に書く

ep10 で測ったとき、隠れは 19 コマ全部を見つけ、隠れていないのに隠れと言ったのは 73 コマ中 14 コマだった。
だから、ここで出た怪しいコマは、エージェントが画像を見て本当に隠れているかを確かめる。
公開の条件ではない（多少隠れても声で説明しているので問題ない、2026-12-06）。グラフや表が多い回に使う。
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
import urllib.request

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, os.path.join(HERE, "look_bench"))
import episode  # noqa: E402
import look  # noqa: E402  video/look_bench/look.py（聞き方は測ったものをそのまま使う）

MODEL = os.environ.get("LOOK_MODEL", "dahara1/gemma-4-12B-it-qat-UD-japanese-imatrix:Q4_K_XL")
STILLS = os.path.join(episode.VIDEO_OUT, "stills")
RESULT = os.path.join(episode.VIDEO_OUT, "look.tsv")


def free_vram():
    """MODEL 以外に載っているモデルを下ろす（制作者の了承済み、2026-12-06）。下ろしたモデルは、呼ばれればまた自動で載る。"""
    with urllib.request.urlopen(f"{look.LLM}/v1/models", timeout=30) as res:
        models = json.load(res)["data"]
    for m in models:
        if m["id"] != MODEL and m["status"]["value"] not in ("unloaded",):
            req = urllib.request.Request(f"{look.LLM}/models/unload", data=json.dumps({"model": m["id"]}).encode(),
                                         headers={"Content-Type": "application/json"})
            urllib.request.urlopen(req, timeout=120).read()
            print(f"下ろした: {m['id']}", file=sys.stderr)


def parse_answer(answer):
    """モデルの応答から (hidden: bool, where: str) を取り出す。"""
    m = re.search(r"\{.*\}", answer, re.S)
    if m:
        try:
            obj = json.loads(m.group(0))
            return bool(obj.get("hidden")), str(obj.get("where", ""))
        except json.JSONDecodeError:
            pass
    is_hidden = '"hidden": true' in answer.replace('"hidden":true', '"hidden": true')
    wm = re.search(r'"where":\s*"([^"]*)"', answer)
    return is_hidden, (wm.group(1) if wm else "")


def check_frame(path):
    """怪しい切り抜きごとに (左下か右下か, 見えている文字) を返す。"""
    im = Image.open(path).convert("RGB")
    found = []
    for where, box in look.CROPS.items():
        png = look.png_bytes(im.crop(box))
        a = look.ask(MODEL, png, look.PROMPT_CROP.format(where=where))
        is_hidden, text = parse_answer(a)
        if not is_hidden:
            continue
        why = look.ask(MODEL, png, look.PROMPT_VERIFY.format(text=text)).strip()
        if why.lstrip("(").startswith("A"):  # キャラが隠している
            found.append((where, text))
    return found


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-stills", action="store_true", help="静止画を書き出し直さない")
    args = ap.parse_args()
    if not args.no_stills:
        subprocess.run([sys.executable, os.path.join(HERE, "render.py"), "--stills"], check=True,
                       stdout=subprocess.DEVNULL)
        print(file=sys.stderr)
    free_vram()
    frames = sorted(f for f in os.listdir(STILLS) if f.endswith(".png"))
    t0, suspects = time.time(), []
    with open(RESULT, "w") as out:
        out.write("no\twhere\ttext\n")
        for i, f in enumerate(frames, 1):
            for where, text in check_frame(os.path.join(STILLS, f)):
                suspects.append((f[:3], where, text))
                out.write(f"{f[:3]}\t{where}\t{text}\n")
            print(f"\r{i} / {len(frames)}", end="", file=sys.stderr)
    print(f"\r{len(frames)} コマを {time.time() - t0:.0f} 秒で見た（{MODEL}）", file=sys.stderr)
    if not suspects:
        print("キャラに隠れている文字は見つかりませんでした。")
    else:
        print(f"キャラに隠れているかもしれないコマ（{len(suspects)} か所）:")
        for no, where, text in suspects:
            print(f"  {no} {where}: {text}  （{os.path.relpath(os.path.join(STILLS, no + '.png'), episode.ROOT)}）")
        print("\n取り違えも混ざるので、画像を見て確かめてください（グラフの項目名など、隠れると意味が分からなくなるものだけ直せばよい）。")
    print(RESULT, file=sys.stderr)


if __name__ == "__main__":
    main()
