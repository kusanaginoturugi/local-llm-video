"""正解の行ごとに、OCR のページの文字から一番近い部分を探して、ずれた字数を数える。

使い方: python3 score.py GOLD_DIR ENGINE=DIR [ENGINE=DIR ...] [--diff OUT.tsv] [--min 8]

GOLD_DIR の NAME.txt（1 行 1 行が正解の行）と、各 OCR の同じ NAME のページを比べる。
OCR の DIR は、NAME.txt（NDLOCR-Lite）か、NAME.json かページ順の pNNNN.json（Stockmark-OCR）。
行の順番や段組の読み順の違いは数えない（行ごとに、ページの中で一番近い部分と比べる）。
空白・改行は外し、NFKC で全角半角をそろえる。日本語を含む --min 字以上の行だけを数える（同じ字の繰り返しは、ページの飾りなので外す）。
"""
import argparse
import json
import re
import unicodedata
from pathlib import Path

JA = re.compile(r"[ぁ-ゖァ-ヺ一-鿿]")


def norm(text):
    return re.sub(r"\s", "", unicodedata.normalize("NFKC", text))


def stockmark_text(raw):
    """Stockmark の JSON から、図を除いた本文を読み順に（表のタグは外す）。"""
    try:
        blocks = sorted(json.loads(raw)["page"], key=lambda b: b.get("order", 0))
        parts = [b.get("contents", "") for b in blocks if b.get("class") != "figure"]
    except (json.JSONDecodeError, KeyError, TypeError, AttributeError):
        parts = [json.loads(f'"{m}"') for m in re.findall(r'"contents":\s*"((?:[^"\\]|\\.)*)"', raw)]
    return re.sub(r"<[^>]+>", "", "\n".join(parts))


def best_match(pattern, text):
    """text の部分文字列で pattern に一番近いものと、その編集距離。"""
    prev = [0] * (len(text) + 1)
    for i, cp in enumerate(pattern, 1):
        cur = [i]
        for j, ct in enumerate(text, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (cp != ct)))
        prev = cur
    best = min(prev)
    end = prev.index(best)
    starts = range(max(0, end - len(pattern) - 10), end + 1)
    found = min((text[s:end] for s in starts), key=lambda part: edit_distance(part, pattern))
    return best, found


def edit_distance(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def engine_pages(path, names):
    path = Path(path)
    if (path / f"{names[0]}.txt").exists():
        return {n: (path / f"{n}.txt").read_text() for n in names}
    if (path / f"{names[0]}.json").exists():
        return {n: stockmark_text((path / f"{n}.json").read_text()) for n in names}
    return {n: stockmark_text((path / f"p{i:04}.json").read_text()) for i, n in enumerate(names, 1)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gold")
    parser.add_argument("engines", nargs="+", help="名前=ディレクトリ")
    parser.add_argument("--diff", help="ずれた行を書き出す TSV")
    parser.add_argument("--min", type=int, default=8)
    args = parser.parse_args()

    names = sorted(p.stem for p in Path(args.gold).glob("*.txt"))
    gold = {n: [norm(l) for l in (Path(args.gold) / f"{n}.txt").read_text().splitlines()] for n in names}
    gold = {n: [l for l in lines if len(l) >= args.min and JA.search(l) and len(set(l)) > 2] for n, lines in gold.items()}
    total = sum(len(l) for lines in gold.values() for l in lines)
    count = sum(len(lines) for lines in gold.values())
    print(f"正解 {count} 行、{total} 字")
    rows = []
    for spec in args.engines:
        name, path = spec.split("=", 1)
        pages = {n: norm(t) for n, t in engine_pages(path, names).items()}
        errors = perfect = 0
        for n in names:
            for line in gold[n]:
                dist, found = best_match(line, pages[n])
                errors += dist
                perfect += dist == 0
                if dist:
                    rows.append((name, n, str(dist), line, found))
        print(f"{name}\tずれ {errors} 字（{errors / total:.2%}）\t完全一致 {perfect}/{count} 行")
    if args.diff:
        with open(args.diff, "w") as f:
            f.write("engine\tpage\tdist\tgold\tocr\n")
            for row in rows:
                f.write("\t".join(row) + "\n")


if __name__ == "__main__":
    main()
