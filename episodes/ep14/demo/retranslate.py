# 実行場所：~/.local/share/xtranslator-llm-proxy/context（MOD の文字はリポジトリに入れない）
# MOD の全文字列を、xTranslator と同じ形のリクエストで本番のプロキシ（8091）に流して訳し直す。
# プロキシのキャッシュに入るので、あとで xTranslator から API 翻訳すると同じ訳がすぐ返る。
import json, sys, time, urllib.request
TABLE, OUT = sys.argv[1], sys.argv[2]
URL = 'http://127.0.0.1:8091/v1/chat/completions'
rows = [json.loads(l) for l in open(TABLE)]
seen, todo = set(), []
for r in rows:
    if r['text'].strip() and r['text'] not in seen:
        seen.add(r['text']); todo.append(r)
done = {}
try:
    done = {o['text']: o for o in map(json.loads, open(OUT))}
except FileNotFoundError:
    pass
with open(OUT, 'a') as out:
    for i, r in enumerate(todo):
        if r['text'] in done: continue
        body = {'model': 'x', 'messages': [{'role': 'user', 'content': 'Translate the following text into Japanese.\r\n' + r['text']}]}
        req = urllib.request.Request(URL, json.dumps(body).encode(), {'Content-Type': 'application/json'})
        t = time.time()
        try:
            res = json.load(urllib.request.urlopen(req, timeout=300))
            ja, label = res['choices'][0]['message']['content'], res.get('model')
        except Exception as e:
            ja, label = None, f'error: {e}'
        out.write(json.dumps({'text': r['text'], 'kind': r['kind'], 'rec': r['rec'], 'field': r['field'], 'formid': r['formid'],
                              'oct': r.get('ja'), 'new': ja, 'label': label, 'sec': round(time.time() - t, 1)}, ensure_ascii=False) + '\n')
        out.flush()
        if i % 100 == 0: print(i, len(todo), file=sys.stderr, flush=True)
