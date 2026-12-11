#!/usr/bin/env python3
"""音声認識モデルの聞き取り比べ（第12弾「音声認識ガチバトル」の題材）。記録は voice/asr_bench/notes.md。

  python3 voice/asr_bench.py refs                  # 全回の合成した行を集める → voice/asr_bench/refs.tsv と 16kHz の wav
  python3 voice/asr_bench.py run haas [--device cpu] [--limit 20]
                                                   # 書き取らせて時間とメモリを測る → voice/asr_bench/<モデル>.<device>.tsv と .json
  python3 voice/asr_bench.py score                 # 点数をつける（VOICEVOX ENGINE が要る。カナ CER のため）

正解は台本の字（script.tsv）と、合成したときの読み（out/voice/NNN_*.json の kana）。お囃子と歌の行は飛ばす。
各回の声は先に合成しておく（EPISODE=ep01 python3 voice/synth.py）。
Kanaria と Transcribe 2.0 Nano は .venv-asr の Python で動かす（notes.md の「環境」）。
"""
import argparse
import csv
import json
import os
import re
import subprocess
import sys
import threading
import time
import unicodedata
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import synth  # noqa: E402

BENCH = os.path.join(HERE, "asr_bench")
WORK = os.path.join(BENCH, "out")        # 16kHz の wav と、モデルの生の出力（git 管理外）
WAV16 = os.path.join(WORK, "wav16")
REFS = os.path.join(BENCH, "refs.tsv")
VENV_PY = os.path.join(ROOT, ".venv-asr", "bin", "python")
SPEECH = os.path.expanduser(os.environ.get("SPEECH_BIN", "~/.local/bin/speech"))
WHISPER_MODEL = os.path.expanduser(os.environ.get("WHISPER_MODEL", os.path.join(HERE, "asr_bench", "out", "models", "ggml-large-v3.bin")))

# モデルの名前 → 動かし方
MODELS = {
    "haas": {"kind": "speech", "name": "haas-ja-v1.0"},
    "parakeet": {"kind": "speech", "name": "parakeet-tdt_ctc-0.6b-ja"},
    "qwen3asr": {"kind": "speech", "name": "qwen3-asr-1.7b"},
    "whisper": {"kind": "whisper"},
    "kanaria": {"kind": "venv", "worker": "kanaria"},
    "nano": {"kind": "venv", "worker": "nano"},
}


def episodes():
    d = os.path.join(ROOT, "episodes")
    return sorted(e for e in os.listdir(d) if re.fullmatch(r"(ep|sp)\d+", e))


def make_refs():
    os.makedirs(WAV16, exist_ok=True)
    rows = []
    for ep in episodes():
        voice = os.path.join(ROOT, "episodes", ep, "out", "voice")
        dpath = os.path.join(ROOT, "episodes", ep, "direction.tsv")
        sound = {d["no"] for d in synth.load_tsv(dpath) if d.get("sound")} if os.path.exists(dpath) else set()
        for r in synth.load_tsv(os.path.join(ROOT, "episodes", ep, "script.tsv")):
            no = int(r["no"])
            base = os.path.join(voice, f"{no:03d}_{synth.SPEAKERS[r['speaker']]['slug']}")
            if r["no"] in sound:  # 声を合成せず音のファイルを鳴らす行（ep11 の 62 行目は YouTube の吹き替えを録ったもの）
                continue
            if not os.path.exists(base + ".json"):
                raise SystemExit(f"まだ合成していない行があります: {ep} {no}（EPISODE={ep} python3 voice/synth.py）")
            with open(base + ".json") as f:
                q = json.load(f)
            if not q["accent_phrases"]:
                continue
            with wave.open(base + ".wav", "rb") as w:
                sec = w.getnframes() / w.getframerate()
            out = os.path.join(WAV16, f"{ep}_{no:03d}.wav")
            if not os.path.exists(out):
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", base + ".wav", "-ar", "16000", "-ac", "1",
                                "-c:a", "pcm_s16le", out], check=True)
            rows.append({"id": f"{ep}_{no:03d}", "ep": ep, "no": no, "speaker": r["speaker"],
                         "sec": f"{sec:.2f}", "text": r["text"], "kana": q["kana"]})
        print(f"\r{ep} {len(rows)} 行", end="", file=sys.stderr)
    print(file=sys.stderr)
    with open(REFS, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} 行、{sum(float(r['sec']) for r in rows) / 60:.1f} 分 → {REFS}")


def load_refs():
    return synth.load_tsv(REFS)


class GpuPeak:
    """nvidia-smi で GPU 全体の使用量を 0.2 秒ごとに見て、始める前との差の最大を出す（MiB）。"""

    def __init__(self):
        self.base = self.read()
        self.peak = self.base
        self.proc = subprocess.Popen(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits",
                                      "-lms", "200"], stdout=subprocess.PIPE, text=True)
        self.thread = threading.Thread(target=self.watch, daemon=True)
        self.thread.start()

    @staticmethod
    def read():
        out = subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
                             capture_output=True, text=True, check=True).stdout
        return int(out.split()[0])

    def watch(self):
        for line in self.proc.stdout:
            if line.strip().isdigit():
                self.peak = max(self.peak, int(line))

    def stop(self):
        self.proc.terminate()
        self.proc.wait()
        return self.peak - self.base


def measure(cmd, stdout_path):
    """コマンドを流して (かかった秒, 最大 RSS の MiB, VRAM の最大の増分 MiB)。"""
    gpu = GpuPeak()
    t0 = time.monotonic()
    with open(stdout_path, "w") as out:
        p = subprocess.Popen(cmd, stdout=out)
        _, status, usage = os.wait4(p.pid, 0)
    sec = time.monotonic() - t0
    vram = gpu.stop()
    if os.waitstatus_to_exitcode(status) not in (0, 3):  # speech.cpp は、書き取りが長さの上限で止まると 3
        raise SystemExit(f"失敗しました（{os.waitstatus_to_exitcode(status)}）: {' '.join(cmd[:4])} …")
    return sec, usage.ru_maxrss / 1024, vram


def glossary(ep):
    """その回の用語集：シリーズ共通とその回の読みの辞書の (表記, 読み)。表記が固有名詞・専門用語の一覧になる。"""
    words = synth.load_tsv(os.path.join(HERE, "dict_common.tsv"))
    path = os.path.join(ROOT, "episodes", ep, "dict.tsv")
    if os.path.exists(path):
        words += synth.load_tsv(path)
    seen = {}
    for w in words:
        seen.setdefault(w["surface"], w["reading"])
    return list(seen.items())


def command(model, device, wavs, list_path, prompt=None):
    m = MODELS[model]
    if m["kind"] == "speech":
        extra = ["--prompt", prompt] if prompt else []
        return [SPEECH, "asr", m["name"], "--format", "json", "--language", "ja", "--device", device, *extra, *wavs]
    if m["kind"] == "whisper":
        cmd = ["whisper-cli", "-m", WHISPER_MODEL, "-l", "ja", "-nt", "-np", "-otxt", "-t", str(os.cpu_count() // 2)]
        cmd += ["--prompt", prompt] if prompt else []
        return cmd + (["-ng"] if device == "cpu" else []) + wavs
    if prompt:
        raise SystemExit(f"{model} はプロンプト（用語集）を受け取れません")
    with open(list_path, "w") as f:
        f.write("\n".join(wavs) + "\n")
    return [VENV_PY, os.path.join(BENCH, f"run_{m['worker']}.py"), "--device", device, list_path]


def parse(model, stdout_path, wavs):
    """モデルの出力を wav → 書き取り の辞書にする。"""
    kind = MODELS[model]["kind"]
    out = {}
    if kind == "whisper":
        for w in wavs:
            with open(w + ".txt") as f:
                out[w] = " ".join(f.read().split())
            os.remove(w + ".txt")
        return out
    with open(stdout_path) as f:
        for line in f:
            if kind == "speech":
                d = json.loads(line)
                out[d["file"]] = d["text"].strip()
            else:  # run_*.py は「wav<TAB>書き取り」
                w, _, text = line.rstrip("\n").partition("\t")
                out[w] = text.strip()
    return out


def run(model, device, limit, use_prompt):
    if model == "kanaria":
        device = "cpu"  # 配布元が CPU 向け（run_kanaria.py）
    refs = load_refs()[:limit] if limit else load_refs()
    wavs = [os.path.join(WAV16, r["id"] + ".wav") for r in refs]
    name = f"{model}.{device}" + (".prompt" if use_prompt else "")
    raw = os.path.join(WORK, name + ".out")
    lst = os.path.join(WORK, name + ".list")

    # 用語集を渡すときは、回ごとに語が変わるので回ごとに流す。渡さないときは全行を 1 回で
    groups = {}
    for r, w in zip(refs, wavs):
        groups.setdefault(r["ep"] if use_prompt else "", []).append(w)
    prompts = {ep: "、".join(s for s, _ in glossary(ep)) if use_prompt else None for ep in groups}

    # 読み込みの時間：短い 1 行だけ書き取らせた時間（モデルを読み込んで 1 行書くまで）。
    # 初めての 1 回はダウンロードや Vulkan のシェーダー作り（Haas で 12 秒）が入るので、2 回目を採る
    short = min(wavs, key=lambda w: float(next(r["sec"] for r in refs if r["id"] in w)))
    for _ in range(2):
        load_sec, _, _ = measure(command(model, device, [short], lst, next(iter(prompts.values()))), raw)
        parse(model, raw, [short])

    sec, rss, vram, heard = 0.0, 0.0, 0, {}
    for ep, ws in groups.items():
        s, r_, v = measure(command(model, device, ws, lst, prompts[ep]), raw)
        heard.update(parse(model, raw, ws))
        sec, rss, vram = sec + s, max(rss, r_), max(vram, v)
    audio = sum(float(r["sec"]) for r in refs)
    meta = {"model": model, "device": device, "prompt": use_prompt, "lines": len(refs), "audio_sec": round(audio, 1),
            "load_sec": round(load_sec, 2), "total_sec": round(sec, 1),
            "rtf": round(max(sec - load_sec * len(groups), 0) / audio, 4), "max_rss_mib": round(rss),
            "max_vram_mib": vram, "date": time.strftime("%Y-%m-%d")}
    if limit:
        name += f".limit{limit}"
    with open(os.path.join(BENCH, name + ".tsv"), "w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["id", "heard"])
        for r, wav in zip(refs, wavs):
            w.writerow([r["id"], heard.get(wav, "")])
    with open(os.path.join(BENCH, name + ".json"), "w") as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)
    print(json.dumps(meta, ensure_ascii=False))


# --- 点数 ---

def normalize(text):
    """voice/check.py と同じ：NFKC、小文字、カタカナをひらがなに、空白・句読点・記号を除く。"""
    text = unicodedata.normalize("NFKC", text).lower()
    text = "".join(chr(ord(c) - 0x60) if "ァ" <= c <= "ヶ" else c for c in text)
    return re.sub(r"[\s、。，．,.!?！？「」『』（）()…・:：;；\"'“”‘’〜~\-_/]", "", text)


def kana_only(kana):
    """VOICEVOX の AquesTalk 風の読みから、アクセントと区切りの記号を除く。"""
    return re.sub(r"['/_、,?？\s]", "", kana)


def edits(a, b):
    """編集距離（文字）。"""
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def align_case(text, ref, words):
    """英字の語の大文字・小文字を、台本と用語集の書き方にそろえる（Haas は「gpu」「llm」と小文字で書く。
    字の比較では同じでも、VOICEVOX は「gpu」を「グウ」と読むので、耳点で損をする）。"""
    spell = {w.lower(): w for w in re.findall(r"[A-Za-z][A-Za-z0-9.\-]*", ref) + [s for s, _ in words]}
    return re.sub(r"[A-Za-z][A-Za-z0-9.\-]*", lambda m: spell.get(m.group(0).lower(), m.group(0)), text)


def to_kana(text, words, cache, yomi=None):
    """書き取りを VOICEVOX でカナにする。合成したときと同じく、その行の読みの指定（direction.tsv の yomi）と
    その回の用語集（読みの辞書）を通してから読ませる（通さないと「llama.cpp」を VOICEVOX が自己流に読んで、正しく書き取ったのにずれる）。"""
    text = synth.apply_dict(text, yomi, words, [])
    if text not in cache:
        cache[text] = synth.make_query(text, {"id": 3, "speedScale": 1.0})["kana"] if text.strip() else ""
    return cache[text]


def post_dict(text, words):
    """後処理の辞書：書き取りの中の読み（カタカナかひらがな）を表記に戻す。長い読みから先に当てる。"""
    for surface, reading in sorted(words, key=lambda w: len(w[1]), reverse=True):
        hira = "".join(chr(ord(c) - 0x60) if "ァ" <= c <= "ヶ" else c for c in reading)
        text = text.replace(reading, surface).replace(hira, surface)
    return text


GROUPS = {  # 部門：行を選ぶ条件
    "めたん": lambda r, a, terms: r["speaker"] in ("めたん", "パソコンのめたん"),
    "ずんだもん": lambda r, a, terms: r["speaker"] in ("ずんだもん", "パソコンのずんだもん"),
    "つむぎ": lambda r, a, terms: r["speaker"] == "つむぎ",
    "英字": lambda r, a, terms: re.search(r"[A-Za-z]", r["text"]) is not None,
    "用語": lambda r, a, terms: bool(terms),
    "短い行": lambda r, a, terms: len(a) <= 5,
}


def score():
    refs = {r["id"]: r for r in load_refs()}
    gloss = {ep: glossary(ep) for ep in episodes()}
    yomi = {}  # 回 → 行番号 → その行の読みの指定
    for ep in episodes():
        dpath = os.path.join(ROOT, "episodes", ep, "direction.tsv")
        yomi[ep] = {d["no"]: d.get("yomi") for d in synth.load_tsv(dpath)} if os.path.exists(dpath) else {}
    cache_path = os.path.join(WORK, "kana_cache.json")
    cache = json.load(open(cache_path)) if os.path.exists(cache_path) else {}
    names = sorted(f[:-4] for f in os.listdir(BENCH)
                   if f.endswith(".tsv") and f not in ("refs.tsv", "score.tsv") and "limit" not in f
                   and not f.endswith(".lines.tsv"))
    table = []
    for name in names:
        rows = synth.load_tsv(os.path.join(BENCH, name + ".tsv"))
        meta_path = os.path.join(BENCH, name + ".json")
        meta = json.load(open(meta_path)) if os.path.exists(meta_path) else {}
        # プロンプトで渡した結果には、後処理の辞書も重ねた行だけ出す
        for post in ((False, True) if ".prompt" not in name else (True,)):
            tot = {k: 0 for k in ("c", "n", "k", "kn", "exact", "empty", "long", "term_ok", "term_n")}
            grp = {g: [0, 0] for g in GROUPS}
            detail = []
            lines = []  # 行ごとの点（rally.py が使う）
            for row in rows:
                ref = refs[row["id"]]
                words = gloss[ref["ep"]]
                heard = post_dict(row["heard"], words) if post else row["heard"]
                a, b = normalize(ref["text"]), normalize(heard)
                e = edits(a, b)
                ka = kana_only(ref["kana"])
                # 字が台本とまったく同じなら、聞き取りは完璧。カナのずれは VOICEVOX の読みの揺れ（訳、他など）なので数えない
                kb = ka if e == 0 else kana_only(to_kana(align_case(heard, ref["text"], words), words, cache,
                                                         yomi[ref["ep"]].get(str(int(ref["no"])))))
                terms = [normalize(s) for s, _ in words if normalize(s) and normalize(s) in a]
                tot["c"] += e
                tot["n"] += len(a)
                tot["k"] += edits(ka, kb)
                tot["kn"] += len(ka)
                tot["exact"] += a == b
                tot["empty"] += not b
                tot["long"] += len(b) > 2 * len(a) + 5
                tot["term_n"] += len(terms)
                tot["term_ok"] += sum(t in b for t in terms)
                for g, cond in GROUPS.items():
                    if cond(ref, a, terms):
                        grp[g][0] += e
                        grp[g][1] += len(a)
                detail.append((e / max(len(a), 1), ref["id"], ref["text"], heard))
                lines.append({"id": ref["id"], "n": len(a), "e": e, "kn": len(ka), "ke": edits(ka, kb),
                              "terms": len(terms), "term_ok": sum(t in b for t in terms),
                              "groups": ",".join(g for g, cond in GROUPS.items() if cond(ref, a, terms))})
            label = name + ("+後処理辞書" if post and ".prompt" not in name else "")
            rec = {"結果": label, "CER": f"{tot['c'] / tot['n']:.2%}", "カナCER": f"{tot['k'] / tot['kn']:.2%}",
                   "完全一致": f"{tot['exact']}/{len(rows)}", "用語": f"{tot['term_ok']}/{tot['term_n']}",
                   "空": tot["empty"], "長すぎ": tot["long"]}
            rec.update({f"CER:{g}": f"{c / n:.2%}" if n else "" for g, (c, n) in grp.items()})
            rec.update({k: meta.get(k, "") for k in ("load_sec", "rtf", "max_vram_mib", "max_rss_mib")})
            table.append(rec)
            with open(os.path.join(WORK, label + ".lines.tsv"), "w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=list(lines[0]), delimiter="\t", lineterminator="\n")
                w.writeheader()
                w.writerows(lines)
            if not post or ".prompt" in name:  # ずれの大きい行（珍回答の候補）
                with open(os.path.join(WORK, label + ".worst.txt"), "w") as f:
                    for ratio, i, t, h in sorted(detail, reverse=True)[:60]:
                        f.write(f"{i}  {ratio:.2f}\n  台本: {t}\n  聞こえ: {h}\n")
    with open(cache_path, "w") as f:
        json.dump(cache, f, ensure_ascii=False)
    with open(os.path.join(BENCH, "score.tsv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(table[0]), delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(table)
    for rec in table:
        print("  ".join(f"{k} {v}" for k, v in rec.items()))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("refs")
    p = sub.add_parser("run")
    p.add_argument("model", choices=list(MODELS))
    p.add_argument("--device", choices=["gpu", "cpu"], default="gpu")
    p.add_argument("--limit", type=int, help="先頭の何行だけで試す")
    p.add_argument("--prompt", action="store_true", help="その回の用語集をプロンプトで渡す（whisper と qwen3asr だけ）")
    sub.add_parser("score")
    args = ap.parse_args()
    if args.cmd == "refs":
        make_refs()
    elif args.cmd == "run":
        run(args.model, args.device, args.limit, args.prompt)
    else:
        score()


if __name__ == "__main__":
    main()
