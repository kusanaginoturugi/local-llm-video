#!/usr/bin/env python3
"""手元の LLM に VOICEVOX の読み（カナ）を確かめさせて、どれくらい当たるかを測る。

  python3 voice/kana_bench.py build                  # 問題を作る → voice/kana_bench/cases.tsv
  python3 voice/kana_bench.py run gemma-4-12b-it-qat-imatrix   # LLM に解かせる → voice/kana_bench/<モデル>.tsv
  python3 voice/kana_bench.py score                  # モデルごとの成績
  PROMPT=2 python3 voice/kana_bench.py run <モデル>   # VOICEVOX のカナの書き方を説明した問い方で → <モデル>.p2.tsv
  .venv-sudachi/bin/python voice/kana_bench.py sudachi           # Sudachi の読みと食い違う語に印を付けるだけ → sudachi.tsv
  .venv-sudachi/bin/python voice/kana_bench.py sudachi <モデル>  # 食い違う語を LLM に読ませ、VOICEVOX と比べる
                                                                 # → <モデル>.sudachi-read.tsv
  python3 voice/kana_bench.py mecari                         # Mecari の読みと食い違う語に印を付けるだけ → mecari.tsv
  python3 voice/kana_bench.py mecari <モデル>                # Mecari と食い違う語を LLM に読ませる → <モデル>.mecari-read.tsv
  python3 voice/kana_bench.py accent                         # 正しい読みの行で、VOICEVOX と Mecari のアクセントがどれだけ食い違うか
  METHOD=choose ...（同じ）   # 読ませずに、VOICEVOX と Sudachi のどちらの読みか二択で選ばせる → .sudachi-choose.tsv
  METHOD=readall ...（同じ）  # 食い違わない語も含めて、漢字・数字の語を全部読ませる → .sudachi-readall.tsv

問題は 2 種類。
- 読み違い：これまでの回で辞書（dict.tsv・dict_common.tsv）や行ごとの読み（yomi 列）で直した語。
  その語の直しだけを外して VOICEVOX に読ませ、直したときと読みが違えば（アクセントと区切りは無視）、読み違いの問題にする。
- 正しい読み：番外編の 266 行（Claude Code が全行読んで、読み違いがないと確かめた。sp01/notes.md）。

LLM は llama-server（既定 http://127.0.0.1:8080、LLM_URL で変える）の /v1/chat/completions に送る。
"""
import csv
import json
import os
import re
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import synth  # noqa: E402

OUT = os.path.join(HERE, "kana_bench")
CASES = os.path.join(OUT, "cases.tsv")
LLM = os.environ.get("LLM_URL", "http://127.0.0.1:8080")
SPEAKER = 2  # 読みは話者でほとんど変わらないので、めたん（ノーマル）で作る

PROMPT = """VOICEVOX という読み上げソフトが、台本の 1 行をどう読むかをカナで出しています。
カナの ' はアクセント、/ と 、 は区切り、_ は無声化の印です。アクセントと区切りは気にしなくてかまいません。
台本の漢字・数字・英字が、日本語として間違った読み方になっていないかだけを確かめてください。
間違いがあれば、台本での表記、VOICEVOX の読み、正しい読みを答えてください。

台本: {text}
読み: {kana}

JSON だけで答えてください。
間違いがないとき: {{"ok": true}}
間違いがあるとき: {{"ok": false, "word": "台本での表記", "read": "VOICEVOX の読み", "correct": "正しい読み"}}"""

# 1 の問い方だと、カナの書き方（「は」を「ワ」と書くなど）を読み違いと言うことが多かったので、書き方を説明する
PROMPT2 = PROMPT.replace("アクセントと区切りは気にしなくてかまいません。\n", """アクセントと区切りは気にしなくてかまいません。
カナは発音どおりに書かれています。次のものは読み違いではありません。
- 助詞の「は」「へ」「を」は「ワ」「エ」「オ」と書く（ずんだもんは → ズンダモンワ）
- 伸ばす音は母音を重ねて書く（ちょうど → チョオド、先生 → センセエ、スーパー → スウパア）
- 英字の語や略語は、ふつうに口で言う読み方なら正しい（LLM → エルエルエム）
- ひらがな・カタカナで書いてある語は、そのまま読めていれば正しい
正しい読みが VOICEVOX の読みと同じになるなら、それは間違いではありません。
""")
PROMPTS = {"1": PROMPT, "2": PROMPT2}
PROMPT_NO = os.environ.get("PROMPT", "1")


def kana_of(text):
    return json.loads(synth.post("/audio_query", {"speaker": SPEAKER, "text": text}))["kana"]


def plain(kana):
    """アクセント・区切り・無声化の印と句読点を外して、読みだけを比べる。"""
    return re.sub(r"['/_、。？！?!]", "", kana)


def episode_dirs():
    return sorted(d for d in os.listdir(os.path.join(ROOT, "episodes"))
                  if os.path.exists(os.path.join(ROOT, "episodes", d, "script.tsv")))


def build():
    common = [(w["surface"], w["reading"]) for w in synth.load_tsv(os.path.join(HERE, "dict_common.tsv"))]
    rows, seen = [], set()
    for ep in episode_dirs():
        d = os.path.join(ROOT, "episodes", ep)
        lines = synth.load_tsv(os.path.join(d, "script.tsv"))
        words = [(w["surface"], w["reading"]) for w in synth.load_tsv(os.path.join(d, "dict.tsv"))] \
            if os.path.exists(os.path.join(d, "dict.tsv")) else []
        direction = {r["no"]: r for r in synth.load_tsv(os.path.join(d, "direction.tsv"))} \
            if os.path.exists(os.path.join(d, "direction.tsv")) else {}
        # 直した語ごとに、それを含む最初の行で問題を作る。(語, 読み, どこの直しか, 行番号に限るか)
        fixes = [(s, r, "episode", None) for s, r in words] + [(s, r, "common", None) for s, r in common]
        for no, dr in direction.items():
            fixes += [(s, r, "yomi", no) for s, r in synth.line_words(dr.get("yomi"))]
        for surface, reading, kind, only_no in fixes:
            if (surface, reading) in seen:
                continue
            for ln in lines:
                if only_no and ln["no"] != only_no:
                    continue
                if surface not in ln["text"] or direction.get(ln["no"], {}).get("sound"):
                    continue
                yomi = direction.get(ln["no"], {}).get("yomi") or ""
                drop = lambda ws: [w for w in ws if w != (surface, reading)]  # noqa: E731
                ys = ";".join(f"{a}={b}" for a, b in drop(synth.line_words(yomi)))
                wrong = kana_of(synth.apply_dict(ln["text"], ys, drop(words), drop(common)))
                right = kana_of(synth.apply_dict(ln["text"], yomi, words, common))
                if plain(wrong) != plain(right):
                    seen.add((surface, reading))
                    rows.append({"id": f"{ep}-{ln['no']}-{len(rows)}", "label": "ng", "word": surface,
                                 "correct": reading, "fix": kind, "text": ln["text"], "kana": wrong})
                break
        print(f"\r{ep}: 読み違い {len(rows)} 問", end="", file=sys.stderr)
    print(file=sys.stderr)

    sp = os.path.join(ROOT, "episodes", "sp01")
    sp_words = [(w["surface"], w["reading"]) for w in synth.load_tsv(os.path.join(sp, "dict.tsv"))]
    sp_dir = {r["no"]: r for r in synth.load_tsv(os.path.join(sp, "direction.tsv"))}
    n = 0
    for ln in synth.load_tsv(os.path.join(sp, "script.tsv")):
        dr = sp_dir.get(ln["no"], {})
        if dr.get("sound"):
            continue
        kana = kana_of(synth.apply_dict(ln["text"], dr.get("yomi"), sp_words, common))
        rows.append({"id": f"sp01-{ln['no']}", "label": "ok", "word": "", "correct": "", "fix": "",
                     "text": ln["text"], "kana": kana})
        n += 1
    print(f"正しい読み {n} 問", file=sys.stderr)

    os.makedirs(OUT, exist_ok=True)
    with open(CASES, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter="\t")
        w.writeheader()
        w.writerows(rows)
    print(CASES)


def ask(model, text, kana):
    body = {"model": model, "temperature": 0, "max_tokens": 4096,  # 考えてから答えるモデルもあるので多めに
            "messages": [{"role": "user", "content": PROMPTS[PROMPT_NO].format(text=text, kana=kana)}],
            "response_format": {"type": "json_object"},
            "chat_template_kwargs": {"enable_thinking": False}}
    req = urllib.request.Request(f"{LLM}/v1/chat/completions", data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as res:
        return json.load(res)["choices"][0]["message"]["content"]


def run(model):
    cases = synth.load_tsv(CASES)
    suffix = "" if PROMPT_NO == "1" else f".p{PROMPT_NO}"
    path = os.path.join(OUT, re.sub(r"[^A-Za-z0-9._-]", "_", model) + suffix + ".tsv")
    done = {r["id"]: r for r in synth.load_tsv(path)} if os.path.exists(path) else {}
    fields = ["id", "label", "verdict", "word", "read", "correct", "seconds", "raw"]
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, delimiter="\t")
        w.writeheader()
        for i, c in enumerate(cases, 1):
            if c["id"] in done:
                w.writerow(done[c["id"]])
                continue
            t = time.time()
            raw = ask(model, c["text"], c["kana"])
            try:
                ans = json.loads(raw)
                verdict = "ok" if ans.get("ok") else "ng"
            except (json.JSONDecodeError, AttributeError):
                ans, verdict = {}, "error"
            w.writerow({"id": c["id"], "label": c["label"], "verdict": verdict,
                        "word": ans.get("word", ""), "read": ans.get("read", ""), "correct": ans.get("correct", ""),
                        "seconds": f"{time.time() - t:.1f}", "raw": raw.replace("\n", " ").replace("\t", " ")})
            f.flush()
            print(f"\r{i}/{len(cases)}", end="", file=sys.stderr)
    print(file=sys.stderr)
    print(path)


CHOOSE = """台本の 1 行の中の「{surface}」を、この文ではどう読むのが正しいか選んでください。
カナは発音どおりに書いてあります（伸ばす音は母音を重ねる。センセエ＝せんせい）。

台本: {text}
A: {a}
B: {b}
C: どちらも間違い

JSON だけで答えてください。例: {{"answer": "A"}}"""


def choose(model, text, surface, a, b):
    body = {"model": model, "temperature": 0, "max_tokens": 4096,
            "messages": [{"role": "user", "content": CHOOSE.format(text=text, surface=surface, a=a, b=b)}],
            "response_format": {"type": "json_object"},
            "chat_template_kwargs": {"enable_thinking": False}}
    req = urllib.request.Request(f"{LLM}/v1/chat/completions", data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as res:
        return json.load(res)["choices"][0]["message"]["content"]


READ = """次の文の中の「{surface}」は、この文ではどう読みますか。カタカナで答えてください。
文: {text}
JSON だけで答えてください。例: {{"reading": "カタカナ"}}"""


def read_word(model, text, surface, prompt=READ):
    body = {"model": model, "temperature": 0, "max_tokens": 4096,
            "messages": [{"role": "user", "content": prompt.format(text=text, surface=surface)}],
            "response_format": {"type": "json_object"},
            "chat_template_kwargs": {"enable_thinking": False}}
    req = urllib.request.Request(f"{LLM}/v1/chat/completions", data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as res:
        return json.load(res)["choices"][0]["message"]["content"]


def sudachi(model=None, source="sudachi"):
    """Sudachi の読みと食い違う語を取り出す。model があれば、語ごとに VOICEVOX と Sudachi のどちらの読みか選ばせる。
    VOICEVOX の読みを選べばその語は正しい、Sudachi か「どちらも間違い」を選べば読み違いとする。
    A と B のどちらに VOICEVOX を置くかは問題ごとに入れ替える（いつも A を選ぶ癖で点が取れないように）。"""
    import zlib
    import reading_diff
    method = os.environ.get("METHOD", "read")
    cases = synth.load_tsv(CASES)
    toks = {}
    if source == "mecari":
        import mecari
        toks = dict(zip((c["id"] for c in cases), mecari.analyze([c["text"] for c in cases])))
    if source == "mecari" and os.environ.get("MECARI_LOOSE") == "1":
        source = "mecari-loose"
    name = source if model is None else re.sub(r"[^A-Za-z0-9._-]", "_", model) + f".{source}-{method}"
    path = os.path.join(OUT, name + ".tsv")
    fields = ["id", "label", "verdict", "word", "read", "correct", "seconds", "raw"]
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, delimiter="\t")
        w.writeheader()
        for i, c in enumerate(cases, 1):
            t = time.time()
            flags = reading_diff.diff(c["text"], c["kana"], every=model is not None and method == "readall",
                                      tokens=toks.get(c["id"]))
            bad, notes = [], []
            for fl in flags:
                vv, su = reading_diff.canon(fl["voicevox"]), reading_diff.canon(fl["sudachi"])
                if model is None:
                    bad.append(fl)
                    notes.append(f"{fl['surface']}={vv}/{su}")
                    continue
                if method in ("read", "readall"):
                    raw = read_word(model, c["text"], fl["surface"])
                    try:
                        said = str(json.loads(raw).get("reading", ""))
                    except (json.JSONDecodeError, AttributeError):
                        said = ""
                    said = "".join(chr(ord(ch) + 0x60) if "ぁ" <= ch <= "ゖ" else ch for ch in said)
                    a_, b_ = (reading_diff.loose(x, fl["after_number"]) for x in (said, fl["voicevox"]))
                    # 語の切れ目が LLM と Sudachi で違う（お互い／互い、来た／来）ことがあるので、片方が片方を含めば同じとみなす
                    agree = bool(a_ and b_) and (a_ in b_ or b_ in a_)
                    notes.append(f"{fl['surface']}={vv}/{su}:{'VOICEVOX' if agree else said}")
                    if not agree:
                        fl["sudachi"] = said or fl["sudachi"]  # 正しい読みの欄には、LLM が読んだものを書く
                        bad.append(fl)
                    continue
                swap = zlib.crc32(f"{c['id']}{fl['surface']}".encode()) % 2 == 1
                a, b = (su, vv) if swap else (vv, su)
                raw = choose(model, c["text"], fl["surface"], a, b)
                try:
                    ans = str(json.loads(raw).get("answer", "")).strip().upper()[:1]
                except (json.JSONDecodeError, AttributeError):
                    ans = "?"
                picked_vv = ans == ("B" if swap else "A")
                notes.append(f"{fl['surface']}={vv}/{su}:{'VOICEVOX' if picked_vv else ans}")
                if not picked_vv:
                    bad.append(fl)
            w.writerow({"id": c["id"], "label": c["label"], "verdict": "ng" if bad else "ok",
                        "word": " ".join(b["surface"] for b in bad),
                        "read": " ".join(reading_diff.canon(b["voicevox"]) for b in bad),
                        "correct": " ".join(reading_diff.canon(b["sudachi"]) for b in bad),
                        "seconds": f"{time.time() - t:.1f}", "raw": "; ".join(notes)})
            f.flush()
            print(f"\r{i}/{len(cases)}", end="", file=sys.stderr)
    print(file=sys.stderr)
    print(path)


def pitches(kana):
    """AquesTalk 風のカナを、モーラごとの (モーラ, 高いか, 句の頭か) にする。東京式：句の頭は低く（核が頭なら高く）、
    核まで高く、核のあとは低い。VOICEVOX は平板も句の最後に ' を付けるので、句の中では尾高と同じに見える。"""
    import mecari
    out = []
    for ph in re.split(r"[/、。？！?!]", kana.replace("_", "")):
        if not ph:
            continue
        m = mecari.morae(ph.replace("'", ""))
        a = len(mecari.morae(ph.split("'")[0])) if "'" in ph else len(m)
        for i, mora in enumerate(m, 1):
            out.append((mora, (i == 1 and a == 1) or (1 < i <= a), i == 1))
    return out


def accent():
    """読みの正しい行（label ok）で、VOICEVOX と Mecari のアクセントを比べる。読みの同じモーラだけを見る。
    食い違いの多い行から accent.tsv に書く（聞き比べる行を選ぶのに使う）。"""
    import difflib
    import mecari
    cases = [c for c in synth.load_tsv(CASES) if c["label"] == "ok"]
    toks = mecari.analyze([c["text"] for c in cases])
    total = same_pitch = same_head = lines_same = 0
    rows = []
    for c, t in zip(cases, toks):
        mk = mecari.to_kana(t)
        a, b = pitches(c["kana"]), pitches(mk)
        sm = difflib.SequenceMatcher(None, [x[0] for x in a], [x[0] for x in b], autojunk=False)
        n = diff_p = diff_h = 0
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag != "equal":
                continue
            for x, y in zip(a[i1:i2], b[j1:j2]):
                n += 1
                diff_p += x[1] != y[1]
                diff_h += x[2] != y[2]
        total += n
        same_pitch += n - diff_p
        same_head += n - diff_h
        lines_same += diff_p == 0
        rows.append({"id": c["id"], "morae": n, "pitch_diff": diff_p, "phrase_diff": diff_h,
                     "text": c["text"], "voicevox": c["kana"], "mecari": mk})
    print(f"行: {len(cases)}（アクセントが全部同じ {lines_same} 行）")
    print(f"読みの同じモーラ: {total}、高低が同じ {same_pitch}（{same_pitch / total:.1%}）、句の頭が同じ {same_head}（{same_head / total:.1%}）")
    rows.sort(key=lambda r: -r["pitch_diff"])
    path = os.path.join(OUT, "accent.tsv")
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter="\t")
        w.writeheader()
        w.writerows(rows)
    print(path)


def same(r):
    kata = lambda t: "".join(chr(ord(c) + 0x60) if "ぁ" <= c <= "ゖ" else c for c in plain(t)).replace("ー", "")  # noqa: E731
    return r["verdict"] == "ng" and r["read"] and kata(r["read"]) == kata(r["correct"])


def score():
    cases = {c["id"]: c for c in synth.load_tsv(CASES)}
    print("モデル\t読み違いを見つけた\t語まで当てた\t正しい行を間違いと言った\t1 問の秒数")
    for name in sorted(os.listdir(OUT)):
        if name in ("cases.tsv", "accent.tsv") or not name.endswith(".tsv"):
            continue
        res = synth.load_tsv(os.path.join(OUT, name))
        ng = [r for r in res if r["label"] == "ng"]
        ok = [r for r in res if r["label"] == "ok"]
        hit = [r for r in ng if r["verdict"] == "ng"]
        exact = [r for r in hit if cases[r["id"]]["word"] in r["word"] or (r["word"] and r["word"] in cases[r["id"]]["word"])]
        false = [r for r in ok if r["verdict"] != "ok"]
        sec = sum(float(r["seconds"]) for r in res) / max(len(res), 1)
        print(f"{name[:-4]}\t{len(hit)}/{len(ng)}\t{len(exact)}/{len(ng)}\t{len(false)}/{len(ok)}\t{sec:.1f}")
        # 「VOICEVOX の読み」と「正しい読み」が同じ答えは、間違いを指していないので外す
        hit2 = [r for r in hit if not same(r)]
        exact2 = [r for r in exact if not same(r)]
        false2 = [r for r in false if not same(r)]
        print(f"  （読みが同じ答えを外す）\t{len(hit2)}/{len(ng)}\t{len(exact2)}/{len(ng)}\t{len(false2)}/{len(ok)}\t")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "score"
    {"build": build, "run": lambda: run(sys.argv[2]), "score": score,
     "sudachi": lambda: sudachi(sys.argv[2] if len(sys.argv) > 2 else None),
     "mecari": lambda: sudachi(sys.argv[2] if len(sys.argv) > 2 else None, "mecari"),
     "accent": accent}[cmd]()
