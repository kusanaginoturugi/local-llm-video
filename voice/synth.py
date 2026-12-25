#!/usr/bin/env python3
"""台本 (script.tsv) を VOICEVOX で一括合成する。

  python3 synth.py              # 未合成の行だけ合成し、all.wav と timeline.tsv を作り直す
  EPISODE=ep01 python3 synth.py # 回を選ぶ（指定がなければいちばん新しい回）
  python3 synth.py --force      # 全行を合成し直す
  python3 synth.py --only 22,92 # 指定した行だけ合成し直す
  python3 synth.py --kana       # 合成せず、英字を含む行の読み（カナ）を表示する
  python3 synth.py --kana all   # 合成せず、全行の読みを表示する

読みの置き換えは 3 段で行う（VOICEVOX のユーザー辞書は変更しない）。
  1. direction.tsv の yomi 列: その行だけの読み（例: 九割五分=きゅうわりごぶ;黄色=きいろ）
  2. その回の dict.tsv: この動画だけで使う語
  3. voice/dict_common.tsv: シリーズ共通の技術用語
台本・演出・その回の辞書は episodes/epNN/ に置き、出力は episodes/epNN/out/voice/ に書く。
英字の語は単語の区切りでだけ置き換える（ini が Gemini に当たらないように）。
行ごとの演出（スタイル・抑揚・速さ・前の間・動き）は direction.tsv で指定する。speed 列は VOICEVOX の speedScale で、
空なら話者ごとの既定（SPEAKERS）。
sound 列に wav（その回のフォルダからの場所）を書くと、その行は声を合成せず、その音を鳴らす（番外編のお囃子）。
話者の設定に irodori があるもの（第12弾の音声認識 6 台）は、VOICEVOX ではなく Irodori-TTS で作る。
文はその回の irodori.tsv（タグ付き。build_script.py が作る）から取り、なければ script.tsv の text。
Irodori の環境（voice/asr_bench/notes.md の「Irodori」）の Python で voice/asr_bench/irodori_voices.py batch を呼び、
まとめて 1 回で作る（モデルを読むのに時間がかかるため）。読みの辞書と yomi は使わない。口パクはしない。
辞書ではどうしても区切りやアクセントが直らない行は、direction.tsv の kana 列に読みを AquesTalk 風の
カナ（--kana の表示と同じ記法。' がアクセント、/ が区切り、_ が無声化）で書くと、その行だけ置き換える。
アクセント（句の区切りと、どこで下がるか）は Mecari（voice/mecari.py）のものにする（第15弾から。VOICEVOX のままだと
「カ'ッタ/ノダ'」のように句を細かく切り、英字のあとに息継ぎが入って聞くに耐えない、制作者 2026-12-15）。読みと無声化は VOICEVOX のまま。
Mecari と VOICEVOX で読みが食い違う行は、その行だけ VOICEVOX のアクセントで作る。どちらで作ったかはクエリの accent に残し、
作り直すときは前と同じほうで作る（公開済みの回の 1 行だけアクセントが変わらないように）。新しい行は Mecari。
ACCENT=mecari / ACCENT=voicevox で強制できる。Mecari がない環境では、注意を出して VOICEVOX のまま作る。
"""
import argparse
import array
import csv
import io
import math
import json
import os
import re
import subprocess
import sys
import urllib.parse
import urllib.request
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import episode  # noqa: E402
ENGINE = os.environ.get("VOICEVOX_URL", "http://localhost:50021")

# 話者ごとの設定。id は VOICEVOX のスタイル ID、pan は左右の位置（-1 左 〜 0 中央 〜 1 右）
SPEAKERS = {
    "めたん": {"slug": "metan", "id": 2, "speedScale": 1.0, "pan": -0.35},
    "ずんだもん": {"slug": "zundamon", "id": 3, "speedScale": 1.18, "pan": 0.35},
    # 第3弾のデモで返事をする voice-chat のキャラ。解説役とは別人なので中央から鳴らし、速さは voice-chat の設定に合わせる
    "パソコンのずんだもん": {"slug": "pc_zundamon", "id": 3, "speedScale": 1.15, "pan": 0.0, "base": "ずんだもん"},
    "パソコンのめたん": {"slug": "pc_metan", "id": 2, "speedScale": 1.0, "pan": 0.0, "base": "めたん"},
    # 第3弾のデモで voice-chat に話しかける役（冥鳴ひまり）。解説の 2 人と聞き分けやすいよう別の声にし、中央から鳴らす
    "ひまり": {"slug": "himari", "id": 14, "speedScale": 1.0, "pan": 0.0, "sing_id": 3014},
    "つむぎ": {"slug": "tsumugi", "id": 8, "speedScale": 1.0, "pan": 0.0},
    # 第7弾の読者会で HumanLM が演じる読者（2026-11-29 のオーディションで決定）。話し言葉なので速めにする
    "ミオ": {"slug": "mio", "id": 99, "speedScale": 1.2, "pan": 0.0},  # 離途。進化生物学の院生
    "ユカ": {"slug": "yuka", "id": 16, "speedScale": 1.4, "pan": 0.0},  # 九州そら。ハード SF が苦手な人
    # 第7弾外伝（sp02）のサシ飲み対談パート（2026-11-30 のオーディションで決定）
    "ケンジ": {"slug": "kenji", "id": 99, "speedScale": 1.2, "pan": -0.25},  # 離途。計測機器メーカーの技術者
    "オレ": {"slug": "ore", "id": 21, "speedScale": 1.15, "pan": 0.25},     # 剣崎雌雄。制作者本人役
    # 番外編の落語の出囃子・追い出し太鼓。声は合成せず、direction.tsv の sound 列の wav をそのまま鳴らす
    "お囃子": {"slug": "ohayashi", "id": None, "speedScale": 1.0, "pan": 0.0},
    # 第12弾の音声認識 6 台。声は Irodori-TTS v5 Small（voice/asr_bench/irodori_voices.py の PICKS）。中央から鳴らす
    "Haas": {"slug": "asr_haas", "id": None, "speedScale": 1.0, "pan": 0.0, "irodori": "haas"},
    "Kanaria": {"slug": "asr_kanaria", "id": None, "speedScale": 1.0, "pan": 0.0, "irodori": "kanaria"},
    "Nano": {"slug": "asr_nano", "id": None, "speedScale": 1.0, "pan": 0.0, "irodori": "nano"},
    "Whisper": {"slug": "asr_whisper", "id": None, "speedScale": 1.0, "pan": 0.0, "irodori": "whisper"},
    "Parakeet": {"slug": "asr_parakeet", "id": None, "speedScale": 1.0, "pan": 0.0, "irodori": "parakeet"},
    "Qwen": {"slug": "asr_qwen", "id": None, "speedScale": 1.0, "pan": 0.0, "irodori": "qwen"},
    # 第14弾の吹替翻訳家（voice/asr_bench/characters.md の 7）
    "伊達": {"slug": "date", "id": None, "speedScale": 1.0, "pan": 0.0, "irodori": "date"},
    # 第15弾の GPT-6 Luna（必修の単位があぶない学生）。声は冥鳴ひまり（2026-12-24 の試聴で決定）。中央から鳴らす
    "Luna": {"slug": "luna", "id": 14, "speedScale": 1.0, "pan": 0.0},
}
# Irodori の声は VOICEVOX より 8 dB ほど大きい（ep12 で Irodori −16 LUFS 前後、VOICEVOX −24 前後）ので、行ごとにここへそろえる
IRODORI_LUFS = -24.0
IRODORI_PY = os.environ.get("IRODORI_PY", os.path.join(HERE, "asr_bench", "out", "Irodori-TTS", ".venv", "bin", "python"))
VOICE_RATE = 24000  # VOICEVOX の出力（16bit モノラル）。sound 列の wav はこれに合わせて読み込む
GAP_SEC = 0.35  # all.wav で行と行の間に入れる無音（direction.tsv の gap で上書き）
ACCENT = os.environ.get("ACCENT", "")  # mecari / voicevox。空なら accent_for で決める


def load_tsv(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def replace_words(text, words):
    """表記 → 読みの置き換え。長い表記から先に当てる（Linux より Arch Linux を優先）。"""
    for surface, reading in sorted(words, key=lambda w: len(w[0]), reverse=True):
        if surface.isascii():
            # 英字の語の途中には当てない（CUDA0 のように数字が続くのは当てる）
            text = re.sub(rf"(?<![A-Za-z0-9_]){re.escape(surface)}(?![A-Za-z_])", reading, text)
        else:
            text = text.replace(surface, reading)
    return text


def line_words(yomi):
    """direction.tsv の yomi 列（表記=読み;表記=読み）を分解する。"""
    return [tuple(p.split("=", 1)) for p in (yomi or "").split(";") if "=" in p]


def apply_dict(text, yomi, episode_words, common):
    for words in (line_words(yomi), episode_words, common):
        text = replace_words(text, words)
    # 日本語と英数字の間の半角スペースは読み上げで間が空くので取り除く
    return re.sub(r"(?<=[^\x00-\x7f]) +| +(?=[^\x00-\x7f])", "", text)


def post(path, params, body=None):
    url = f"{ENGINE}{path}?{urllib.parse.urlencode(params)}"
    data = json.dumps(body).encode() if body is not None else b""
    req = urllib.request.Request(url, data=data, method="POST",
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req) as res:
        return res.read()


def style_ids():
    """話者名 → {スタイル名: ID}"""
    with urllib.request.urlopen(f"{ENGINE}/speakers") as res:
        data = json.load(res)
    names = {"めたん": "四国めたん", "ずんだもん": "ずんだもん"}
    out = {}
    for short, full in names.items():
        sp = next(s for s in data if s["name"] == full)
        out[short] = {st["name"]: st["id"] for st in sp["styles"]}
    return out


def voice_for(r, direction, styles):
    """行の話者設定に、direction.tsv の指定を重ねる。"""
    spk = dict(SPEAKERS[r["speaker"]])
    d = direction.get(r["no"], {})
    if d.get("style"):
        spk["id"] = styles[spk.get("base", r["speaker"])][d["style"]]
    if d.get("intonation"):
        spk["intonationScale"] = float(d["intonation"])
    if d.get("speed"):  # その行だけ話す速さを変える（番外編の落語から。テンポを上げたい掛け合いに）
        spk["speedScale"] = float(d["speed"])
    return spk


SING_QUERY_SPEAKER = 6000  # 楽譜から歌い方（音の高さと長さ）を作る歌い手（波音リツ）。声はその行の話者で出す
FADE_SEC = 5.0  # 歌の行は、終わりをこの秒数かけてフェードアウトする（楽譜の JSON の fade で変えられる）


def save_wav(path, data):
    """WAV を書く。別の名前に書いてから置き換えるので、途中で失敗しても前の音声は残り、半端なファイルもできない
    （半端な WAV が残ると、次に動かしたとき合成済みとして飛ばされ、all.wav を作るところで落ちる）。"""
    with open(path + ".tmp", "wb") as f:
        f.write(data)
    os.replace(path + ".tmp", path)


def sing_line(base, spk, score_name):
    """direction.tsv の sing 列に書いた楽譜（その回のフォルダの .txt か JSON）を、話者の声で歌わせる。

    .txt は voice/score.py の書き方（音名と長さを並べ、| の右に歌詞）。

    VOICEVOX の歌は 2 段階: /sing_frame_audio_query で楽譜から歌い方を作り、/frame_synthesis で声にする。
    長い楽譜を一度に渡すと推論に失敗するので、楽譜の休符（key が null）で区切ってフレーズごとに歌わせ、つなぐ。
    口パクは付けないので、口パク用のクエリは空にしておく。
    """
    with open(episode.path(score_name)) as f:
        if score_name.endswith(".txt"):  # 音名と長さを並べたテキスト（voice/score.py の書き方）
            import score
            score_file = score.convert(f.read())
        else:
            score_file = json.load(f)
    notes = score_file["notes"]
    phrases, cur = [], []
    for n in notes:
        if n["key"] is None and cur:
            phrases.append(cur)
            cur = []
        cur.append(n)
    if any(n["key"] is not None for n in cur):
        phrases.append(cur)
    params, frames = None, bytearray()
    rest = {"key": None, "frame_length": 10, "lyric": ""}
    for ph in phrases:
        score = {"notes": ([] if ph[0]["key"] is None else [rest]) + ph + [rest]}
        q = json.loads(post("/sing_frame_audio_query", {"speaker": SING_QUERY_SPEAKER}, score))
        with wave.open(io.BytesIO(post("/frame_synthesis", {"speaker": spk["sing_id"]}, q))) as w:
            params = params or w.getparams()
            frames += w.readframes(w.getnframes())
    # 楽譜の gain で全体の音量を、fade で終わりを絞る秒数を変えられる。16bit モノラル
    n, fade = len(frames) // 2, int(score_file.get("fade", FADE_SEC) * params.framerate)
    gain = score_file.get("gain", 1.0)
    samples = array.array("h", bytes(frames))
    for i in range(n):
        k = gain * (min(1.0, (n - i) / fade) if fade else 1.0)
        samples[i] = int(samples[i] * k)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setparams(params)
        w.writeframes(samples.tobytes())
    save_wav(base + ".wav", buf.getvalue())
    with open(base + ".json", "w") as f:
        json.dump({"accent_phrases": [], "speedScale": 1.0, "prePhonemeLength": 0.0}, f)


def sound_line(base, name):
    """direction.tsv の sound 列の wav（その回のフォルダからの場所）を、声の代わりにその行の音にする。
    all.wav につなげるよう、VOICEVOX と同じ 24kHz・16bit・モノラルに直す。口パクはしない。"""
    src = episode.path(name)
    if not os.path.exists(src):
        raise SystemExit(f"音のファイルがありません: {src}（番外編のお囃子なら demo/debayashi.py で作る）")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-ar", str(VOICE_RATE), "-ac", "1",
                    "-sample_fmt", "s16", base + ".wav.tmp.wav"], check=True)
    os.replace(base + ".wav.tmp.wav", base + ".wav")
    with open(base + ".json", "w") as f:
        json.dump({"accent_phrases": [], "speedScale": 1.0, "prePhonemeLength": 0.0}, f)


def integrated_lufs(path):
    """ffmpeg の ebur128 で測った、ファイル全体のラウドネス（LUFS）"""
    log = subprocess.run(["ffmpeg", "-nostats", "-i", path, "-af", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", log)[-1])


def irodori_lines(jobs):
    """Irodori で作る行をまとめて作る。jobs は (base, 話者の irodori キー, 文)。
    48kHz で書かれるので、IRODORI_LUFS に音量をそろえ、sound_line と同じく 24kHz・16bit・モノラルに直し、口パクなしのクエリを置く。"""
    if not jobs:
        return
    if not os.path.exists(IRODORI_PY):
        raise SystemExit(f"Irodori の環境がありません: {IRODORI_PY}（voice/asr_bench/notes.md の「Irodori」。IRODORI_PY で変えられる）")
    list_path = os.path.join(os.path.dirname(jobs[0][0]), "irodori_jobs.tsv")
    with open(list_path, "w", encoding="utf-8") as f:
        for base, key, text in jobs:
            f.write(f"{base}.48k.wav\t{key}\t{text}\n")
    subprocess.run([IRODORI_PY, os.path.join(HERE, "asr_bench", "irodori_voices.py"), "batch", list_path], check=True)
    for base, key, text in jobs:
        gain = IRODORI_LUFS - integrated_lufs(base + ".48k.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", base + ".48k.wav", "-af", f"volume={gain:.2f}dB",
                        "-ar", str(VOICE_RATE), "-ac", "1", "-sample_fmt", "s16", base + ".wav.tmp.wav"], check=True)
        os.replace(base + ".wav.tmp.wav", base + ".wav")
        os.remove(base + ".48k.wav")
        with open(base + ".json", "w") as f:
            json.dump({"accent_phrases": [], "speedScale": 1.0, "prePhonemeLength": 0.0, "irodori": text}, f, ensure_ascii=False)
    os.remove(list_path)


def accent_for(base):
    """その行のアクセントをどちらで作るか。ACCENT があればそれ、前に作ったクエリがあればそれと同じ（印がなければ VOICEVOX）、
    なければ Mecari。"""
    if ACCENT:
        return ACCENT
    if os.path.exists(base + ".json"):
        with open(base + ".json") as f:
            return json.load(f).get("accent", "voicevox")
    return "mecari"


_MECARI = None


def mecari():
    """voice/mecari.py。Mecari が入っていなければ None（注意は 1 回だけ出す）。"""
    global _MECARI
    if _MECARI is None:
        sys.path.insert(0, HERE)
        import mecari as m
        _MECARI = m if m.available() else False
        if not _MECARI:
            print(f"Mecari がないので、アクセントは VOICEVOX のまま作る（{m.BIN}。README の「Mecari」）", file=sys.stderr)
    return _MECARI or None


def make_query(text, spk, kana=None, accent="voicevox"):
    q = json.loads(post("/audio_query", {"speaker": spk["id"], "text": text}))
    if kana:
        # direction.tsv の kana 列（AquesTalk 風の記法）で、読みと区切りとアクセントを丸ごと置き換える
        q["accent_phrases"] = json.loads(post("/accent_phrases", {"speaker": spk["id"], "text": kana, "is_kana": "true"}))
        q["kana"] = kana
    elif accent == "mecari" and mecari():
        # 読みと無声化は VOICEVOX のまま、句の区切りとアクセントを Mecari にする。読みが食い違えば VOICEVOX のまま
        merged = mecari().merge(q["kana"], mecari().tokens(text))
        if merged and merged != q["kana"]:
            q["accent_phrases"] = json.loads(post("/accent_phrases", {"speaker": spk["id"], "text": merged, "is_kana": "true"}))
            q["kana"] = merged
        q["accent"] = "mecari"
        q["accent_merged"] = merged is not None
    q["speedScale"] = spk["speedScale"]
    if "intonationScale" in spk:
        q["intonationScale"] = spk["intonationScale"]
    return q


def pan_stereo(frames, pan):
    """16bit モノラルを、左右の音量の合計が変わらない配分（定パワーパン）でステレオにする。"""
    angle = (pan + 1) * math.pi / 4
    gl, gr = math.cos(angle) * math.sqrt(2), math.sin(angle) * math.sqrt(2)
    mono = array.array("h", frames)
    out = array.array("h", bytes(len(frames) * 2))
    out[0::2] = array.array("h", (max(-32768, min(32767, int(v * gl))) for v in mono))
    out[1::2] = array.array("h", (max(-32768, min(32767, int(v * gr))) for v in mono))
    return out.tobytes()


def wav_frames(path):
    with wave.open(path, "rb") as w:
        return w.getparams(), w.readframes(w.getnframes())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="既存の wav も作り直す")
    ap.add_argument("--only", help="合成する行番号（カンマ区切り）")
    ap.add_argument("--kana", nargs="?", const="ascii", choices=["ascii", "all"],
                    help="合成せず読みを表示する（all で全行、省略時は英字を含む行だけ）")
    args = ap.parse_args()

    rows = load_tsv(episode.path("script.tsv"))
    # 立ち絵 1 枚で出る回（第14弾から、cast.py）は、立ち位置に合わせて左右に振る
    if os.path.exists(episode.path("cast.py")):
        for name, c in episode.module("cast").CAST.items():
            SPEAKERS[name] = {**SPEAKERS[name], "pan": c["pan"]}
    words = [(w["surface"], w["reading"]) for w in load_tsv(episode.path("dict.tsv"))]
    common = [(w["surface"], w["reading"]) for w in load_tsv(os.path.join(HERE, "dict_common.tsv"))]
    direction = {d["no"]: d for d in load_tsv(episode.path("direction.tsv"))}
    styles = style_ids()
    only = {int(n) for n in args.only.split(",")} if args.only else None
    out_dir = episode.VOICE_OUT
    os.makedirs(out_dir, exist_ok=True)

    def text_of(r):
        return apply_dict(r["text"], direction.get(r["no"], {}).get("yomi"), words, common)

    def base_of(r):
        return os.path.join(out_dir, f"{int(r['no']):03d}_{SPEAKERS[r['speaker']]['slug']}")

    if mecari():  # Mecari は呼ぶたびにモデルを読むので、まとめて先に通しておく
        mecari().prefetch([text_of(r) for r in rows if SPEAKERS[r["speaker"]].get("id")])

    if args.kana:
        for r in rows:
            if direction.get(r["no"], {}).get("sound") or SPEAKERS[r["speaker"]].get("irodori"):
                continue
            if args.kana == "all" or any(c.isascii() and c.isalpha() for c in r["text"]):
                q = make_query(text_of(r), voice_for(r, direction, styles), direction.get(r["no"], {}).get("kana"),
                               accent_for(base_of(r)))
                print(f"{r['no']:>3} {r['text']}\n    {q['kana']}")
        return

    tagged = ({t["no"]: t["text"] for t in load_tsv(episode.path("irodori.tsv"))}
              if os.path.exists(episode.path("irodori.tsv")) else {})
    jobs = []
    for r in rows:
        no, spk = int(r["no"]), SPEAKERS[r["speaker"]]
        base = os.path.join(out_dir, f"{no:03d}_{spk['slug']}")
        if only is not None and no not in only:
            continue
        if only is None and not args.force and os.path.exists(base + ".wav"):
            continue
        if spk.get("irodori"):
            jobs.append((base, spk["irodori"], tagged.get(r["no"], r["text"])))
            continue
        spk = voice_for(r, direction, styles)
        if direction.get(r["no"], {}).get("sound"):
            sound_line(base, direction[r["no"]]["sound"])
            print(f"{no:03d} {r['speaker']}: （音）{direction[r['no']]['sound']}", file=sys.stderr)
            continue
        if direction.get(r["no"], {}).get("sing"):
            sing_line(base, spk, direction[r["no"]]["sing"])
            print(f"{no:03d} {r['speaker']}: （歌）{direction[r['no']]['sing']}", file=sys.stderr)
            continue
        q = make_query(text_of(r), spk, direction.get(r["no"], {}).get("kana"), accent_for(base))
        save_wav(base + ".wav", post("/synthesis", {"speaker": spk["id"]}, q))
        # 口パク用に、モーラごとの長さを含むクエリも残す
        with open(base + ".json", "w") as f:
            json.dump(q, f, ensure_ascii=False)
        print(f"{no:03d} {r['speaker']}: {r['text'][:30]}", file=sys.stderr)
    irodori_lines(jobs)

    # 全行をつないだ all.wav と、各行の開始・終了時刻 timeline.tsv を作る
    params, chunks, timeline, t = None, [], [], 0.0
    for r in rows:
        no, spk = int(r["no"]), SPEAKERS[r["speaker"]]
        path = os.path.join(out_dir, f"{no:03d}_{spk['slug']}.wav")
        if not os.path.exists(path):
            print(f"未合成: {path}", file=sys.stderr)
            return 1
        p, frames = wav_frames(path)
        params = params or p
        d = direction.get(r["no"], {})
        if chunks:  # 1 行目の前には間を入れない
            gap = float(d["gap"]) if d.get("gap") else GAP_SEC
            chunks.append(b"\0" * int(gap * p.framerate) * p.sampwidth * 2)
            t += gap
        dur = len(frames) / (p.sampwidth * p.nchannels * p.framerate)
        timeline.append((no, r["speaker"], round(t, 3), round(t + dur, 3), d.get("motion", ""), r["text"]))
        chunks.append(pan_stereo(frames, spk["pan"]))  # 立ち位置に合わせて左右に振る
        t += dur
    with wave.open(os.path.join(out_dir, "all.wav"), "wb") as w:
        w.setparams(params._replace(nchannels=2))
        w.writeframes(b"".join(chunks))
    with open(os.path.join(out_dir, "timeline.tsv"), "w") as f:
        f.write("no\tspeaker\tstart\tend\tmotion\ttext\n")
        for row in timeline:
            f.write("\t".join(map(str, row)) + "\n")
    print(f"all.wav: {t:.1f} 秒 / {len(rows)} 行", file=sys.stderr)


if __name__ == "__main__":
    sys.exit(main())
