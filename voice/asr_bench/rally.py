#!/usr/bin/env python3
"""ラリー形式の順位（第12弾の本番の組み立て）。voice/asr_bench.py score のあとに流す。

  python3 voice/asr_bench/rally.py   # → 各ステージの結果と総合順位を表示、voice/asr_bench/out/rally.json

ステージは決まった順に走る。本物のラリーと同じく、各ステージのタイムの合計で総合順位を決める。
タイム = 基準タイム ×（1 + 損）。損は誤り率（数のステージは取りこぼした割合、SSS は RTF）。基準はふつうのステージ 5 分、SSS 30 秒（--ss で変える）。
SSS（スーパースペシャルステージ）は GPU の処理の速さ（SSS）と VRAM の使用量（SSS2）。CPU の速さは本番前のシェイクダウン（総合に入らない）。
SS9（辞書持ち込み）は走ったあとでキャンセル（プロンプトを受け取れるのが一部のモデルだけなので）。Kanaria は GPU で動かないので、GPU の SSS も CPU で走る。
決めた経緯は notes.md の「ラリー」。
"""
import argparse
import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
STAGE_LEN = 300  # ふつうのステージの基準タイム（秒）
NOT_COUNTED = {"SD": "シェイクダウン", "SS9": "キャンセル"}  # 走るがタイムは総合に入らない（SS9 は走ったあとでキャンセル）
SS_LEN = 30      # SSS（とシェイクダウン）の基準タイム（秒）。本物のラリーのスーパーSS がふつうのステージの 1/10 ほどの長さなのに合わせた
AUDIO_SEC = 7903.2  # 1,541 行の声の長さ（131.7 分）
VRAM_MIB = 12288  # RTX 3060 の VRAM（SSS2 の損 = 使った VRAM ÷ これ）
KANA_LEN = 54396   # 1,541 行の読みのカナの字数（耳点の分母。どのモデルも同じ）

CARS = [  # (結果の名前, ゼッケン, 表示名, キャラ, 絵文字)
    ("haas.gpu", 1, "Haas", "町内会長のゲンさん", "🏮"),
    ("kanaria.cpu", 2, "Kanaria", "昭和の帳簿係のおねえさん", "🧮"),
    ("nano.gpu", 3, "Transcribe 2 Nano", "帰国子女の新入社員", "🔰"),
    ("whisper.gpu", 4, "Whisper large-v3", "往年のスター", "🌹"),
    ("parakeet.gpu", 5, "Parakeet", "早口のインコ", "🦜"),
    ("qwen3asr.gpu", 6, "Qwen3-ASR", "お寺育ちの小坊主", "📿"),
]


def lines(name):
    with open(os.path.join(OUT, name + ".lines.tsv")) as f:
        return list(csv.DictReader(f, delimiter="\t"))


def rate(rows, e, n, group=None):
    rs = [r for r in rows if group is None or group in r["groups"].split(",")]
    return sum(int(r[e]) for r in rs) / sum(int(r[n]) for r in rs)


def rtf(name, device):
    key = name.split(".")[0]
    path = os.path.join(HERE, f"{key}.{device}.json")
    if not os.path.exists(path):  # Kanaria は CPU だけ
        path = os.path.join(HERE, f"{key}.cpu.json")
    if not os.path.exists(path):
        path = os.path.join(HERE, f"{key}.cpu.limit200.json")
    with open(path) as f:
        m = json.load(f)
    # json の rtf は 4 桁に丸めてあるので、時間から計算し直す（読み込みの時間を除く。asr_bench.py の run と同じ）
    return max(m["total_sec"] - m["load_sec"], 0) / m["audio_sec"]


def vram(name):
    """GPU 全体の VRAM の増分の最大（MiB）。CPU だけで動くモデルは 0"""
    with open(os.path.join(HERE, name + ".json")) as f:
        m = json.load(f)
    return m["max_vram_mib"] if m["device"] == "gpu" else 0


def best_dict(name):
    """辞書を持ち込める条件（後処理の辞書・プロンプト）のうち、いちばんよい字幕の誤り率と、その条件"""
    cands = [(name + "+後処理辞書", "後処理の辞書"), (name + ".prompt", "プロンプト")]
    got = [(rate(lines(c), "e", "n"), how) for c, how in cands if os.path.exists(os.path.join(OUT, c + ".lines.tsv"))]
    return min(got)


# (記号, 名前, 何で競うか, 小さいほうがよいか, 値を出す関数, 表示)
STAGES = [
    ("SD", "シェイクダウン（CPU）", "本番前の試走。131.7 分の声を CPU だけで書き取りきる時間（先頭 200 行の速さから）。タイムは総合に入らない。声の長さより遅ければリタイア", True,
     lambda n, r: rtf(n, "cpu") * AUDIO_SEC, lambda v: f"{v:.0f} 秒" if v < 3600 else f"{v / 3600:.1f} 時間"),
    ("SSS", "GPU スーパースペシャル", "131.7 分の声を書き取りきる時間（GPU。Kanaria は CPU で出走）", True,
     lambda n, r: rtf(n, "gpu") * AUDIO_SEC, lambda v: f"{v:.0f} 秒"),
    ("SS1", "めたんステージ", "めたんの行の字幕の誤り率（辞書なし）", True,
     lambda n, r: rate(r, "e", "n", "めたん"), lambda v: f"{v:.2%}"),
    ("SS2", "ずんだもんステージ", "ずんだもんの行の字幕の誤り率", True,
     lambda n, r: rate(r, "e", "n", "ずんだもん"), lambda v: f"{v:.2%}"),
    ("SS3", "つむぎステージ", "つむぎの行の字幕の誤り率", True,
     lambda n, r: rate(r, "e", "n", "つむぎ"), lambda v: f"{v:.2%}"),
    ("SS4", "ひとことステージ", "5 字以下の短い行の字幕の誤り率", True,
     lambda n, r: rate(r, "e", "n", "短い行"), lambda v: f"{v:.2%}"),
    ("SS5", "英字ステージ", "英字を含む行の字幕の誤り率", True,
     lambda n, r: rate(r, "e", "n", "英字"), lambda v: f"{v:.2%}"),
    ("SS6", "用語ステージ", "用語集の言葉を正しく書けた数（885 か所、辞書なし）", False,
     lambda n, r: sum(int(x["term_ok"]) for x in r), lambda v: f"{v} / 885"),
    ("SSS2", "VRAM スーパースペシャル", "書き取りのあいだに増えた VRAM の最大（RTX 3060 の 12GB のうち。Kanaria は CPU で出走して 0）", True,
     lambda n, r: vram(n), lambda v: f"{v:,} MiB"),
    ("SS7", "一字一句ステージ", "台本と一字一句同じに書けた行（1,541 行）", False,
     lambda n, r: sum(int(x["e"]) == 0 for x in r), lambda v: f"{v} 行"),
    ("SS8", "地獄耳ステージ", "書き取りを読みのカナにしたときの誤り（耳点。54,396 字のうち何字ずれたか）", True,
     lambda n, r: sum(int(x["ke"]) for x in r), lambda v: f"{v / KANA_LEN:.2%}（{v} 字）"),
    ("SS9", "辞書持ち込みステージ", "辞書を持ち込んでよい。後処理の辞書かプロンプトの、よいほうの字幕の誤り率", True,
     lambda n, r: best_dict(n)[0], lambda v: f"{v:.2%}"),
]


def loss(code, v):
    """ステージの値を「損」にする（0 が完璧）。誤り率はそのまま、数は取りこぼした割合、SSS は RTF"""
    if code == "SS6":
        return 1 - v / 885
    if code == "SS7":
        return 1 - v / 1541
    if code == "SS8":
        return v / KANA_LEN
    if code in ("SSS", "SD"):
        return v / AUDIO_SEC
    if code == "SSS2":
        return v / VRAM_MIB
    return v


def clock(sec):
    m, s = divmod(sec, 60)
    return f"{int(m)}:{s:05.2f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ss", type=float, default=SS_LEN, help="SSS の基準タイム（秒）。ふつうのステージは %d 秒" % STAGE_LEN)
    args = ap.parse_args()
    rows = {c[0]: lines(c[0]) for c in CARS}
    order = [c[0] for c in CARS]
    total = {n: 0.0 for n in order}
    wins = {n: 0 for n in order}
    stages = []
    for code, title, what, lower, get, fmt in STAGES:
        base = args.ss if code in ("SSS", "SSS2", "SD") else STAGE_LEN
        counted = code not in NOT_COUNTED
        vals = {n: get(n, rows[n]) for n in rows}
        times = {n: round(base * (1 + loss(code, vals[n])), 2) for n in rows}
        best = min(times.values())
        res = []
        for n in order:
            pos = sum(1 for o in times if times[o] < times[n])
            retired = code == "SD" and vals[n] > AUDIO_SEC  # 声の長さより遅い：時間切れでリタイア
            if counted:
                total[n] = round(total[n] + times[n], 2)
                wins[n] += pos == 0
            note = best_dict(n)[1] if code == "SS9" else ("CPU" if code in ("SSS", "SSS2") and n.startswith("kanaria") else "")
            note = "リタイア：時間切れ" if retired else note
            res.append({"順位": pos + 1, "結果": n, "値": vals[n], "表示": fmt(vals[n]), "注": note,
                        "タイム": times[n], "差": round(times[n] - best, 2)})
        res.sort(key=lambda x: (x["順位"], order.index(x["結果"])))
        standing = sorted(order, key=lambda n: total[n])
        lead = total[standing[0]]
        stages.append({"記号": code, "名前": title, "競うもの": what, "基準タイム": base, "結果": res,
                       "総合に入らない": NOT_COUNTED.get(code, ""),
                       "総合": [{"結果": n, "タイム": total[n], "差": round(total[n] - lead, 2)} for n in standing]})
    final = stages[-1]["総合"]
    out = {"基準タイム": {"ステージ": STAGE_LEN, "SSS": args.ss},
           "出走": [dict(zip(("結果", "ゼッケン", "名前", "キャラ", "絵文字"), c)) for c in CARS],
           "ステージ": stages,
           "最終": [{"順位": i + 1, **f, "ステージ優勝": wins[f["結果"]]} for i, f in enumerate(final)]}
    with open(os.path.join(OUT, "rally.json"), "w") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)

    name = {c[0]: c[2] for c in CARS}
    for s in stages:
        print(f"\n{s['記号']} {s['名前']}（基準 {clock(s['基準タイム'])}）{'【' + s['総合に入らない'] + '】' if s['総合に入らない'] else ''}：{s['競うもの']}")
        for r in s["結果"]:
            print(f"  {r['順位']}. {name[r['結果']]:18} {clock(r['タイム']):>8} +{r["差"]:6.2f}  {r['表示']} {r['注']}")
        print("  総合：" + " / ".join(f"{name[t['結果']]} +{t["差"]:.2f}" for t in s["総合"]))
    print("\n最終順位")
    for f in out["最終"]:
        print(f"  {f['順位']}. {name[f['結果']]:18} {clock(f['タイム'])}  +{f["差"]:.2f}（ステージ優勝 {f['ステージ優勝']}）")


if __name__ == "__main__":
    main()
