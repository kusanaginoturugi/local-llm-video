#!/usr/bin/env python3
"""字幕を手元の Hy-MT3-7B で英語に訳し、YouTube 用の英語字幕（SRT）を作る。

  python3 video/translate_srt.py           # いちばん新しい回
  EPISODE=ep11 python3 video/translate_srt.py
  python3 video/translate_srt.py --srt     # 訳し直さずに、subtitles_en.tsv から SRT だけ作り直す

1. 台本の各行（out/voice/timeline.tsv）を、用語集・話し手の説明・前の 3 行を付けて訳させ、
   その回のフォルダの subtitles_en.tsv（no / speaker / ja / en）に書く。
   日本語が変わっていない行は訳し直さないので、手で直した訳は残る。
2. subtitles_en.tsv から out/video/subtitles.en.srt を作る（時刻は日本語の字幕と同じ）。

ep10 で PLaMo 3 Translate 0.8B と比べ、意味の間違いが 15 行から 9 行に減ったので Hy-MT3-7B にした
（video/translate_bench/notes.md）。TRANSLATE_MODEL=plamo-3-translate-0.8b で PLaMo にも戻せる。
訳したあとは video/review_en.py で怪しい行を挙げさせ、エージェントがその行だけ確かめて subtitles_en.tsv を直す。
用語集はシリーズ共通の video/glossary_en.tsv と、その回の glossary_en.tsv（あれば）。

LLM は llama-server（既定 http://127.0.0.1:8080、LLM_URL で変える）の /v1/chat/completions に送る。
"""
import argparse
import csv
import json
import os
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import episode  # noqa: E402

LLM = os.environ.get("LLM_URL", "http://127.0.0.1:8080")
MODEL = os.environ.get("TRANSLATE_MODEL", "Hy-MT3-7B")
TIMELINE = os.path.join(episode.VOICE_OUT, "timeline.tsv")
TSV = episode.path("subtitles_en.tsv")
SRT = os.path.join(episode.VIDEO_OUT, "subtitles.en.srt")
HISTORY = 3  # 前の何行を一緒に渡すか（話し手と用語をそろえる）

# 話し手の説明（PLaMo の context に入れる。口調が乱暴になりすぎないように。characters.md から）
SPEAKER = {
    "めたん": "四国めたん（17 歳の高校生。タメ口だが一人称は「わたくし」。説明役）",
    "ずんだもん": "ずんだもん（ずんだ餅の精のマスコット。語尾は「のだ」。子どもっぽいが乱暴ではない）",
    "つむぎ": "春日部つむぎ（18 歳のギャル。一人称は「あーし」。くだけた話し方）",
}

# Hy-MT3 用（英語の頼み方に入れる）。「のだ」と書くと「no da」を訳に混ぜたので、語尾は書かない（2026-12-06）
SPEAKER_EN = {
    "めたん": "Shikoku Metan, a 17-year-old high school girl who explains things; casual but a little refined",
    "ずんだもん": "Zundamon, a small mascot fairy of zunda mochi; childlike but polite, not rude",
    "つむぎ": "Kasukabe Tsumugi, an 18-year-old gyaru; very casual",
}


def load_glossary():
    terms = []
    for path in (os.path.join(HERE, "glossary_en.tsv"), episode.path("glossary_en.tsv")):
        if os.path.exists(path):
            with open(path, newline="") as f:
                terms += [{"source": r["ja"], "target": r["en"]} for r in csv.DictReader(f, delimiter="\t")]
    if episode.NUMBER:
        terms.append({"source": f"第{episode.NUMBER}弾", "target": f"Episode {episode.NUMBER}"})
    return terms


def names(glossary):
    """字幕の頭に付ける話し手の英語名（用語集から。なければ日本語のまま）。"""
    return {t["source"]: t["target"] for t in glossary}


def translate(text, speaker, history, glossary, model=None):
    m = model or MODEL
    if m.startswith("plamo"):
        return translate_plamo(text, speaker, history, glossary, model=m)
    return translate_hy(text, speaker, history, glossary, model=m)


def post_chat(body):
    req = urllib.request.Request(f"{LLM}/v1/chat/completions", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as res:
        return json.load(res)["choices"][0]["message"]["content"].strip()


def translate_hy(text, speaker, history, glossary, model=None):
    """モデルカードの「用語（Terminology）」と「背景情報（Structured Data 2）」の形を合わせた頼み方。system はなし。"""
    terms = "\n".join(f"{t['source']} translates to {t['target']}" for t in glossary)
    background = (f"A conversation from the explainer video series \"Let's Play with Local LLMs\". "
                  f"The speaker of this line is {SPEAKER_EN.get(speaker, speaker)}. Previous lines: "
                  + " / ".join(ja for ja, _ in history[-HISTORY:]))
    prompt = (f"Reference the following translations:\n{terms}\n\n[Background Information]\n{background}\n\n"
              "Please translate the following text into English, taking the provided background information into "
              "consideration. Note that you must ONLY output the translated result without any additional explanation.\n\n"
              f"[Source Text]\n{text}")
    return post_chat({"model": model or MODEL, "temperature": 0, "max_tokens": 600,
                      "messages": [{"role": "user", "content": prompt}]})


def translate_plamo(text, speaker, history, glossary, model=None):
    messages = []
    for ja, en in history[-HISTORY:]:
        messages += [{"role": "user", "content": ja}, {"role": "assistant", "content": en}]
    messages.append({"role": "user", "content": text})
    context = f"解説動画『ローカル LLM で遊ぼう』の会話。この行の話し手は{SPEAKER.get(speaker, speaker)}。"
    return post_chat({"model": model or MODEL, "temperature": 0, "max_tokens": 600, "messages": messages,
                      "chat_template_kwargs": {"target_lang": "en", "source_lang": "ja", "context": context,
                                               "glossary": glossary}})


def load_tsv():
    if not os.path.exists(TSV):
        return {}
    with open(TSV, newline="") as f:
        return {r["no"]: r for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)}


def write_srt(rows, timeline, glossary):
    def ts(t):
        ms = round(float(t) * 1000)
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    en_name = names(glossary)
    os.makedirs(os.path.dirname(SRT), exist_ok=True)
    with open(SRT, "w") as f:
        for i, r in enumerate(timeline, 1):
            en = rows[r["no"]]["en"]
            f.write(f"{i}\n{ts(r['start'])} --> {ts(r['end'])}\n{en_name.get(r['speaker'], r['speaker'])}: {en}\n\n")
    return SRT


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--srt", action="store_true", help="訳し直さずに、subtitles_en.tsv から SRT だけ作る")
    args = ap.parse_args()
    with open(TIMELINE, newline="") as f:
        timeline = list(csv.DictReader(f, delimiter="\t"))
    glossary = load_glossary()
    rows = load_tsv()
    if not args.srt:
        history, done = [], 0
        # 台本に行を足して番号がずれても、同じ話し手・同じ日本語の行は前の訳（手で直した訳も）を使う
        by_text = {(o["speaker"], o["ja"]): o for o in list(rows.values())}
        for r in timeline:
            old = rows.get(r["no"])
            if not (old and old["ja"] == r["text"]) and (r["speaker"], r["text"]) in by_text:
                old = rows[r["no"]] = {**by_text[(r["speaker"], r["text"])], "no": r["no"]}
            if not (old and old["ja"] == r["text"] and old["en"]):  # 日本語が変わった行と、まだ訳していない行だけ訳す
                en = translate(r["text"], r["speaker"], history, glossary).replace("\t", " ").replace("\n", " ")
                rows[r["no"]] = {"no": r["no"], "speaker": r["speaker"], "ja": r["text"], "en": en}
                done += 1
            history.append((r["text"], rows[r["no"]]["en"]))
            print(f"\r{r['no']} / {timeline[-1]['no']}", end="", file=sys.stderr)
        print(f"\r訳した行: {done} / {len(timeline)}（{MODEL}）", file=sys.stderr)
        # タブでつないでそのまま書く（引用符をエスケープしないので、手で直しやすい。訳に TAB や改行は入れない）
        with open(TSV, "w") as f:
            f.write("no\tspeaker\tja\ten\n")
            for r in timeline:
                row = rows[r["no"]]
                f.write("\t".join(row[k].replace("\t", " ").replace("\n", " ") for k in ("no", "speaker", "ja", "en")) + "\n")
        print(TSV, file=sys.stderr)
    missing = [r["no"] for r in timeline if not rows.get(r["no"], {}).get("en")]
    if missing:
        sys.exit(f"訳のない行があります: {','.join(missing)}（--srt なしで動かす）")
    print(write_srt(rows, timeline, glossary))


if __name__ == "__main__":
    main()
