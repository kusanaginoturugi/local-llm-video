#!/usr/bin/env python3
"""英語字幕の訳を 3 モデルで作り、訳が割れた行だけを見ればよいかを測る（ep10）。

  python3 video/translate_bench/bench.py translate plamo-3-translate-0.8b
  python3 video/translate_bench/bench.py translate Hy-MT3-7B
  python3 video/translate_bench/bench.py translate translategemma-12b
  python3 video/translate_bench/bench.py score

translate: ep10 の 92 行を、そのモデルの頼み方で訳し、translate_bench/<モデル>.tsv（no / en）に書く。
score: 3 つの訳を bge-m3 で埋め込み、行ごとに、いちばん離れた 2 つの訳の近さ（コサイン類似度）を出す。
  近さの低い順（割れている順）に並べ、PLaMo の意味の間違い（MEANING_ERRORS）が上位何行に入るかを見る。
  日本語と英語で数字が合わない行にも印を付ける。

LLM は llama-server（既定 http://127.0.0.1:8080、LLM_URL で変える）。温度は 0。
"""
import csv
import json
import math
import os
import re
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
os.environ.setdefault("EPISODE", "ep10")
sys.path.insert(0, os.path.dirname(HERE))
import translate_srt  # noqa: E402  video/translate_srt.py（PLaMo の頼み方と用語集）

LLM = os.environ.get("LLM_URL", "http://127.0.0.1:8080")
MODELS = ["plamo-3-translate-0.8b", "Hy-MT3-7B", "translategemma-12b"]
EMBED = os.environ.get("EMBED_MODEL", "bge-m3")

# PLaMo の訳（ep10）のうち、意味が変わっていた行。2026-12-06 に Claude Code が 92 行を見比べて付けた（notes.md）
MEANING_ERRORS = {7, 14, 28, 33, 36, 41, 46, 51, 56, 60, 65, 79, 83, 84, 85}

TG_PROMPT = ("You are a professional Japanese (ja) to English (en) translator. Your goal is to accurately convey the meaning "
             "and nuances of the original Japanese text while adhering to English grammar, vocabulary, and cultural "
             "sensitivities.\nProduce only the English translation, without any additional explanations or commentary. "
             "Please translate the following Japanese text into English:\n\n\n{text}")


def post(path, body):
    req = urllib.request.Request(f"{LLM}{path}", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=3600) as res:
        return json.load(res)


def chat(model, prompt):
    r = post("/v1/chat/completions", {"model": model, "temperature": 0, "max_tokens": 600,
                                      "messages": [{"role": "user", "content": prompt}]})
    return r["choices"][0]["message"]["content"].strip()


def hy_prompt(text, speaker, prev, glossary):
    """モデルカードの「用語（Terminology）」と「背景情報（Structured Data 2）」の形を合わせたもの。"""
    terms = "\n".join(f"{t['source']} translates to {t['target']}" for t in glossary)
    background = (f"A conversation from the explainer video series \"Let's Play with Local LLMs\". "
                  f"The speaker of this line is {speaker}. Previous lines: " + " / ".join(prev[-3:]))
    return (f"Reference the following translations:\n{terms}\n\n[Background Information]\n{background}\n\n"
            "Please translate the following text into English, taking the provided background information into "
            "consideration. Note that you must ONLY output the translated result without any additional explanation.\n\n"
            f"[Source Text]\n{text}")


def loaded_others(model):
    with urllib.request.urlopen(f"{LLM}/v1/models", timeout=30) as res:
        return [m["id"] for m in json.load(res)["data"] if m["id"] != model and m["status"]["value"] != "unloaded"]


def unload_others(model):
    """ほかのモデルを下ろし、下りきるまで待つ（下ろした直後に載せると、VRAM がまだ空かずに 12B が載らなかった）。"""
    for m in loaded_others(model):
        post("/models/unload", {"model": m})
    for _ in range(60):
        if not loaded_others(model):
            break
        time.sleep(1)
    time.sleep(3)


def translate(model):
    with open(translate_srt.TIMELINE, newline="") as f:
        timeline = list(csv.DictReader(f, delimiter="\t"))
    glossary = translate_srt.load_glossary()
    unload_others(model)
    out, history, prev = [], [], []
    for r in timeline:
        if model.startswith("plamo"):
            en = translate_srt.translate(r["text"], r["speaker"], history, glossary, model=model)
        elif model.startswith("Hy-MT"):
            en = chat(model, hy_prompt(r["text"], translate_srt.SPEAKER.get(r["speaker"], r["speaker"]), prev, glossary))
        else:
            en = chat(model, TG_PROMPT.format(text=r["text"]))
        history.append((r["text"], en))
        prev.append(r["text"])
        out.append((r["no"], en.replace("\t", " ").replace("\n", " ")))
        print(f"\r{r['no']} / {timeline[-1]['no']}", end="", file=sys.stderr)
    path = os.path.join(HERE, f"{model}.tsv")
    with open(path, "w") as f:
        f.write("no\ten\n" + "".join(f"{no}\t{en}\n" for no, en in out))
    print(f"\n{path}", file=sys.stderr)


def load(model):
    with open(os.path.join(HERE, f"{model}.tsv"), newline="") as f:
        return {int(r["no"]): r["en"] for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)}


def embed(texts):
    r = post("/v1/embeddings", {"model": EMBED, "input": texts})
    return [d["embedding"] for d in sorted(r["data"], key=lambda d: d["index"])]


def cos(a, b):
    return sum(x * y for x, y in zip(a, b)) / math.sqrt(sum(x * x for x in a) * sum(y * y for y in b))


NUM = re.compile(r"\d+(?:\.\d+)?")


def numbers_differ(ja, en):
    """日本語と英語で、出てくる数字の集まりが違うか（「100 万」→「million」は 100 を million と見なす）。"""
    j = set(NUM.findall(ja.replace("万", "").replace(",", "")))
    e = set(NUM.findall(en.replace(",", "")))
    if "million" in en.lower():
        e.add("100")
    return j != e


def score():
    with open(translate_srt.TIMELINE, newline="") as f:
        ja = {int(r["no"]): r["text"] for r in csv.DictReader(f, delimiter="\t")}
    tr = {m: load(m) for m in MODELS}
    nos = sorted(ja)
    unload_others(EMBED)
    vecs = {m: dict(zip(nos, embed([tr[m][n] for n in nos]))) for m in MODELS}
    rows = []
    for n in nos:
        sims = [cos(vecs[a][n], vecs[b][n]) for i, a in enumerate(MODELS) for b in MODELS[i + 1:]]
        plamo_vs = [cos(vecs[MODELS[0]][n], vecs[m][n]) for m in MODELS[1:]]
        rows.append((n, min(sims), max(plamo_vs), numbers_differ(ja[n], tr[MODELS[0]][n])))
    for name, key in [("いちばん離れた 2 つの近さ", 1), ("PLaMo とほかの 2 つのうち近いほうとの近さ", 2)]:
        ranked = sorted(rows, key=lambda r: r[key])
        print(f"■ {name} の低い順")
        for k in (10, 20, 30, 40):
            top = {r[0] for r in ranked[:k]}
            print(f"  上位 {k} 行に入った意味の間違い: {len(top & MEANING_ERRORS)}/{len(MEANING_ERRORS)}")
        flagged = {r[0] for r in rows if r[3]}
        for k in (20, 30):
            top = {r[0] for r in ranked[:k]} | flagged
            print(f"  上位 {k} 行 ＋ 数字の合わない行（計 {len(top)} 行）: {len(top & MEANING_ERRORS)}/{len(MEANING_ERRORS)}")
        print("  意味の間違いの順位: " + ", ".join(f"{n}→{[r[0] for r in ranked].index(n) + 1}" for n in sorted(MEANING_ERRORS)))
    print(f"数字の合わない行（PLaMo）: {sorted(r[0] for r in rows if r[3])}")


if __name__ == "__main__":
    {"translate": lambda: translate(sys.argv[2]), "score": score}[sys.argv[1]]()
