# 実行場所：~/.local/share/xtranslator-llm-proxy/context（MOD の文字はリポジトリに入れない）
# innuendo.py の印から「言葉遊びがないと成り立たない行」を選び直し、訳の候補を 3 つずつ出して、
# 人が Emacs などで選ぶための review.md を書く。
import json, os, re, subprocess, sys, urllib.request
URL = os.environ.get('LLM_URL', 'http://127.0.0.1:8080/v1/chat/completions'); MODEL = 'gemma-4-12b-it-qat-imatrix'
def chat(p, max_tokens=800):
    body = {'model': MODEL, 'messages': [{'role': 'user', 'content': p}], 'temperature': 0, 'max_tokens': max_tokens,
            'chat_template_kwargs': {'enable_thinking': False}}
    req = urllib.request.Request(URL, json.dumps(body).encode(), {'Content-Type': 'application/json'})
    return json.load(urllib.request.urlopen(req, timeout=600))['choices'][0]['message']['content']
def first_json(text):
    m = re.search(r'\{.*\}', text, re.S)
    try: return json.loads(m.group()) if m else None
    except json.JSONDecodeError: return None
FILTER = """A line spoken by Sofia, a flirty female companion in a Skyrim mod.
Does the joke depend on wordplay: a word or phrase with two meanings (one innocent, one sexual), a pun, or a slip of the tongue she corrects?
Answer "no" if the line is simply flirty or openly sexual and a literal translation keeps the joke, or if there is no sexual meaning at all.
Answer with JSON only: {"wordplay": true or false, "phrase": "the words the joke hangs on", "why": "one short sentence"}

Line before: PREV
Line: TEXT
Line after: NEXT"""
CANDIDATES = """Skyrim の MOD の女性フォロワー Sofia のセリフを日本語に訳します。このセリフは言葉遊び（掛け言葉・言い間違い）で成り立っています。
英語の「PHRASE」が二つの意味を持ちます。日本語でも冗談が伝わるように、方法の違う訳を 3 つ出してください。

A：日本語の言葉で、同じように二つの意味に取れるものを使う（「やる」「いく」「乗る」「抱く」など）
B：含みを同じ文の別の言葉に移す（英語の言葉どおりの場所でなくてよい）
C：意味はほぼ直訳にして、英語がある程度わかる人には冗談が伝わる程度にとどめる

TERMS口調：女性のくだけた話し言葉。一人称は「私」、主人公は「君」。男言葉（俺・ぜ・だぞ）は使わない。原文にない内容は足さない。
前のセリフ：PREV
次のセリフ：NEXT

JSON だけで答える：{"A": "訳", "B": "訳", "C": "訳", "note": "どこが掛け言葉か（日本語で一文）"}

セリフ：TEXT"""
fill = lambda t, r, phrase='': t.replace('TERMS', terms_note(r)).replace('PREV', r.get('prev') or '-').replace('NEXT', r.get('next') or '-').replace('TEXT', r['text']).replace('PHRASE', phrase)
# プロキシと同じ用語集（公式訳）を引く。渡さないと固有名詞を作る（Dragonborn →「ドニズド」）
def glossary(texts):
    proxy = os.path.expanduser('~/src/xtranslator-llm-proxy/scripts/match-terms.rb')
    out = subprocess.run(['ruby', proxy], input=''.join(json.dumps({'text': t}) + '\n' for t in texts),
                         capture_output=True, text=True, check=True).stdout
    return {o['text']: o['terms'] for o in map(json.loads, out.splitlines())}
TERMS = {}
def terms_note(r):
    terms = TERMS.get(r['text']) or []
    return ('用語（公式訳。必ずこの訳語を使う）：' + '、'.join(f"{t['source']} = {t['target']}" for t in terms) + '\n') if terms else ''
table = {(r['formid'], r.get('index', 0)): r for r in map(json.loads, open('sofia.jsonl')) if r['kind'] == 'npc-line'}
tagged = {}
for r in map(json.loads, open('innuendo-gemma-4-12b-it-qat-imatrix.jsonl')):
    tagged.setdefault((r['formid'], r['index']), r)
picked = []
if os.path.exists('wordplay-filter.jsonl'):
    for o in map(json.loads, open('wordplay-filter.jsonl')):
        picked.append((table[(o['formid'], o['index'])], o['v']))
    tagged = {}
for i, key in enumerate(tagged):
    r = table[key]
    v = first_json(chat(fill(FILTER, r), 200))
    if v and v.get('wordplay') is True: picked.append((r, v))
    if i % 50 == 0: print('filter', i, len(picked), file=sys.stderr)
if tagged:
    with open('wordplay-filter.jsonl', 'w') as f:
        for r, v in picked: f.write(json.dumps({'formid': r['formid'], 'index': r.get('index', 0), 'v': v}, ensure_ascii=False) + '\n')
print('wordplay lines', len(picked), 'of', len(tagged), file=sys.stderr)
TERMS.update(glossary([r['text'] for r, _ in picked]))
out = open('wordplay.jsonl', 'w')
md = ['# Sofia の言葉遊びの行：訳を選ぶ', '',
      '選んだ訳の `[ ]` を `[x]` にする。どれも違えば「自分の訳：」の後ろに書く（こちらが優先）。何もしなければ、プロキシが話者のコンテキスト付きで普通に訳す。', '']
for n, (r, v) in enumerate(picked, 1):
    c = first_json(chat(fill(CANDIDATES, r, v.get('phrase', '')))) or {}
    out.write(json.dumps({'formid': r['formid'], 'index': r.get('index', 0), 'text': r['text'], 'phrase': v.get('phrase'),
                          'why': v.get('why'), **{k: c.get(k) for k in ('A', 'B', 'C', 'note')}}, ensure_ascii=False) + '\n')
    md += [f'## {n}. {r["formid"]}:{r.get("index", 0)}', '', f'EN: {r["text"]}']
    if r.get('prev'): md.append(f'前: {r["prev"]}')
    if r.get('next'): md.append(f'次: {r["next"]}')
    md += [f'掛け言葉: {v.get("phrase")} — {c.get("note") or v.get("why")}', f'10月: {r.get("ja")}', '']
    md += [f'- [ ] {k}: {c.get(k)}' for k in ('A', 'B', 'C')] + ['- 自分の訳：', '']
    if n % 10 == 0: print('candidates', n, file=sys.stderr)
open('review.md', 'w').write('\n'.join(md))
