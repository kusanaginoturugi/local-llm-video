#!/usr/bin/env python3
"""VOICEVOX の読み（カナ）と、別の辞書（Sudachi か Mecari）の読みを突き合わせて、食い違う語を取り出す。

VOICEVOX は OpenJTalk の辞書で読む。Sudachi は別の辞書なので、2 つの読みが食い違う語は、どちらかが読み違えている見込みが高い。
食い違いはどちらが正しいとは限らない（「訳」を VOICEVOX はヤク、Sudachi はワケと読む。台本の意味ではヤクが正しい）ので、
最後は文脈で選ぶ（kana_bench.py の sudachi+LLM）。

  .venv-sudachi/bin/python voice/reading_diff.py "最初の 8 秒から、5 分の 1。"

Sudachi は .venv-sudachi に入れる（README の check.py の説明のところ）。
Mecari（voice/mecari.py）で比べるときは、mecari.analyze() の 1 行分を diff() の tokens に渡す。Sudachi は要らない。

  python3 voice/reading_diff.py --mecari "最初の 8 秒から、5 分の 1。"
"""
import difflib
import json
import os
import re
import sys
import unicodedata

_TOKENIZER = None

# カナ → 母音（伸ばす音をそろえるのに使う）
VOWELS = {}
for vowel, row in (("ア", "アカガサザタダナハバパマヤラワァャ"), ("イ", "イキギシジチヂニヒビピミリィ"),
                   ("ウ", "ウクグスズツヅヌフブプムユルゥュヴ"), ("エ", "エケゲセゼテデネヘベペメレェ"),
                   ("オ", "オコゴソゾトドノホボポモヨロヲォョ")):
    for c in row:
        VOWELS[c] = vowel
PARTICLE = {"ハ": "ワ", "ヘ": "エ", "ヲ": "オ"}


def tokenizer():
    global _TOKENIZER
    if _TOKENIZER is None:
        from sudachipy import Dictionary, SplitMode
        _TOKENIZER = Dictionary().create(SplitMode.C)
    return _TOKENIZER


def light(kana):
    """突き合わせ用に、ーを母音に、ヲをオにするだけの軽いそろえ方。オウ／エイまでそろえると、語の境目をまたいで
    「って言う」のテイウをテエウにしてしまい、言うの読みがエウに見える。残りの違いは比べるとき（loose）にそろえる。"""
    out = []
    for c in kana:
        if c == "ー" and out and VOWELS.get(out[-1]):
            c = VOWELS[out[-1]]
        out.append("オ" if c == "ヲ" else c)
    return "".join(out)


def canon(kana):
    """伸ばす音・オウ／エイの書き方の違いをそろえる（センセイ・センセー・センセエ → センセエ）。"""
    out = []
    for c in kana:
        prev = VOWELS.get(out[-1]) if out else None
        if c == "ー" and prev:
            c = prev
        elif c == "ウ" and prev == "オ":
            c = "オ"
        elif c == "イ" and prev == "エ":
            c = "エ"
        elif c == "ヲ":
            c = "オ"
        out.append(c)
    return "".join(out)


DAKU = str.maketrans("ガギグゲゴザジズゼゾダヂヅデドバビブベボパピプペポヴ", "カキクケコサシスセソタチツテトハヒフヘホハヒフヘホウ")


def loose(kana, after_number=False):
    """前後の音で変わる読みの違いを無視して比べるための形。Sudachi は語を 1 つずつ読むので、
    連濁（樽 タル → 醤油ダル）、促音（百 ヒャク → ヒャッポン、五十 ゴジュウ → ゴジュッセン、一回 イチカイ → イッカイ）、
    ヅ／ズの書き分けを知らない。
    数字のすぐあとの語（助数詞）は、濁るかどうかで意味が変わる（5 分 ゴフン／ゴブン）ので、濁りの違いは見逃さない。"""
    voiceless = "カキクケコサシスセソタチツテトハヒフヘホパピプペポ"
    k = canon(kana).replace("ヅ", "ズ").replace("ヂ", "ジ").replace("ジッ", "ジュッ")  # 十回 ジッカイ／ジュッカイ
    k = re.sub(rf"ュウ?(?=[{voiceless}]|$)", "ュッ", k)
    k = re.sub(rf"[キクチツ](?=[{voiceless}]|$)", "ッ", k)
    # 伸ばす音の長さは見ない（canon は語の境目を知らないので、「って言う」のテイウをテエウにしてしまう）
    k = "".join(c for i, c in enumerate(k) if not (i and c in "アイウエオ" and VOWELS.get(k[i - 1]) == c))
    return k if after_number else k.translate(DAKU)


def same(a, b, after_number, strict=False):
    """2 つの読みを同じとみなすか。strict は Mecari のとき：文の中で読むので、連濁・促音の違いも見逃さない
    （伸ばす音の書き方と長さだけそろえる）。MECARI_LOOSE=1 で Sudachi と同じゆるい比べ方にする。"""
    if strict and os.environ.get("MECARI_LOOSE") != "1":
        def k(x):
            x = canon(x).replace("ヅ", "ズ").replace("ヂ", "ジ")
            return "".join(c for i, c in enumerate(x) if not (i and c in "アイウエオ" and VOWELS.get(x[i - 1]) == c))
        return k(a) == k(b)
    return loose(a, after_number) == loose(b, after_number)


def plain(kana):
    """VOICEVOX のカナから、アクセント・区切り・無声化の印と句読点を外す。"""
    return re.sub(r"['/_、。？！?!\s]", "", kana)


def is_kana(s):
    return all("ァ" <= c <= "ヺ" or c == "ー" for c in s)


def needs_check(surface):
    """読み違えようがある語か（漢字・数字・英字を含む）。ひらがな・カタカナだけの語は見ない。"""
    s = unicodedata.normalize("NFKC", surface)
    return any(c.isdigit() or ("A" <= c.upper() <= "Z") or "一" <= c <= "鿿" or c in "々〆ヶ" for c in s)


def all_kanji(surface):
    s = unicodedata.normalize("NFKC", surface)
    return bool(s) and all(c.isdigit() or "一" <= c <= "鿿" or c in "々〆ヶ" for c in s)


def sudachi_words(text):
    """Sudachi の語ごとの (語, 読み, 数字か, 文の中での始まり, 終わり)。読みのない語（記号・英字）は読みを None にする。"""
    for m in tokenizer().tokenize(text):
        pos_tag = m.part_of_speech()[0]
        reading = m.reading_form()
        if pos_tag == "空白":
            continue
        is_num = m.part_of_speech()[1] == "数詞" or m.surface().isdigit()
        if pos_tag == "補助記号" or not reading or not is_kana(reading):
            yield m.surface(), None, is_num, m.begin(), m.end()
            continue
        if m.surface().startswith("言") and reading.startswith("ユ"):
            reading = "イ" + reading[1:]  # 言う：Sudachi はユウ、VOICEVOX はイウ。どちらも正しい
        if pos_tag == "助詞" and reading in PARTICLE:
            reading = PARTICLE[reading]
        yield m.surface(), reading, is_num, m.begin(), m.end()


def mecari_words(tokens):
    """Mecari の語を sudachi_words と同じ形にする。読みは発音どおり（助詞の は → ワ）で出てくる。
    文の中での位置は出てこないので、語の長さと、前に空白があったかから数える。"""
    pos = 0
    for t in tokens:
        pos += t["space"]
        begin, pos = pos, pos + len(t["surface"])
        s = unicodedata.normalize("NFKC", t["surface"])
        pron = t["pron"]
        if pron and s.startswith("言") and pron.startswith("ユ"):
            pron = ("イウ" + pron[2:]) if pron.startswith("ユー") else ("イ" + pron[1:])  # 言う：発音どおりのユーで出てくる。VOICEVOX のイウも正しい
        yield t["surface"], pron, s.isdigit(), begin, pos


def diff(text, kana, every=False, tokens=None):
    """食い違う語の一覧 [{"surface", "sudachi", "voicevox", "after_number", "end"}]。kana は VOICEVOX の audio_query の kana。
    every=True なら、食い違わない語も含めて、読み違えようがある語をすべて返す（LLM に全部読ませるとき）。"""
    vv = light(plain(kana))
    parts, spans = [], []  # 別の辞書の読みをつないだ文字列と、語ごとの (始まり, 終わり, 語, 読み, 数字のあとか, 文の中での終わり)
    pos = 0
    prev_num = False
    for surface, reading, is_num, begin, end in (sudachi_words(text) if tokens is None else mecari_words(tokens)):
        if reading is None:
            prev_num = is_num
            continue  # 記号や、読みのわからない英字は飛ばす（VOICEVOX 側では挿入として扱われる）
        r = light(reading)
        # 漢字・数字の語が続くとき（一＋杯、三日＋三晩）は、ひとまとまりで読むので 1 つにまとめる
        if spans and all_kanji(surface) and all_kanji(spans[-1][2]) and spans[-1][5] == begin:
            p0 = spans.pop()
            spans.append((p0[0], pos + len(r), p0[2] + surface, p0[3] + reading, p0[4], end))
        else:
            spans.append((pos, pos + len(r), surface, reading, prev_num, end))
        parts.append(r)
        pos += len(r)
        prev_num = is_num
    su = "".join(parts)
    su_c = su
    ops = difflib.SequenceMatcher(None, su_c, vv, autojunk=False).get_opcodes()
    found = []
    for start, end, surface, reading, after_number, text_end in spans:
        if not needs_check(surface):
            continue
        bad = [(i1, i2, j1, j2) for tag, i1, i2, j1, j2 in ops if tag != "equal"
               and (i1 < end and i2 > start or (i1 == i2 and start < i1 < end))]
        if not bad and not every:
            continue
        # VOICEVOX 側で、この語に当たる部分を取り出す
        j_start = next(j1 + (start - i1) for tag, i1, i2, j1, j2 in ops if i1 <= start < i2 or (i1 == start == i2)) \
            if any(i1 <= start < i2 for _, i1, i2, _, _ in ops) else 0
        j_end = next((j1 + (end - i1) if tag == "equal" else j2) for tag, i1, i2, j1, j2 in ops if i1 < end <= i2) \
            if any(i1 < end <= i2 for _, i1, i2, _, _ in ops) else len(vv)
        seg = vv[j_start:j_end]
        if same(seg, reading, after_number, strict=tokens is not None) and not every:
            continue
        found.append({"surface": surface, "sudachi": reading, "voicevox": seg, "after_number": after_number,
                      "end": text_end})
    return found


if __name__ == "__main__":
    sys.path.insert(0, __file__.rsplit("/", 1)[0])
    import synth
    use_mecari = sys.argv[1] == "--mecari"
    text = sys.argv[-1]
    kana = json.loads(synth.post("/audio_query", {"speaker": 2, "text": text}))["kana"]
    print(kana)
    tokens = None
    if use_mecari:
        import mecari
        tokens = mecari.analyze([text])[0]
        print(mecari.to_kana(tokens))
    for f in diff(text, kana, tokens=tokens):
        print(f"{f['surface']}: VOICEVOX {f['voicevox']} / {'Mecari' if use_mecari else 'Sudachi'} {f['sudachi']}")
