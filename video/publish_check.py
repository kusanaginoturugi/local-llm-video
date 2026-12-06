#!/usr/bin/env python3
"""公開する前に、YouTube に渡すものがそろっていて古くないかを、まとめて確かめる。

  python3 video/publish_check.py          # いちばん新しい回
  EPISODE=ep11 python3 video/publish_check.py

見るもの: 動画（作り直しが要らないか）・音量・字幕ファイル（日本語と英語）・概要欄（「これまでの回」の URL）・サムネイル・
読みの確認の記録・辞書を直したあとの合成し直し。1 つでもだめなら終了コード 1 で終わる。
合成し直しを見るのに VOICEVOX ENGINE が要る。
"""
import os
import re
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "voice"))
import render  # noqa: E402
import episode  # noqa: E402

VIDEO = os.path.join(render.OUT, "video.mp4")
SRT = os.path.join(render.OUT, "subtitles.srt")
DESC = os.path.join(render.OUT, "description.txt")
THUMB = os.path.join(render.OUT, "thumbnail.png")
TIMELINE = os.path.join(render.VOICE, "timeline.tsv")
# 動画の中身を決めるファイル。どれかが動画より新しければ、作り直しが要る
VIDEO_SOURCES = [os.path.join(render.VOICE, "all.wav"), TIMELINE, episode.path("script.tsv"),
                 episode.path("slides.py"), episode.path("screens.tsv"), episode.path("direction.tsv")]


def newer(path, sources):
    """path より新しい sources のファイル名（path が無ければ None）。"""
    if not os.path.exists(path):
        return None
    t = os.path.getmtime(path)
    return [os.path.relpath(s, episode.DIR) for s in sources if os.path.exists(s) and os.path.getmtime(s) > t]


def check_video():
    stale = newer(VIDEO, VIDEO_SOURCES)
    if stale is None:
        return False, "out/video/video.mp4 がありません（video/render.py）"
    if stale:
        return False, f"動画より新しいファイルがあります: {', '.join(stale)}（video/render.py で作り直す）"
    return True, "video.mp4"


def check_loudness():
    if not os.path.exists(VIDEO):
        return False, "動画がないので測れません"
    m = render.measure_loudness(VIDEO)
    i, tp = float(m["input_i"]), float(m["input_tp"])
    ok = abs(i - render.TARGET_LUFS) <= render.LUFS_TOLERANCE and tp <= render.TARGET_TP + 0.5
    return ok, f"{i:.1f} LUFS / TP {tp:.1f} dBFS（目標 {render.TARGET_LUFS:.0f} LUFS、TP {render.TARGET_TP} 以下）"


def check_srt():
    script = episode.path("script.tsv")
    stale = newer(SRT, [TIMELINE, script])
    if stale is None:
        return False, "out/video/subtitles.srt がありません（video/render.py --srt）"
    if not os.path.exists(TIMELINE):
        return False, "out/voice/timeline.tsv がありません（先に voice/synth.py）"
    if stale:
        return False, f"{', '.join(stale)} のほうが新しい（video/render.py --srt で作り直す）"
    with open(script) as f:
        rows = sum(1 for _ in f) - 1
    with open(SRT) as f:
        cues = f.read().count(" --> ")
    if cues != rows:
        return False, f"字幕の区切り {cues} 個と台本の行 {rows} 行が合いません（video/render.py --srt）"
    return True, f"subtitles.srt（{cues} 行）"


def check_srt_en():
    tsv = episode.path("subtitles_en.tsv")
    srt = os.path.join(render.OUT, "subtitles.en.srt")
    stale = newer(srt, [tsv, TIMELINE])
    if not os.path.exists(tsv) or stale is None:
        return False, "英語字幕がありません（video/translate_srt.py で訳して、video/review_en.py で見直す）"
    if not os.path.exists(TIMELINE):
        return False, "out/voice/timeline.tsv がありません（先に voice/synth.py）"
    if stale:
        return False, f"{', '.join(stale)} のほうが新しい（video/translate_srt.py で作り直す）"
    with open(TIMELINE) as f:
        rows = sum(1 for _ in f) - 1
    with open(srt) as f:
        cues = f.read().count(" --> ")
    if cues != rows:
        return False, f"英語字幕の区切り {cues} 個と台本の行 {rows} 行が合いません（video/translate_srt.py）"
    return True, f"subtitles.en.srt（{cues} 行）"


def check_description():
    stale = newer(DESC, [episode.path("meta.py"), TIMELINE, episode.path("screens.tsv")])
    if stale is None:
        return False, "out/video/description.txt がありません（video/render.py --description）"
    if stale:
        return False, f"{', '.join(stale)} のほうが新しい（video/render.py --description で作り直す）"
    text = open(DESC).read()
    # 「■ これまでの回」の各行に URL が付いているか（前の回を公開したあと、入れ忘れやすい）
    m = re.search(r"■ これまでの回\n(.*?)(?:\n\n|\Z)", text, re.S)
    missing = [ln.split("：")[0] for ln in (m.group(1).splitlines() if m else []) if "http" not in ln]
    if missing:
        return False, f"「これまでの回」に URL がない: {'・'.join(missing)}（meta.py に入れる）"
    return True, "description.txt"


def check_thumbnail():
    # meta.py は概要欄を直すたびに新しくなるので、日付では比べない（文言は目で見る）
    if not os.path.exists(THUMB):
        return False, "out/video/thumbnail.png がありません（video/make_thumbnail.py）"
    size = Image.open(THUMB).size
    if size != (1280, 720):
        return False, f"大きさが {size[0]}x{size[1]}（1280x720 にする）"
    return True, "thumbnail.png"


def check_reading():
    notes = episode.path("notes.md")
    if os.path.exists(notes) and "## 読みの確認" in open(notes).read():
        return True, "notes.md に「## 読みの確認」あり"
    return False, "notes.md に「## 読みの確認」がありません（CLAUDE.md の「合成したあと、公開する前に」）"


def check_resynth():
    import check  # voice/check.py
    try:
        stale = check.stale_lines()
    except OSError as e:  # VOICEVOX ENGINE が動いていない
        return False, f"VOICEVOX ENGINE に つながらないので確かめられません（{e}）"
    except SystemExit as e:
        return False, str(e)
    if stale:
        return False, f"辞書や読みが合成したときと違う行: {','.join(stale)}（voice/synth.py --only {','.join(stale)}）"
    return True, "辞書や読みを直したあとの合成し直しなし"


CHECKS = [("動画", check_video), ("音量", check_loudness), ("字幕", check_srt), ("英語字幕", check_srt_en), ("概要欄", check_description),
          ("サムネイル", check_thumbnail), ("読みの確認", check_reading), ("合成し直し", check_resynth)]


def main():
    print(f"公開前の確認: {episode.NAME}")
    bad = 0
    for name, fn in CHECKS:
        ok, msg = fn()
        bad += not ok
        print(f"  {'OK' if ok else 'NG'}  {name}: {msg}", flush=True)
    if bad:
        sys.exit(f"\n{bad} 件だめです。直してからもう一度確かめてください。")
    print("\nそろっています。最後に、制作者が画面を見ずに音だけで通して聞いてください。")


if __name__ == "__main__":
    main()
