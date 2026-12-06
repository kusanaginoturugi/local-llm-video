#!/usr/bin/env python3
"""英語字幕（subtitles_en.tsv）を、agy の gemini-4-hydrogen-medium に見直させ、怪しい行と直した訳を一覧にする。

  python3 video/review_en.py            # いちばん新しい回
  EPISODE=ep11 python3 video/review_en.py

translate_srt.py で訳したあとに使う。Claude Code が全行を読む代わりに、ここで挙がった行だけを確かめて、
採る直しを subtitles_en.tsv に書き、translate_srt.py --srt で SRT を作り直す。
ep10 で測ったとき、意味の間違い 7 行のうち 6 行を拾い、挙げた 12 行のうち外れは 1 行だった（102 秒、
Gemini の週の枠の 1% ほど。video/translate_bench/notes.md）。

結果は out/video/review_en.tsv（no / 何が違うか / 日本語 / 今の訳 / 直した訳）にも書く。
モデルは REVIEW_MODEL で変えられる（agy models で一覧）。
"""
import csv
import os
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import episode  # noqa: E402

MODEL = os.environ.get("REVIEW_MODEL", "gemini-4-hydrogen-medium")
TSV = episode.path("subtitles_en.tsv")
RESULT = os.path.join(episode.VIDEO_OUT, "review_en.tsv")

PROMPT = """以下は、日本語の解説動画『ローカル LLM で遊ぼう』（キャラクターの掛け合い）の字幕と、その英訳です（TSV: no, speaker, ja, en）。
話し手: めたん（説明役の女の子）、ずんだもん（マスコット）、つむぎ（ギャル）。

英訳のうち、日本語と意味が変わっている行だけを挙げてください。
見るのは、取り違え・抜け・足しすぎ・主語や話し手の取り違え・数字の間違い・前後の行と食い違う用語です。
言い回しが少しぎこちないだけの行は挙げないでください。ファイルの読み書きやツールは使わず、答えだけを書いてください。

答えは TSV だけで、1 行に 1 つ: no<TAB>何が違うか（日本語で短く）<TAB>直した英訳
間違いがなければ「なし」とだけ書いてください。

"""


def main():
    if not os.path.exists(TSV):
        sys.exit(f"{TSV} がありません（先に video/translate_srt.py）")
    with open(TSV, newline="") as f:
        text = f.read()
        f.seek(0)
        rows = {r["no"]: r for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)}
    t0 = time.time()
    # リポジトリを読みにいかないように、空のフォルダで動かす
    with tempfile.TemporaryDirectory() as cwd:
        res = subprocess.run(["agy", "-p", PROMPT + text, "--model", MODEL, "--sandbox"], cwd=cwd,
                             capture_output=True, text=True, timeout=1800)
    if res.returncode != 0:
        sys.exit(f"agy が失敗しました（{res.returncode}）: {res.stderr.strip()[-500:]}")
    found = []
    for line in res.stdout.splitlines():
        parts = line.split("\t")
        no = parts[0].strip()
        if len(parts) >= 3 and no in rows:
            found.append((no, parts[1].strip(), parts[2].strip()))
    os.makedirs(episode.VIDEO_OUT, exist_ok=True)
    with open(RESULT, "w") as f:
        f.write("no\tproblem\tja\ten\tsuggestion\n")
        for no, problem, fix in found:
            f.write(f"{no}\t{problem}\t{rows[no]['ja']}\t{rows[no]['en']}\t{fix}\n")
    print(f"{len(rows)} 行を {time.time() - t0:.0f} 秒で見直した（{MODEL}）", file=sys.stderr)
    if not found:
        if res.stdout.strip() != "なし":
            print("答えを読み取れませんでした:\n" + res.stdout)
        else:
            print("意味の変わっている行は挙がりませんでした。")
    else:
        print(f"怪しい行（{len(found)} 行）。外れも混ざるので、日本語と見比べて採るものだけ subtitles_en.tsv に書く:")
        for no, problem, fix in found:
            print(f"\n{no} {problem}\n  ja:  {rows[no]['ja']}\n  今:  {rows[no]['en']}\n  案:  {fix}")
    print(RESULT, file=sys.stderr)


if __name__ == "__main__":
    main()
