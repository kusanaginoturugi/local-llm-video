#!/usr/bin/env python3
"""静止画ごとに、キャラに隠れて読めないスライドの文字があるかを手元の LLM に聞く。結果は TSV で標準出力へ。

  python3 video/look_bench/look.py モデル名 episodes/ep10/out/video/stills > 結果.tsv
  CROP=1 python3 video/look_bench/look.py ...   # キャラの立つ左下と右下を切り抜いて、別々に聞く
  CROP=1 VERIFY=1 python3 ...                    # そのうえで、隠れと言った切り抜きに、端で切れただけでないかを聞き直す

LLM は llama-server（http://127.0.0.1:8080、LLM_URL で変える）の /v1/chat/completions に送る。
"""
import base64
import glob
import io
import json
import os
import re
import sys
import time
import urllib.request

from PIL import Image

LLM = os.environ.get("LLM_URL", "http://127.0.0.1:8080")
CROP = os.environ.get("CROP") == "1"
VERIFY = os.environ.get("VERIFY") == "1"  # CROP=1 と一緒に：隠れと言った切り抜きに、端で切れただけでないかを聞き直す
# キャラの立つところ（1920x1080 の画面で）。めたんは左下、ずんだもんは右下。下の字幕の箱は入れない
CROPS = {"左下": (0, 300, 800, 900), "右下": (1120, 300, 1920, 900)}

PROMPT = """これは解説動画の1コマです。画面の下の左右に女の子のキャラクター（ピンクの髪・緑の髪・茶色の髪）が立ち、下の中央に字幕の箱があります。
上のスライド（表・グラフ・写真の説明文・見出しなど）の文字で、キャラクターの体や髪に重なって一部が隠れ、読めなくなっているものはありますか。
字幕の箱の中の文字は対象外です。
JSON だけで答えてください：{"hidden": true または false, "where": "隠れている文字（見えている部分）と、どのキャラか"}"""

PROMPT_CROP = """これは解説動画の1コマの{where}を切り抜いたものです。女の子のキャラクターが、スライドの手前に立っています。
スライドの文字（グラフの項目名・表・写真の説明文など）で、キャラクターの頭・髪・体の後ろに入って一部が隠れ、途中までしか読めないものはありますか。
画像の端で切れている文字や、名前だけの字幕（「めたん」など）は対象外です。
JSON だけで答えてください：{{"hidden": true または false, "where": "隠れている文字（見えている部分）"}}"""

PROMPT_VERIFY = """この画像で「{text}」という文字は、途中までしか見えていないようです。その理由はどれですか。
(A) 女の子のキャラクターの頭・髪・体が手前にあって、文字を隠している
(B) 画像の左右や上下の端で、文字が切り取られている
(C) 文字は切れていない
A・B・C の 1 文字だけで答えてください。"""


def ask(model, png, prompt):
    img = base64.b64encode(png).decode()
    # 考える部分は切る。gemma-4-12B は考えが堂々めぐりして、4096 トークンでも答えを書かずに終わった（2026-12-06）
    body = {"model": model, "temperature": 0, "max_tokens": 800, "chat_template_kwargs": {"enable_thinking": False},
            "messages": [{"role": "user", "content": [
                {"type": "image_url", "image_url": {"url": "data:image/png;base64," + img}},
                {"type": "text", "text": prompt}]}]}
    req = urllib.request.Request(f"{LLM}/v1/chat/completions", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=600))["choices"][0]["message"]["content"]


def png_bytes(im):
    buf = io.BytesIO()
    im.save(buf, "PNG")
    return buf.getvalue()


def main():
    model, d = sys.argv[1], sys.argv[2]
    for p in sorted(glob.glob(os.path.join(d, "*.png"))):
        t = time.time()
        if CROP:
            im = Image.open(p).convert("RGB")
            # 2 つの答えをつなぐ。どちらかで hidden: true なら、score.py は隠れと数える
            parts = []
            for where, box in CROPS.items():
                png = png_bytes(im.crop(box))
                a = ask(model, png, PROMPT_CROP.format(where=where))
                if VERIFY and '"hidden": true' in a.replace('"hidden":true', '"hidden": true'):
                    m = re.search(r'"where":\s*"([^"]*)"', a)
                    why = ask(model, png, PROMPT_VERIFY.format(text=m.group(1) if m else "")).strip()
                    # A（キャラが隠している）でなければ、隠れなしに書き換える
                    if not why.startswith("A"):
                        a = a.replace('"hidden": true', '"hidden": false').replace('"hidden":true', '"hidden": false')
                    a += f" 聞き直し: {why}"
                parts.append(f"{where}: {a}")
            ans = "\n".join(parts)
        else:
            ans = ask(model, open(p, "rb").read(), PROMPT)
        print(f"{os.path.basename(p)[:3]}\t{time.time() - t:.1f}\t{json.dumps(ans, ensure_ascii=False)}", flush=True)


if __name__ == "__main__":
    main()
