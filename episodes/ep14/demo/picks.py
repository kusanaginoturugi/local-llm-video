# 実行場所：~/.local/share/xtranslator-llm-proxy/context
# review.md で選んだ訳（[x] の候補か「自分の訳：」）を、プロキシの overrides.jsonl に書く。
# 何も選んでいない行は書かない（プロキシが話者のコンテキスト付きで訳す）。
import json, os, re
out_path = os.path.expanduser('~/.local/share/xtranslator-llm-proxy/overrides.jsonl')
picks, en, chosen = [], None, None
for line in open('review.md'):
    line = line.rstrip('\n')
    if line.startswith('## '):
        if en and chosen: picks.append((en, chosen))
        en, chosen = None, None
    elif line.startswith('EN: '): en = line[4:]
    elif m := re.match(r'- \[[xX]\] [ABC]: (.*)', line):
        chosen = chosen or m.group(1)
    elif m := re.match(r'- 自分の訳：\s*(\S.*)', line):
        chosen = m.group(1)
if en and chosen: picks.append((en, chosen))
# review.md の外で人が直した行（訳し直しで残った男言葉など）。review.md より後に書くので、こちらが勝つ
if os.path.exists('overrides-manual.jsonl'):
    picks += [(o['source'], o['target']) for o in map(json.loads, open('overrides-manual.jsonl'))]
with open(out_path, 'w') as f:
    for source, target in picks: f.write(json.dumps({'source': source, 'target': target}, ensure_ascii=False) + '\n')
print(len(picks), 'overrides ->', out_path)
