# 実行場所：~/.local/share/xtranslator-llm-proxy/context（MOD の文字はリポジトリに入れない）
# Sofia のセリフから、性的な掛け言葉（表は普通の意味、裏に性的な意味）の行をローカル LLM で拾う。
# 25 行ずつ番号を付けて渡し、該当する行の番号と言葉を JSON で返させる。
import json, re, sys, urllib.request
URL = 'http://127.0.0.1:8080/v1/chat/completions'; MODEL = sys.argv[1] if len(sys.argv) > 1 else 'gemma-4-12b-it-qat-imatrix'
def chat(p):
    body = {'model': MODEL, 'messages': [{'role': 'user', 'content': p}], 'temperature': 0, 'max_tokens': 2000,
            'chat_template_kwargs': {'enable_thinking': False}}
    req = urllib.request.Request(URL, json.dumps(body).encode(), {'Content-Type': 'application/json'})
    return json.load(urllib.request.urlopen(req, timeout=600))['choices'][0]['message']['content']
PROMPT = """These are lines spoken by Sofia, a flirty female companion in a Skyrim mod, in order. Some lines are sexual double entendres: the surface meaning is innocent, but a word or phrase also has a sexual second meaning (e.g. "hump these objects" = carry / have sex, "take me" = bring me along / have sex with me, "protection" = safety / contraception).

For each line that contains a double entendre, output one JSON object per line:
{"n": line number, "kind": "double", "phrase": "the ambiguous words", "surface": "innocent meaning", "hidden": "sexual meaning"}
For lines that are openly sexual with no innocent surface meaning, output {"n": line number, "kind": "explicit"}.
Output nothing for other lines. Output only JSON lines, no commentary.

Lines:
"""
rows = [json.loads(l) for l in open('sofia.jsonl')]
sofia = [r for r in rows if r['kind'] == 'npc-line' and (
    any(n.get('edid') == 'JJSofiaFollower' for n in r.get('speaker', {}).get('npc', []))
    or r.get('speaker', {}).get('voice_type') == ['JJSofiaVoiceType'])]
out = open(f'innuendo-{MODEL}.jsonl', 'w')
for start in range(0, len(sofia), 25):
    batch = sofia[start:start + 25]
    text = chat(PROMPT + '\n'.join(f'{i + 1}. {r["text"]}' for i, r in enumerate(batch)))
    for m in re.finditer(r'\{[^{}]*\}', text):
        try: o = json.loads(m.group())
        except json.JSONDecodeError: continue
        if isinstance(o.get('n'), int) and 1 <= o['n'] <= len(batch):
            r = batch[o['n'] - 1]
            out.write(json.dumps({**o, 'n': start + o['n'] - 1, 'formid': r['formid'], 'index': r.get('index', 0),
                                  'text': r['text'], 'next': r.get('next'), 'ja': r.get('ja')}, ensure_ascii=False) + '\n')
    out.flush()
    print(start, file=sys.stderr)
