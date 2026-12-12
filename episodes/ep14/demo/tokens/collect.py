# 各工程で LLM に送った文（プロンプト）と返ってきた文（出力）を作り直して、stages.jsonl に書く。
# プロンプトは各スクリプトの文面をそのまま使う。出力は保存してある結果から（ないものは近い形で作る）。
import ast, json, os, re, random, subprocess, sys
DEMO = os.path.expanduser('~/src/local-llm-video/episodes/ep14/demo'); CTX = os.path.expanduser('~/.local/share/xtranslator-llm-proxy/context')
T = sys.argv[1]; os.chdir(CTX)
def consts(name):
    tree = ast.parse(open(f'{DEMO}/{name}.py').read())
    return {t.targets[0].id: ast.literal_eval(t.value) for t in tree.body if isinstance(t, ast.Assign) and len(t.targets) == 1
            and isinstance(t.targets[0], ast.Name) and isinstance(t.value, ast.Constant) and isinstance(t.value.value, str)}
out = open(f'{T}/stages.jsonl', 'w')
def put(stage, prompt, output): out.write(json.dumps({'stage': stage, 'prompt': prompt, 'output': output}, ensure_ascii=False) + '\n')
rows = [json.loads(l) for l in open('sofia.jsonl')]
mine = [r for r in rows if r['kind'] == 'npc-line' and (any(n.get('edid') == 'JJSofiaFollower' for n in r.get('speaker', {}).get('npc', []))
        or r.get('speaker', {}).get('voice_type') == ['JJSofiaVoiceType'])]
# 1. キャラ分析（analyze.py）
c = consts('analyze'); chunks, cur, words = [], [], 0
for r in mine:
    cur.append(f"[{r.get('topic_edid') or r.get('edid') or '-'}] {r['text']}"); words += len(r['text'].split())
    if words > 5000: chunks.append(cur); cur, words = [], 0
if cur: chunks.append(cur)
notes = open('notes-gemma-4-12b-it-qat-imatrix.md').read().split('\n\n---\n\n')
assert len(notes) == len(chunks), (len(notes), len(chunks))
for ch, n in zip(chunks, notes): put('1 キャラ分析', c['MAP'] + '\n'.join(ch), n)
put('1 キャラ分析', c['REDUCE'] + '\n\n---\n\n'.join(notes), open('sheet-gemma-4-12b-it-qat-imatrix.md').read())
# 2. 3 通りの比較（compare.py）
c = consts('compare'); SHEET = open('sheet-gemma-4-12b-it-qat-imatrix.md').read()
by = {r['text']: r for r in mine}
def ctx(r, sheet):
    s = ["Context: this is a line spoken aloud by Sofia, a female NPC (a young woman) who travels with the player as a companion. The player is male.",
         "Translate it as natural spoken Japanese dialogue in her voice: a woman's casual speech, never masculine speech (no 俺, ぜ, だぞ). Drop pronouns such as 私は where Japanese speakers would omit them."]
    if r.get('prev'): s.append(f"The line she said just before: {r['prev']}")
    if r.get('next'): s.append(f"The line she says next: {r['next']}")
    if sheet: s.append("Character sheet for Sofia (in Japanese):\n" + SHEET)
    return '\n'.join(s)
for o in map(json.loads, open('compare.jsonl')):
    r = by.get(o['text'], {'text': o['text']})
    for m in ('plain', 'speaker', 'sheet'):
        parts = [c['RULES']] + ([ctx(r, m == 'sheet')] if m != 'plain' else []) + ["Please translate the following English text into Japanese:\n\n\n" + r['text']]
        put('2 比較（217 行 × 3）', '\n\n'.join(parts), o[m])
# 3. 掛詞の行を拾う（innuendo.py）。出力は保存した JSON から、モデルが返した形に戻す
c = consts('innuendo'); found = {}
for o in map(json.loads, open('innuendo-gemma-4-12b-it-qat-imatrix.jsonl')):
    found.setdefault(o['n'] // 25, []).append(o)
for b, start in enumerate(range(0, len(mine), 25)):
    batch = mine[start:start + 25]
    outs = [json.dumps({k: o[k] for k in ('kind', 'phrase', 'surface', 'hidden') if k in o} | {'n': o['n'] - start + 1}, ensure_ascii=False) for o in found.get(b, [])]
    put('3 掛詞を拾う', c['PROMPT'] + '\n'.join(f'{i + 1}. {r["text"]}' for i, r in enumerate(batch)), '\n'.join(outs))
# 4. 言葉遊びかどうか（wordplay.py の FILTER、印の付いた行）。true の行は保存した答え、false の行は同じくらいの長さの答えとする
c = consts('wordplay'); table = {(r['formid'], r.get('index', 0)): r for r in rows if r['kind'] == 'npc-line'}
fill = lambda t, r, phrase='', terms='': t.replace('TERMS', terms).replace('PREV', r.get('prev') or '-').replace('NEXT', r.get('next') or '-').replace('TEXT', r['text']).replace('PHRASE', phrase)
tagged = {}
for o in map(json.loads, open('innuendo-gemma-4-12b-it-qat-imatrix.jsonl')): tagged.setdefault((o['formid'], o['index']), o)
yes = {(o['formid'], o['index']): o['v'] for o in map(json.loads, open('wordplay-filter.jsonl'))}
for k in tagged:
    v = yes.get(k) or {'wordplay': False, 'phrase': 'the words', 'why': 'The line is flirty but a literal translation keeps the joke without any wordplay.'}
    put('4 言葉遊びか選び直す', fill(c['FILTER'], table[k]), json.dumps(v, ensure_ascii=False))
# 5. 訳の候補 3 つ（CANDIDATES、108 行）。出力は review-before-claude-picks.md の候補から
proxy = os.path.expanduser('~/src/xtranslator-llm-proxy/scripts/match-terms.rb')
picked = [table[k] for k in yes]
res = subprocess.run(['ruby', proxy], input=''.join(json.dumps({'text': r['text']}) + '\n' for r in picked), capture_output=True, text=True, check=True).stdout
TERMS = {o['text']: o['terms'] for o in map(json.loads, res.splitlines())}
md = open('review-before-claude-picks.md').read().split('\n## ')[1:]
cand = {}
for sec in md:
    en = re.search(r'^EN: (.*)$', sec, re.M); note = re.search(r'^掛け言葉: .*? — (.*)$', sec, re.M)
    abc = dict(re.findall(r'^- \[.\] ([ABC]): (.*)$', sec, re.M))
    if en: cand[en.group(1)] = json.dumps({**abc, 'note': note.group(1) if note else ''}, ensure_ascii=False)
for r in picked:
    terms = TERMS.get(r['text']) or []
    tn = ('用語（公式訳。必ずこの訳語を使う）：' + '、'.join(f"{t['source']} = {t['target']}" for t in terms) + '\n') if terms else ''
    put('5 訳の候補を 3 つ', fill(c['CANDIDATES'], r, yes[(r['formid'], r.get('index', 0))].get('phrase', ''), tn), cand.get(r['text'], ''))
# 6. 全部訳し直す（プロキシ経由。計測用のプロキシで集めたもの）
for o in map(json.loads, open(f'{T}/reqs.jsonl')):
    put('6 全部訳し直す（プロキシ）', '\n'.join(m['content'] for m in o['messages']), o['out'])
