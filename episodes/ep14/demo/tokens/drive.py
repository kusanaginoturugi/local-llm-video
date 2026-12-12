# retranslate.py と同じリクエストを、計測用のプロキシ（8098）に流す
import json, sys, urllib.request
rows = [json.loads(l) for l in open(sys.argv[1])]
seen, n = set(), 0
for r in rows:
    if not r['text'].strip() or r['text'] in seen: continue
    seen.add(r['text'])
    body = {'model': 'x', 'messages': [{'role': 'user', 'content': 'Translate the following text into Japanese.\r\n' + r['text']}]}
    urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8098/v1/chat/completions', json.dumps(body).encode(), {'Content-Type': 'application/json'}), timeout=60).read()
    n += 1
print('sent', n)
