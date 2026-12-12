"""旧字・旧かなを、原本どおりに書いたかを数える（第1試合『一寸法師』）。

使い方: python3 oldforms.py ORTHO.tsv ENGINE=DIR [ENGINE=DIR ...] [--min-count 20]

ORTHO.tsv は compare_aozora.py が書く「表記の違い」の組（NDLOCR の読み → 青空文庫）。
そのうち 1 字対 1 字で、本の中で --min-count 回以上出る組（ゐ→い、樣→様 など）を選び、
各 OCR の本文に旧い形（左）と新しい形（右）がそれぞれ何回出るかを数える。
1935 年の本は旧字・旧かななので、新しい形が多いほど、原本にない字に書き換えている。
DIR は NAME.txt（NDLOCR-Lite）か、ページ順の pNNNN.json（Stockmark-OCR、名前は NDL の DIR から取る）。
"""
import argparse
import csv
from pathlib import Path

from score import stockmark_text


def texts(path, names):
    path = Path(path)
    if (path / f"{names[0]}.txt").exists():
        return "".join((path / f"{n}.txt").read_text() for n in names)
    return "".join(stockmark_text((path / f"p{i:04}.json").read_text()) for i in range(1, len(names) + 1))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ortho")
    parser.add_argument("engines", nargs="+")
    parser.add_argument("--min-count", type=int, default=20)
    args = parser.parse_args()

    with open(args.ortho, newline="") as f:
        pairs = [(r["ocr"], r["aozora"]) for r in csv.DictReader(f, delimiter="\t")
                 if int(r["count"]) >= args.min_count and len(r["ocr"]) == len(r["aozora"]) == 1]
    first = Path(args.engines[0].split("=", 1)[1])
    names = sorted(p.stem for p in first.glob("*.txt"))
    body = {}
    for spec in args.engines:
        name, path = spec.split("=", 1)
        body[name] = texts(path, names)
    print("旧\t新\t" + "\t".join(f"{n}(旧/新)" for n in body))
    totals = {n: [0, 0] for n in body}
    for old, new in pairs:
        cells = []
        for n, text in body.items():
            o, w = text.count(old), text.count(new)
            totals[n][0] += o
            totals[n][1] += w
            cells.append(f"{o}/{w}")
        print(f"{old}\t{new}\t" + "\t".join(cells))
    print("計\t\t" + "\t".join(f"{o}/{w}" for o, w in totals.values()))


if __name__ == "__main__":
    main()
