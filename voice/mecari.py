#!/usr/bin/env python3
"""Mecari（Google の日本語の読み・アクセントの予測、https://github.com/google/mecari）を呼ぶ。

  python3 voice/mecari.py "醤油樽を百本買って、訳を話す。"   # 語ごとの読みと、AquesTalk 風のカナ（direction.tsv の kana 列の記法）

Mecari は文の中で読む（連濁・促音・数字と助数詞・英字も読む）ので、語を 1 つずつ読む Sudachi とは別の見方になる。
reading_diff.py の別の辞書として使う。アクセント（句の区切りと、どこで下がるか）も出るので、VOICEVOX のアクセントとも比べられる。

ビルドとモデルの置き場所は README の「Mecari」。MECARI_BIN（mecari_analyze_main）と MECARI_MODEL（mecari_prons_pitch.bin）で変えられる。
呼ぶたびにモデルを読む（0.3 秒ほど）ので、何行もあるときは analyze() にまとめて渡す。
"""
import os
import re
import subprocess
import sys
import unicodedata

BIN = os.environ.get("MECARI_BIN", os.path.expanduser("~/src/mecari/bazel-bin/mecari/mecari_analyze_main"))
MODEL = os.environ.get("MECARI_MODEL", os.path.expanduser("~/src/mecari-models/mecari_prons_pitch.bin"))

VOWELS = {}
for vowel, row in (("ア", "アカガサザタダナハバパマヤラワァャ"), ("イ", "イキギシジチヂニヒビピミリィ"),
                   ("ウ", "ウクグスズツヅヌフブプムユルゥュヴ"), ("エ", "エケゲセゼテデネヘベペメレェ"),
                   ("オ", "オコゴソゾトドノホボポモヨロヲォョ")):
    for c in row:
        VOWELS[c] = vowel
SMALL = set("ァィゥェォャュョヮ")


_CACHE = {}


def available():
    return os.path.exists(BIN) and os.path.exists(MODEL)


def prefetch(texts):
    """まとめて Mecari に通して覚えておく（tokens() で使う）。"""
    todo = sorted({t for t in texts if t not in _CACHE})
    if todo:
        _CACHE.update(zip(todo, analyze(todo)))


def tokens(text):
    """1 行分の語の一覧（prefetch してあればそれを使う）。"""
    if text not in _CACHE:
        prefetch([text])
    return _CACHE[text]


def kata(s):
    return "".join(chr(ord(c) + 0x60) if "ぁ" <= c <= "ゖ" else c for c in s)


def morae(kana):
    """カナをモーラに分ける（キャ・シュなどの小さい字は前とまとめる。ッ・ン・ーは 1 モーラ）。"""
    out = []
    for c in kana:
        if c in SMALL and out:
            out[-1] += c
        else:
            out.append(c)
    return out


def analyze(texts):
    """texts の各行を Mecari に通す。行ごとに語の一覧 [{"surface", "pron", "groups", "space"}] を返す。
    pron はカタカナの読み（句読点は None）。silent は読まない記号（「」など。Mecari は ∅ を出す）で、句を切らない。groups は [(句の始まりか, カナ, 下がる位置)]。
    下がる位置は、その塊の何モーラ目のあとで下がるか（1 から。下がらなければ 0）。"""
    if not os.path.exists(BIN):
        raise SystemExit(f"Mecari がありません: {BIN}（README の「Mecari」。MECARI_BIN で変えられる）")
    env = dict(os.environ, RUNFILES_DIR=BIN + ".runfiles")  # ICU のデータを runfiles から読む
    lines = [t.replace("\n", " ").strip() or "。" for t in texts]
    res = subprocess.run([BIN, f"--model={MODEL}", "--output_format=ltsv"], input="\n".join(lines) + "\n",
                         capture_output=True, text=True, env=env)
    if res.returncode:
        raise SystemExit(f"Mecari が止まった:\n{res.stderr[-2000:]}")
    out, cur = [], []
    for row in res.stdout.split("\n"):
        if not row.strip():
            if cur:
                out.append(cur)
                cur = []
            continue
        f = dict(x.split(":", 1) for x in row.split("\t") if ":" in x)
        pron = f.get("pron", "")
        tok = {"surface": f.get("surface", ""), "pron": None, "groups": [], "space": f.get("has_preceding_space") == "true",
               "silent": pron in ("", "∅")}
        if pron and not pron.startswith("sil") and not tok["silent"]:
            for g in pron.split(" "):
                start, body = g[:1] == "^", g.lstrip("^>")
                head = body.split("!")[0]
                drop = len(morae(kata(head))) if "!" in body else 0
                tok["groups"].append((start, kata(body.replace("!", "")), drop))
            tok["pron"] = "".join(k for _, k, _ in tok["groups"])
        cur.append(tok)
    if cur:
        out.append(cur)
    if len(out) != len(lines):
        raise SystemExit(f"Mecari の出力の行数が合わない（{len(lines)} 行を渡して {len(out)} 行）")
    return out


def phrases(tokens):
    """アクセント句の一覧 [(モーラの一覧, 下がる位置)]。句読点は (None, 0)。下がる位置は句の頭から数えたモーラ（0 は平板）。"""
    out = []
    for tok in tokens:
        if tok["silent"]:
            continue
        if tok["pron"] is None:
            out.append(("？", 0) if unicodedata.normalize("NFKC", tok["surface"]) == "?" else (None, 0))
            continue
        for start, kana, drop in tok["groups"]:
            m = morae(kana)
            if start or not out or out[-1][0] is None:
                out.append((m, drop))
            else:
                prev, pdrop = out[-1]
                out[-1] = (prev + m, pdrop or (len(prev) + drop if drop else 0))
    return out


def to_kana(tokens):
    """AquesTalk 風のカナ（' は下がる位置、/ は句の区切り、、は息継ぎ）。平板の句は、VOICEVOX と同じく最後のモーラに ' を付ける。
    伸ばす音は母音で書く（VOICEVOX のカナと同じ）。無声化（_）は付けない。"""
    parts, sep = [], ""
    for m, drop in phrases(tokens):
        if m == "？":  # 問いかけ（VOICEVOX は句の終わりを上げる）
            if parts:
                parts[-1] += "？"
                sep = "、"
            continue
        if m is None:
            if parts:
                sep = "、"
            continue
        text = ""
        for i, mora in enumerate(m, 1):
            if mora == "ー":
                prev = text.rstrip("'")[-1:]
                mora = VOWELS.get(prev, "ー")
            text += mora + ("'" if i == (drop or len(m)) else "")
        parts.append((sep if parts else "") + text)
        sep = "/"
    return "".join(parts)


def same_mora(prev, a, b):
    """2 つのモーラを同じ音とみなすか。伸ばす音の書き方（ギョウ／ギョオ、セイ／セエ）と、ヲ／オ・ヅ／ズ・ヂ／ジの書き分けをそろえる。"""
    def canon(m):
        m = {"ヲ": "オ", "ヅ": "ズ", "ヂ": "ジ"}.get(m, m)
        v = VOWELS.get(prev[-1:]) if prev else None
        return {("オ", "ウ"): "オ", ("エ", "イ"): "エ"}.get((v, m), m)
    return canon(a) == canon(b)


def merge(vv_kana, tokens):
    """VOICEVOX のカナ（audio_query の kana）の読みと無声化（_）はそのままに、句の区切りとアクセントを Mecari のものにする。
    モーラの字は VOICEVOX のものを使う。読み（モーラの並び）が食い違う行は None（Mecari の読み違いを持ち込まない）。"""
    mk = to_kana(tokens)
    vv_m = morae(re.sub(r"[_'/、。？！?!]", "", vv_kana))
    mk_m = morae(re.sub(r"['/、？]", "", mk))
    if len(vv_m) != len(mk_m) or not all(same_mora(vv_m[i - 1] if i else "", a, b)
                                         for i, (a, b) in enumerate(zip(vv_m, mk_m))):
        return None
    devoiced, i = set(), 0
    for c in vv_kana:  # VOICEVOX で無声化しているモーラの番号
        if c == "_":
            devoiced.add(i)
        elif c not in "'/、。？！?!" and c not in SMALL:
            i += 1
    out, i, rest = "", 0, mk
    while rest:
        c = rest[0]
        if c in "'/、？":
            out += c
            rest = rest[1:]
            continue
        n = len(mk_m[i])  # Mecari のモーラ 1 つ分を、VOICEVOX の同じ番号のモーラに置き換える
        out += ("_" if i in devoiced else "") + vv_m[i]
        rest = rest[n:]
        i += 1
    return out


if __name__ == "__main__":
    for text, toks in zip(sys.argv[1:], analyze(sys.argv[1:])):
        print(" ".join(f"{t['surface']}={t['pron']}" for t in toks if t["pron"]))
        print(to_kana(toks))
