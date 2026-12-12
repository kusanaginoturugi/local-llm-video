#!/usr/bin/env python3
"""6 体の声を Irodori-TTS v5 Small で作る（第12弾）。キャラと声の決めごとは characters.md、セリフは rally.md。

Irodori のリポジトリを uv で用意した環境の Python で動かす（notes.md の「Irodori」）:

  IRODORI=voice/asr_bench/out/Irodori-TTS
  $IRODORI/.venv/bin/python voice/asr_bench/irodori_voices.py audition --seeds 1,2,3,4
      # 声の候補：rally.md の「紹介のひとこと」を、キャラごとに seed を変えて作る → out/irodori/audition/<key>_seedN.wav
  $IRODORI/.venv/bin/python voice/asr_bench/irodori_voices.py audition --only haas --seeds 5,6

  $IRODORI/.venv/bin/python voice/asr_bench/irodori_voices.py lines
      # 決めた候補（PICKS）を参照音声にして、rally.md のキャラのセリフを全部作る → out/irodori/lines/

  $IRODORI/.venv/bin/python voice/asr_bench/irodori_voices.py batch jobs.tsv
      # voice/synth.py から呼ぶ。jobs.tsv（out<TAB>key<TAB>text）の行を、決めた声で作って out に 48kHz の wav で書く

Voice caption で作る声は seed ごとに別人になる。気に入った候補を決めたら、それを参照音声にしてほかのセリフを作る。
VOICEVOX ENGINE が GPU を 5GB 使っているので、モデルは bf16 で載せる（fp32 だと 12GB に収まらなかった）。
"""
import argparse
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
IRODORI = os.environ.get("IRODORI", os.path.join(HERE, "out", "Irodori-TTS"))
OUT = os.path.join(HERE, "out", "irodori")
sys.path.insert(0, IRODORI)

# characters.md の節の番号 → (キー, rally.md の絵文字)
CHARAS = {1: ("haas", "🏮"), 2: ("kanaria", "🧮"), 3: ("nano", "🔰"), 4: ("whisper", "🌹"), 5: ("parakeet", "🦜"), 6: ("qwen", "📿"),
          7: ("date", "🎬")}  # 7 は第14弾の吹替翻訳家（ASR ではない）


PICKS = {"haas": 2, "kanaria": 4, "nano": 4, "whisper": 2, "parakeet": 3, "qwen": 1, "date": 2}  # 制作者が選んだ声の候補（2026-12-11）


def ref_wav(key):
    """決めた声の参照音声。PICKS の候補（out/irodori/audition/）を FLAC にして voices/ に置いてある（git 管理。別の PC でも同じ声になる）"""
    return os.path.join(HERE, "voices", f"{key}.flac")


def captions():
    """characters.md から、キャラごとの Voice caption と Style caption"""
    text = open(os.path.join(HERE, "characters.md"), encoding="utf-8").read()
    out = {}
    for m in re.finditer(r"(?ms)^## (\d)\. .*?(?=^## |\Z)", text):
        key = CHARAS[int(m.group(1))][0]
        voice = re.search(r"Voice caption：`([^`]+)`", m.group(0)).group(1)
        style = re.search(r"Style caption：`([^`]+)`", m.group(0)).group(1)
        out[key] = (voice, style)
    return out


def intro_lines():
    """rally.md の「紹介のひとこと」の 6 行（絵文字 → セリフ）"""
    text = open(os.path.join(HERE, "rally.md"), encoding="utf-8").read()
    block = re.search(r"紹介のひとこと.*?```text\n(.*?)```", text, re.S).group(1)
    emoji = {e: k for k, e in CHARAS.values()}
    out = {emoji[line.split(" ", 1)[0]]: line.split(" ", 1)[1] for line in block.strip().splitlines()}
    # rally.md（第12弾）に出ないキャラは、characters.md の節の「紹介のひとこと」
    chars = open(os.path.join(HERE, "characters.md"), encoding="utf-8").read()
    for m in re.finditer(r"(?ms)^## (\d)\. .*?(?=^## |\Z)", chars):
        key = CHARAS[int(m.group(1))][0]
        if key not in out and (b := re.search(r"紹介のひとこと.*?```text\n(.*?)```", m.group(0), re.S)):
            out[key] = b.group(1).strip()
    return out


def rally_lines():
    """rally.md の ```text の中の、キャラのセリフ（絵文字で始まる行）を出てくる順に。[(節の見出し, キー, セリフ)]"""
    emoji = {e: k for k, e in CHARAS.values()}
    out, head = [], ""
    for block in re.split(r"(?m)^```", open(os.path.join(HERE, "rally.md"), encoding="utf-8").read()):
        if block.startswith("text\n"):
            for line in block[5:].splitlines():
                e, _, text = line.partition(" ")
                if e in emoji:
                    out.append((head, emoji[e], text))
        else:
            heads = re.findall(r"(?m)^#+ (.+)$", block)
            head = heads[-1] if heads else head
    return out


def runtime():
    from irodori_tts.inference_runtime import InferenceRuntime, RuntimeKey, default_runtime_device, download_hf_checkpoint
    ckpt = download_hf_checkpoint("Aratako/Irodori-TTS-v5-Small")
    return InferenceRuntime.from_key(RuntimeKey(checkpoint=str(ckpt), model_device=default_runtime_device(),
                                                model_precision="bf16"))


def audition(args):
    from irodori_tts.inference_runtime import SamplingRequest, save_wav
    caps, lines = captions(), intro_lines()
    keys = args.only.split(",") if args.only else list(caps)
    seeds = [int(s) for s in args.seeds.split(",")]
    rt = runtime()
    d = os.path.join(OUT, "audition")
    for key in keys:
        voice, style = caps[key]
        voice = args.voice_caption or voice
        for seed in seeds:
            res = rt.synthesize(SamplingRequest(text=lines[key], voice_caption=voice, style_caption=style, seed=seed),
                                log_fn=None)
            path = save_wav(os.path.join(d, f"{key}{'_' + args.tag if args.tag else ''}_seed{seed}.wav"), res.audio, res.sample_rate)
            print(f"{path}  {res.audio.shape[-1] / res.sample_rate:.1f} 秒", flush=True)


def lines(args):
    """決めた声（PICKS の候補）を参照音声にして、rally.md のセリフを全部作る → out/irodori/lines/NNN_<key>.wav と index.tsv"""
    from irodori_tts.inference_runtime import SamplingRequest, save_wav
    caps = captions()
    only = args.only.split(",") if args.only else None
    rt = runtime()
    d = os.path.join(OUT, "lines" + (f"_{args.tag}" if args.tag else ""))
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "index.tsv"), "w", encoding="utf-8") as idx:
        idx.write("no\tkey\tsection\ttext\n")
        for i, (head, key, text) in enumerate(rally_lines(), 1):
            if only and key not in only:
                continue
            if args.plain:  # 間延びするタグを外す・弱める（聞き比べ用）
                text = re.sub(r"</?(slow|whisper)>", "", text).replace("[long breathy sigh]", "[sigh]")
            ref = ref_wav(key)
            style = args.style_caption or caps[key][1]
            res = rt.synthesize(SamplingRequest(text=text, ref_wav=ref, style_caption=style, seed=args.seed),
                                log_fn=None)
            path = save_wav(os.path.join(d, f"{i:03d}_{key}.wav"), res.audio, res.sample_rate)
            idx.write(f"{i:03d}\t{key}\t{head}\t{text}\n")
            print(f"{path}  {res.audio.shape[-1] / res.sample_rate:.1f} 秒", flush=True)


def batch(args):
    """voice/synth.py から呼ぶ。決めた声（PICKS の候補を参照音声に）と Style caption で、jobs の行を作る。
    seed は lines と同じ 1 にそろえる（rally.md のセリフで聞いて決めた声のまま）"""
    import csv
    from irodori_tts.inference_runtime import SamplingRequest, save_wav
    with open(args.jobs, encoding="utf-8") as f:
        jobs = list(csv.reader(f, delimiter="\t"))
    caps = captions()
    rt = runtime()
    for out, key, text in jobs:
        ref = ref_wav(key)
        if not os.path.exists(ref):
            raise SystemExit(f"参照音声がありません: {ref}（audition --only {key} --seeds {PICKS[key]} で作り、FLAC にして置く）")
        res = rt.synthesize(SamplingRequest(text=text, ref_wav=ref, style_caption=caps[key][1], seed=args.seed),
                            log_fn=None)
        save_wav(out, res.audio, res.sample_rate)
        print(f"{os.path.basename(out)}  {res.audio.shape[-1] / res.sample_rate:.1f} 秒", flush=True)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("audition")
    p.add_argument("--seeds", default="1,2,3,4")
    p.add_argument("--only", help="haas,kanaria,nano,whisper,parakeet,qwen のうち、カンマ区切り")
    p.add_argument("--voice-caption", help="characters.md の Voice caption の代わりに試す（--only と使う）")
    p.add_argument("--tag", help="ファイル名に付ける印（例：low → kanaria_low_seed1.wav）")
    p = sub.add_parser("lines")
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--only", help="作るキャラ（カンマ区切り）")
    p.add_argument("--style-caption", help="characters.md の Style caption の代わりに試す（--only と使う）")
    p.add_argument("--plain", action="store_true", help="<slow>・<whisper> を外し、[long breathy sigh] を [sigh] にする")
    p.add_argument("--tag", help="出力先を out/irodori/lines_<tag>/ にする（聞き比べ用）")
    p = sub.add_parser("batch")
    p.add_argument("jobs", help="out<TAB>key<TAB>text の TSV")
    p.add_argument("--seed", type=int, default=1)
    args = ap.parse_args()
    {"audition": audition, "lines": lines, "batch": batch}[args.cmd](args)


if __name__ == "__main__":
    main()
