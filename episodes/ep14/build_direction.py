"""第14弾の台本から、章（screens.tsv）と演出（direction.tsv）を生成する。

演出（間・react）はまだ入れていない。Irodori の 2 人は、口調や間をタグ（build_script.py）で付ける。
"""
import csv
from pathlib import Path

from build_script import parse, plain

HERE = Path(__file__).parent
LINES, CHAPTERS = parse()
STARTS = dict(CHAPTERS)

GAP = {
}


def main():
    section = ""
    with (HERE / "screens.tsv").open("w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(("no", "section", "speaker", "screen"))
        for i, (speaker, _) in enumerate(LINES, 1):
            section = STARTS.get(i, section)
            w.writerow((i, section, speaker, ""))
    cols = ("no", "speaker", "style", "intonation", "speed", "gap", "motion", "react", "sound", "yomi", "kana", "memo")
    with (HERE / "direction.tsv").open("w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(cols)
        for i, (speaker, text) in enumerate(LINES, 1):
            w.writerow((i, speaker, "", "", "", GAP.get(i, ""), "", "", "", "", "", ""))
    print(f"wrote {len(LINES)} lines")


if __name__ == "__main__":
    main()
