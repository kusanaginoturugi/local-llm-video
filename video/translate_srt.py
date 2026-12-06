#!/usr/bin/env python3
"""字幕を手元の PLaMo 3 Translate 0.8B で英語に訳し、YouTube 用の英語字幕（SRT）を作る。

  python3 video/translate_srt.py           # いちばん新しい回
  EPISODE=ep11 python3 video/translate_srt.py
  python3 video/translate_srt.py --srt     # 訳し直さずに、subtitles_en.tsv から SRT だけ作り直す

1. 台本の各行（out/voice/timeline.tsv）を、用語集・話し手の説明・前の 3 行のやりとりを付けて PLaMo に訳させ、
   その回のフォルダの subtitles_en.tsv（no / speaker / ja / en）に書く。
   日本語が変わっていない行は訳し直さないので、手で直した訳は残る。
2. subtitles_en.tsv から out/video/subtitles.en.srt を作る（時刻は日本語の字幕と同じ）。

0.8B は数字の多い文を取り違える（「100 万トークンあたり 1.5 ドル」→「$100,000 per token」、2026-12-06）。
訳したあとは、エージェントが全行を日本語と見比べて subtitles_en.tsv を直す（AGENTS.md の「英語字幕」）。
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
MODEL = os.environ.get("TRANSLATE_MODEL", "plamo-3-translate-0.8b")
TIMELINE = os.path.join(episode.VOICE_OUT, "timeline.tsv")
TSV = episode.path("subtitles_en.tsv")
SRT = os.path.join(episode.VIDEO_OUT, "subtitles.en.srt")
HISTORY = 3  # 前の何行のやりとりを一緒に渡すか（言い回しと用語をそろえる）

# 話し手の説明（PLaMo の context に入れる。口調が乱暴になりすぎないように。characters.md から）
SPEAKER = {
    "めたん": "四国めたん（17 歳の高校生。タメ口だが一人称は「わたくし」。説明役）",
    "ずんだもん": "ずんだもん（ずんだ餅の精のマスコット。語尾は「のだ」。子どもっぽいが乱暴ではない）",
    "つむぎ": "春日部つむぎ（18 歳のギャル。一人称は「あーし」。くだけた話し方）",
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


def translate(text, speaker, history, glossary):
    messages = []
    for ja, en in history[-HISTORY:]:
        messages += [{"role": "user", "content": ja}, {"role": "assistant", "content": en}]
    messages.append({"role": "user", "content": text})
    context = f"解説動画『ローカル LLM で遊ぼう』の会話。この行の話し手は{SPEAKER.get(speaker, speaker)}。"
    body = {"model": MODEL, "temperature": 0, "max_tokens": 600, "messages": messages,
            "chat_template_kwargs": {"target_lang": "en", "source_lang": "ja", "context": context, "glossary": glossary}}
    req = urllib.request.Request(f"{LLM}/v1/chat/completions", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as res:
        return json.load(res)["choices"][0]["message"]["content"].strip()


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
        for r in timeline:
            old = rows.get(r["no"])
            if not (old and old["ja"] == r["text"] and old["en"]):  # 日本語が変わった行と、まだ訳していない行だけ訳す
                rows[r["no"]] = {"no": r["no"], "speaker": r["speaker"], "ja": r["text"],
                                 "en": translate(r["text"], r["speaker"], history, glossary)}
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
