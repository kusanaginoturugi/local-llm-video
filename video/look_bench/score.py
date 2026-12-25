#!/usr/bin/env python3
"""look.py の結果（TSV）を、notes.md の正解（ep10）と突き合わせる。

  python3 video/look_bench/score.py video/look_bench/gemma-4-12b-q4kxl.tsv
"""
import json
import sys

# キャラがスライドの文字を隠している行（ep10、Claude Code が 92 コマを見て付けた。notes.md）
HIDDEN = {19, 20, 21, 22, 25, 26, 27, 28, 40, 41, 42, 43, 45, 46, 47, 71, 72, 79, 80}

hit, miss, false, empty, secs = [], [], [], [], []
rows = [ln.rstrip("\n").split("\t") for ln in open(sys.argv[1])]
if sorted(int(row[0]) for row in rows) != list(range(1, 93)):
    sys.exit("ep10 は 001〜092 が各 1 件必要です。欠落・重複を確認してください。")
for no, sec, ans in rows:
    no, ans = int(no), json.loads(ans)
    secs.append(float(sec))
    said = '"hidden": true' in ans.replace('"hidden":true', '"hidden": true')
    if not ans.strip():
        empty.append(no)
    if said and no in HIDDEN:
        hit.append(no)
    elif said:
        false.append(no)
    elif no in HIDDEN:
        miss.append(no)
print(f"隠れを見つけた: {len(hit)}/{len(HIDDEN)} {hit}")
print(f"見逃した: {miss}")
print(f"隠れなしを隠れと言った: {len(false)}/{len(rows) - len(HIDDEN)} {false}")
print(f"答えが空: {len(empty)}  1 コマ平均 {sum(secs) / len(secs):.1f} 秒")
