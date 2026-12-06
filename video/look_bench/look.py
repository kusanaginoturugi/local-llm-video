#!/usr/bin/env python3
"""静止画ごとに、キャラに隠れて読めないスライドの文字があるかを手元の LLM に聞く。結果は TSV で標準出力へ。"""
import base64, glob, json, os, sys, time, urllib.request
MODEL = sys.argv[1]
D = sys.argv[2]
PROMPT = """これは解説動画の1コマです。画面の下の左右に女の子のキャラクター（ピンクの髪・緑の髪・茶色の髪）が立ち、下の中央に字幕の箱があります。
上のスライド（表・グラフ・写真の説明文・見出しなど）の文字で、キャラクターの体や髪に重なって一部が隠れ、読めなくなっているものはありますか。
字幕の箱の中の文字は対象外です。
JSON だけで答えてください：{"hidden": true または false, "where": "隠れている文字（見えている部分）と、どのキャラか"}"""
for p in sorted(glob.glob(os.path.join(D, "*.png"))):
    img = base64.b64encode(open(p, "rb").read()).decode()
    # 考える部分は切る。gemma-4-12B は考えが堂々めぐりして、4096 トークンでも答えを書かずに終わった（2026-12-06）
    body = {"model": MODEL, "temperature": 0, "max_tokens": 800, "chat_template_kwargs": {"enable_thinking": False},
            "messages": [{"role": "user", "content": [
                {"type": "image_url", "image_url": {"url": "data:image/png;base64," + img}},
                {"type": "text", "text": PROMPT}]}]}
    t = time.time()
    req = urllib.request.Request("http://127.0.0.1:8080/v1/chat/completions", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    ans = json.load(urllib.request.urlopen(req, timeout=600))["choices"][0]["message"]["content"]
    print(f"{os.path.basename(p)[:3]}\t{time.time()-t:.1f}\t{json.dumps(ans, ensure_ascii=False)}", flush=True)
