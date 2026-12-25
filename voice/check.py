#!/usr/bin/env python3
"""合成した声が台本どおりに読めているかを確かめる。見方は 3 つある。

  python3 voice/check.py --kana     # 合成した読み（カナ）を全行出す。読み違いは、まずここで字で探す
  python3 voice/check.py            # 文字起こしして、台本との似ている度合いが低い行から 20 行を表示
  python3 voice/check.py --llm nemetron-bolt --only 75  # 台本だけで別に読ませ、合成カナと違う語を出す
  python3 voice/check.py --all      # 文字起こしの全行を表示
  python3 voice/check.py --only 33  # 指定した行だけ（--kana と一緒にも使える）

文字起こしには、同じ字の読み違いが見えない。「5分の1」を「ゴフンノイチ」と読んでも、書き取りは「5分の1」に戻って、
台本とぴったり合ってしまう。だから先に --kana で読みを全行見る。文字起こしは、聞き間違えやすい言い回し
（「Qwen 3」が「クエン酸」に聞こえる、など）を探すのに使う。

--kana が出すのは、合成したときに保存したクエリ（out/voice/NNN_*.json）の読み。いまの辞書と読みの指定でクエリを
作り直して比べ、違う行には「※合成し直し」と付ける（辞書を直したあと synth.py --only で合成し直すのを忘れないように）。
比べるのに VOICEVOX ENGINE が要る。

文字起こしは、音声入力で常駐している Haas の whisper-server 互換の口（http://127.0.0.1:7860/inference）に送る。
ASR_URL で変えられる（OpenAI 互換の /v1/audio/transcriptions でもよい）。ffmpeg が要る。
英単語をカタカナで書き取るなど、読み間違いでなくてもずれは出るので、上から耳で確かめる。
お囃子と歌の行は、どちらの見方でも飛ばす。
"""
import argparse
import difflib
import json
import os
import re
import subprocess
import sys
import tempfile
import unicodedata
import urllib.request
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import episode  # noqa: E402
import synth  # noqa: E402

ASR = os.environ.get("ASR_URL", "http://127.0.0.1:7860/inference")


def normalize(text):
    """空白・句読点・記号を除き、全角英数を半角に、カタカナをひらがなにそろえて比べやすくする
    （「けち」を「ケチ」と書き取っただけで、ずれの大きい行に並ばないように）。"""
    text = unicodedata.normalize("NFKC", text).lower()
    text = "".join(chr(ord(c) - 0x60) if "ァ" <= c <= "ヶ" else c for c in text)
    return re.sub(r"[\s、。，．,.!?！？「」『』（）()…・:：;；\"'“”‘’〜~\-_/]", "", text)


def transcribe(wav):
    """16kHz モノラルに変換して、文字起こしのサーバーに送る。"""
    with tempfile.TemporaryDirectory() as tmp:
        mono = os.path.join(tmp, "in.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-ar", "16000", "-ac", "1", mono], check=True)
        boundary = uuid.uuid4().hex
        with open(mono, "rb") as f:
            audio = f.read()
        parts = []
        for name, value in (("language", "ja"), ("response_format", "text")):
            parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"{name}\"\r\n\r\n{value}\r\n".encode())
        parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"in.wav\"\r\n"
                     "Content-Type: audio/wav\r\n\r\n".encode() + audio + b"\r\n")
        body = b"".join(parts) + f"--{boundary}--\r\n".encode()
        req = urllib.request.Request(ASR, data=body, method="POST",
                                     headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
        with urllib.request.urlopen(req, timeout=120) as res:
            return res.read().decode().strip()


def spoken_lines(only):
    """声を合成した行の (行, 保存したクエリ, wav の場所)。お囃子と歌の行は、クエリの accent_phrases が空なので飛ばす（Irodori の行は残す）。"""
    out = []
    for r in synth.load_tsv(episode.path("script.tsv")):
        no = int(r["no"])
        if only is not None and no not in only:
            continue
        base = os.path.join(episode.VOICE_OUT, f"{no:03d}_{synth.SPEAKERS[r['speaker']]['slug']}")
        if not os.path.exists(base + ".json"):
            raise SystemExit(f"まだ合成していない行があります: {no}（先に voice/synth.py）")
        with open(base + ".json") as f:
            q = json.load(f)
        # Irodori の行（第12弾から）は読みのカナがないが、文字起こしでは比べる
        if q["accent_phrases"] or q.get("irodori"):
            out.append((r, q, base + ".wav"))
    return out


def current_kana(lines):
    """いまの辞書と読みの指定で作り直したクエリの読み（カナ）を、行ごとに返す。VOICEVOX ENGINE が要る。"""
    words = [(w["surface"], w["reading"]) for w in synth.load_tsv(episode.path("dict.tsv"))]
    common = [(w["surface"], w["reading"]) for w in synth.load_tsv(os.path.join(HERE, "dict_common.tsv"))]
    direction = {d["no"]: d for d in synth.load_tsv(episode.path("direction.tsv"))}
    styles = synth.style_ids()
    texts = {r["no"]: synth.apply_dict(r["text"], direction.get(r["no"], {}).get("yomi"), words, common) for r, _, _ in lines}
    if synth.mecari():
        synth.mecari().prefetch(texts.values())
    for r, q, _ in lines:
        d = direction.get(r["no"], {})
        # アクセントは、合成したときと同じほう（クエリの accent）で作り直して比べる
        yield r, q, synth.make_query(texts[r["no"]], synth.voice_for(r, direction, styles), d.get("kana"),
                                     q.get("accent", "voicevox"))["kana"]


def stale_lines():
    """辞書や読みが合成したときと違う行の番号（video/publish_check.py から使う）。

    Irodori の行（カナがない）は、合成したときの文と、いまの irodori.tsv の文（なければ台本）を比べる。VOICEVOX ENGINE は要らない。
    """
    lines = spoken_lines(None)
    path = episode.path("irodori.tsv")
    tagged = {t["no"]: t["text"] for t in synth.load_tsv(path)} if os.path.exists(path) else {}
    stale = [r["no"] for r, q, _ in lines if q.get("irodori") and q["irodori"] != tagged.get(r["no"], r["text"])]
    vv = [ln for ln in lines if not ln[1].get("irodori")]
    return stale + [r["no"] for r, q, now in current_kana(vv) if now != q["kana"]]


def show_kana(lines):
    stale = []
    for r, q, now in current_kana(lines):
        mark = ""
        if now != q["kana"]:
            mark = "  ※合成し直し"
            stale.append(r["no"])
        print(f"{r['no']:>3} {r['speaker']}：{r['text']}\n    {q['kana']}{mark}")
    if stale:
        print(f"\n辞書や読みが合成したときと違う行: {','.join(stale)}（voice/synth.py --only {','.join(stale)}）")


READ_IN_CONTEXT = """台詞の「{surface}」が文中で何を意味するかをまず短く書き、その意味に合う読みを全角カタカナで答えてください。
後ろの名詞や動詞を手がかりに、同じ漢字の別の読みも検討してください。対象語だけの読みを、送り仮名・促音を含めて答えてください。
台詞：{text}
JSON だけで答えてください：{{"meaning":"この文での意味","reading":"カタカナ"}}"""


def predict_reading(model, text, surface):
    import kana_bench
    import mecari
    import reading_diff

    raw = kana_bench.read_word(model, text, surface, prompt=READ_IN_CONTEXT)
    try:
        reading = json.loads(raw)["reading"]
    except (ValueError, KeyError, TypeError):
        return None
    if isinstance(reading, str):
        kana = mecari.kata(reading.strip())
        if kana and reading_diff.is_kana(kana):
            return kana
    return None


def show_reading_diffs(lines, model):
    """辞書と合成の読みが一致する語も含め、台本と対象語だけを LLM に渡す。"""
    import mecari
    import reading_diff

    mismatches = invalid = checked = 0
    tokens = mecari.analyze([r["text"] for r, _, _ in lines])
    for (r, q, _), words in zip(lines, tokens, strict=True):
        text = r["text"]
        for word in reading_diff.diff(text, q["kana"], every=True, tokens=words):
            surface = word["surface"]
            context = text
            if text.count(surface) > 1:
                # 「空の箱と空の色」のように同じ語が複数あるときは、今回の位置を示す。
                end = word["end"]
                context = text[:end - len(surface)] + "【" + surface + "】" + text[end:]
            checked += 1
            predicted = predict_reading(model, context, surface)
            actual = word["voicevox"]
            if not predicted or not actual:
                invalid += 1
            elif reading_diff.same(actual, predicted, word["after_number"], strict=True):
                continue
            else:
                mismatches += 1
            print(f"{r['no']:>3} {r['speaker']}：{context}\n    {surface}  合成: {actual or '抽出不能'}  予測: {predicted or '判定不能'}", flush=True)
    print(f"VOICEVOX {len(lines)} 行・{checked} 語を確認。読みの違い {mismatches} 件、判定不能 {invalid} 件（{model}）")


def show_heard(lines, args):
    results = []
    for r, _, wav in lines:
        heard = transcribe(wav)
        ratio = difflib.SequenceMatcher(None, normalize(r["text"]), normalize(heard)).ratio()
        results.append((ratio, int(r["no"]), r["text"], heard))
        print(f"\r{len(results)} 行", end="", file=sys.stderr)
    print(file=sys.stderr)

    results.sort()
    shown = results if (args.all or args.only) else results[:args.top]
    for ratio, no, text, heard in shown:
        print(f"{no:>3}  {ratio:.2f}\n     台本: {text}\n     聞こえ: {heard}")


def main():
    ap = argparse.ArgumentParser()
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--llm", metavar="MODEL", help="台本から読みを予測し、合成時のカナと食い違う語を表示する（Mecari が必要）")
    mode.add_argument("--kana", action="store_true", help="合成した読み（カナ）を全行表示する")
    ap.add_argument("--all", action="store_true", help="文字起こしの全行を表示する")
    ap.add_argument("--top", type=int, default=20, help="文字起こしで表示する行数（既定 20）")
    ap.add_argument("--only", help="調べる行番号（カンマ区切り）")
    args = ap.parse_args()
    only = {int(n) for n in args.only.split(",")} if args.only else None

    lines = spoken_lines(only)
    voiced = [line for line in lines if line[1]["accent_phrases"]]
    if args.kana:
        show_kana(voiced)
    elif args.llm:
        if not voiced:
            sys.exit("確認できる VOICEVOX の行がありません")
        if os.environ.get("LLM_URL"):
            show_reading_diffs(voiced, args.llm)
        else:
            # 親シェルの EXIT trap で専用サーバーを止める。子には接続先を渡す。
            lib = os.environ.get("LLM_BATCH_LIB", os.path.join(HERE, "../../llamacpp-settings/bin/llm-batch.sh"))
            command = """
                . "$1"
                start_batch_llm "$2"
                shift 2
                LLM_URL="$batch_base" "$@"
            """
            sys.exit(subprocess.call(["sh", "-ec", command, "check.py", lib, args.llm,
                                      sys.executable, *sys.orig_argv[1:]]))
    else:
        show_heard(lines, args)


if __name__ == "__main__":
    main()
