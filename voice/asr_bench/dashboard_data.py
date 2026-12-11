#!/usr/bin/env python3
"""計測結果のまとめページ（artifact）に載せるデータを作る。voice/asr_bench.py score のあとに流す。

  python3 voice/asr_bench/dashboard_data.py   # → voice/asr_bench/out/dash_*.json

どのファイルも {rows, meta}。meta にこのスクリプトの中身を入れる（ページで、数字の作り方を確かめられるように）。
"""
import csv
import json
import os
import re
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import asr_bench as b  # noqa: E402

OUT = os.path.join(HERE, "out")
MODELS = [  # (結果の名前, 表示名, キャラ, パラメータ, 使ったファイル GB)
    ("whisper.gpu", "Whisper large-v3", "往年のスター", "1.54B", 3.10),
    ("nano.gpu", "Transcribe 2 Nano", "帰国子女の新人", "0.45B", 0.91),
    ("haas.gpu", "Haas-ja-v1.0", "町内会長のゲンさん", "約0.6B", 0.66),
    ("qwen3asr.gpu", "Qwen3-ASR 1.7B", "お寺育ちの小坊主", "1.7B", 2.18),
    ("kanaria.cpu", "Kanaria v1.0", "昭和の帳簿係のおねえさん", "0.26B", 0.29),
    ("parakeet.gpu", "Parakeet ja", "早口のインコ", "0.6B", 0.66),
]
BLOOPERS = [  # (行, モデルの結果の名前)。珍回答は人が選んだ
    ("ep05_072", "qwen3asr.gpu"), ("ep07_089", "kanaria.cpu"), ("sp02_030", "kanaria.cpu"),
    ("ep02_025", "whisper.gpu"), ("ep01_121", "haas.gpu"), ("ep01_121", "kanaria.cpu"),
    ("ep10_069", "haas.gpu"), ("ep11_027", "haas.gpu"), ("ep11_027", "whisper.gpu"),
    ("sp01_011", "whisper.gpu"), ("ep11_045", "qwen3asr.gpu"), ("ep06_085", "nano.gpu"),
    ("ep11_042", "whisper.gpu"), ("ep01_002", "whisper.gpu"), ("ep05_012", "haas.gpu"),
    ("ep10_062", "haas.gpu"), ("sp01_008", "qwen3asr.gpu"), ("ep04_045", "qwen3asr.gpu.prompt"),
]


ENTRY = {  # 結果の名前 → (作り手, ライセンス, 下馬評)。ラリーのエントリーリスト
    "haas.gpu": ("Third Intelligence", "Apache-2.0", "ホーム。制作者の音声入力で毎日働いている"),
    "kanaria.cpu": ("Parakeet 株式会社", "Apache-2.0", "刺客。最軽量で CPU 専用"),
    "nano.gpu": ("Cohere", "Apache-2.0", "新顔。2026-12-07 に出たばかり"),
    "whisper.gpu": ("OpenAI", "Apache-2.0", "前チャンピオン。最重量"),
    "parakeet.gpu": ("NVIDIA", "CC-BY-4.0", "速さの鬼"),
    "qwen3asr.gpu": ("Qwen（Alibaba）", "Apache-2.0", "新顔。いちばん大きい"),
}
STAGE_NOTE = {  # ステージの短評（rally.md と同じ中身を短く）
    "SD": "本番前の試走（総合に入らない）。Kanaria が 3 分で最速、Whisper は 3 時間半で時間切れのリタイア",
    "SSS": "GPU だと全車速く、差は最大 2.67 秒。Haas と Parakeet は同タイム",
    "SS1": "上位 3 台は 0.80 秒の中。Kanaria はここで 23.80 秒失う",
    "SS2": "ホームのゲンさんがステージ優勝、首位を守る",
    "SS3": "Haas が連勝。つむぎの「あーしは？」は全車外した",
    "SS4": "1 字差で最軽量の Kanaria。Haas が 14.71 秒失い、Nano が首位に",
    "SS5": "Nano と Whisper が 3,755 字のずれで完全に同タイム",
    "SS6": "前チャンピオンが単独優勝で、ついに首位。Nano と 0.37 秒差",
    "SSS2": "Day 3 の頭で逆転。Whisper は VRAM 4GB で 10.13 秒、Nano は 1.5GB で 3.75 秒。Nano が 6.01 秒差の首位に",
    "SS7": "また Nano と Whisper が同タイム。6.01 秒差のまま",
    "SS8": "967 字対 969 字、0.01 秒差の写真判定で Nano。リードは 6.02 秒に",
    "SS9": "走ったあとでキャンセル（用語集をプロンプトで受け取れるのが 2 台だけ）。Whisper の 6.43% はまぼろしに（入っていても 1.24 秒届かない）",
}


def rally(labels):
    with open(os.path.join(OUT, "rally.json")) as f:
        r = json.load(f)
    cars = {c["結果"]: c for c in r["出走"]}
    spec = {m[0]: m for m in MODELS}
    entries = [{"ゼッケン": c["ゼッケン"], "モデル": labels[c["結果"]], "キャラ": c["絵文字"] + " " + c["キャラ"],
                "パラメータ": spec[c["結果"]][3], "ファイルGB": spec[c["結果"]][4], "作り手": ENTRY[c["結果"]][0],
                "ライセンス": ENTRY[c["結果"]][1], "下馬評": ENTRY[c["結果"]][2]}
               for c in r["出走"]]
    stages, results = [], []
    for i, s in enumerate(r["ステージ"], 1):
        total = {t["結果"]: (k + 1, t) for k, t in enumerate(s["総合"])}
        wins = [labels[x["結果"]] for x in s["結果"] if x["順位"] == 1]
        stages.append({"順": i, "ステージ": s["記号"] + " " + s["名前"], "競うもの": s["競うもの"], "基準タイム": s["基準タイム"],
                       "総合に入らない": s["総合に入らない"],
                       "優勝": "・".join(wins), "首位": "" if s["総合に入らない"] else labels[s["総合"][0]["結果"]], "短評": STAGE_NOTE[s["記号"]]})
        for x in s["結果"]:
            pos, t = total[x["結果"]]
            results.append({"順": i, "ステージ": s["記号"] + " " + s["名前"], "モデル": labels[x["結果"]],
                            "順位": x["順位"], "記録": x["表示"] + (f"（{x['注']}）" if x["注"] else ""),
                            "タイム": x["タイム"], "差": x["差"], "総合に入らない": s["総合に入らない"],
                            "総合順位": pos, "総合タイム": t["タイム"], "総合差": t["差"]})
    final = [{"順位": f["順位"], "モデル": labels[f["結果"]], "キャラ": cars[f["結果"]]["絵文字"] + " " + cars[f["結果"]]["キャラ"],
              "合計タイム": f["タイム"], "差": f["差"], "ステージ優勝": f["ステージ優勝"]} for f in r["最終"]]
    base = r["基準タイム"]
    rule = [{"label": "タイム", "value": f"ステージのタイム = 基準タイム ×（1 + 損）。損は誤り率（数のステージは書けなかった割合、SSS は RTF）。"
                                       f"基準はふつうのステージ {base['ステージ']} 秒、SSS {base['SSS']} 秒。合計タイムの少ない順。"
                                       "SSS2 の損は使った VRAM ÷ 12GB。シェイクダウン（CPU）とキャンセルした SS9 は総合に入らない"},
            {"label": "入力", "value": "voice/asr_bench/out/rally.json（voice/asr_bench/rally.py の出力）"}]
    save("entries", entries, rule)
    save("stages", stages, rule)
    save("stage_results", results, rule)
    save("final", final, rule)


def meta(extra):
    with open(__file__) as f:
        code = f.read()
    return [{"label": "dashboard_data.py", "value": code, "type": "code", "lang": "python"},
            {"label": "入力", "value": "voice/asr_bench/score.tsv・<結果>.json・<結果>.tsv・refs.tsv（voice/asr_bench.py score の出力）"}] + extra


def pct(s):
    return float(s.rstrip("%")) if s else None


def save(name, rows, extra=()):
    with open(os.path.join(OUT, f"dash_{name}.json"), "w") as f:
        json.dump({"rows": rows, "meta": meta(list(extra))}, f, ensure_ascii=False, indent=1)
    print(name, len(rows))


def main():
    score = {r["結果"]: r for r in csv.DictReader(open(os.path.join(HERE, "score.tsv")), delimiter="\t")}
    refs = {r["id"]: r for r in b.load_refs()}
    heard = {n: {r["id"]: r["heard"] for r in b.synth.load_tsv(os.path.join(HERE, n + ".tsv"))}
             for n in [m[0] for m in MODELS] + ["qwen3asr.gpu.prompt", "whisper.gpu.prompt"]}

    models, conds, groups, quirks = [], [], [], []
    for name, label, chara, params, gb in MODELS:
        s, post = score[name], score[name + "+後処理辞書"]
        prompt = score.get(name + ".prompt")
        key = name.split(".")[0]
        cpu_path = os.path.join(HERE, f"{key}.cpu.limit200.json")
        cpu = json.load(open(cpu_path))["rtf"] if os.path.exists(cpu_path) else json.load(open(os.path.join(HERE, name + ".json")))["rtf"]
        meta_ = json.load(open(os.path.join(HERE, name + ".json")))
        on_gpu = meta_["device"] == "gpu"
        models.append({"モデル": label, "キャラ": chara, "パラメータ": params, "ファイルGB": gb,
                       "耳点": pct(s["カナCER"]), "字幕点": pct(s["CER"]),
                       "完全一致": int(s["完全一致"].split("/")[0]), "用語": int(s["用語"].split("/")[0]),
                       "読み込み秒": meta_["load_sec"], "RTF_GPU": meta_["rtf"] if on_gpu else None, "RTF_CPU": cpu,
                       "VRAM_MiB": meta_["max_vram_mib"] if on_gpu else None, "RAM_MiB": meta_["max_rss_mib"]})
        for cond, r in (("辞書なし", s), ("後処理の辞書", post), ("プロンプト", prompt)):
            if r:
                conds.append({"モデル": label, "条件": cond, "字幕点": pct(r["CER"]), "耳点": pct(r["カナCER"]),
                              "用語": int(r["用語"].split("/")[0]), "事故": int(r["長すぎ"]) + int(r["空"])})
        for g in ("めたん", "ずんだもん", "つむぎ", "英字", "用語", "短い行"):
            groups.append({"モデル": label, "部門": g, "字幕点": pct(s[f"CER:{g}"])})

        h = heard[name]
        hira = sum(len(re.findall(r"[ぁ-ゖ]", t)) for t in h.values())
        kata = sum(len(re.findall(r"[ァ-ヺ]", t)) for t in h.values())
        kanji = sum(len(re.findall(r"[一-龯]", t)) for t in h.values())
        asc = [i for i in h if re.search(r"[A-Za-z]{2,}", refs[i]["text"])]
        dig = [i for i in h if re.search(r"\d", refs[i]["text"])]
        quirks.append({
            "モデル": label,
            "ひらがな率": round(100 * hira / (hira + kata + kanji), 1),
            "漢字率": round(100 * kanji / (hira + kata + kanji), 1),
            "英字のまま": sum(bool(re.search(r"[A-Za-z]{2,}", h[i])) for i in asc), "英字の行": len(asc),
            "漢数字だけ": sum(bool(re.search(r"[一二三四五六七八九十百千万]", h[i])) and not re.search(r"\d", h[i]) for i in dig),
            "数字の行": len(dig),
            "句読点_行": round(sum(len(re.findall(r"[、。,.]", t)) for t in h.values()) / len(h), 2),
            "疑問符": sum(t.count("?") + t.count("？") for t in h.values()),
        })

    # その子だけが外した行：4 字より長い行で、CER がほかの 5 体の中央値より 0.2 以上悪い
    def cer(i, n):
        a = b.normalize(refs[i]["text"])
        return b.edits(a, b.normalize(heard[n][i])) / max(len(a), 1)
    for q, (name, *_rest) in zip(quirks, MODELS):
        others = [m[0] for m in MODELS if m[0] != name]
        q["ひとりだけ外した行"] = sum(1 for i in refs if len(b.normalize(refs[i]["text"])) >= 4
                               and cer(i, name) - statistics.median(cer(i, o) for o in others) > 0.2)

    labels = {m[0]: m[1] for m in MODELS} | {"qwen3asr.gpu.prompt": "Qwen3-ASR 1.7B（用語集あり）"}
    bloopers = []
    for i, n in BLOOPERS:
        bloopers.append({"行": i, "台本": refs[i]["text"], "聞こえ": heard[n][i], "モデル": labels[n]})

    save("models", models, [{"label": "計測", "value": "2026-12-11、RTX 3060 12GB・Ryzen 7 3700X。1,541 行・131.7 分。CPU の RTF は先頭 200 行（20.5 分）"}])
    save("conditions", conds)
    save("groups", groups)
    save("quirks", quirks)
    rally({m[0]: m[1] for m in MODELS})
    save("bloopers", bloopers, [{"label": "選び方", "value": "ずれの大きい行（out/<結果>.worst.txt）から選んだ"}])


if __name__ == "__main__":
    main()
