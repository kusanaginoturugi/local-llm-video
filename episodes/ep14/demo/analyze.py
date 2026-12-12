# 実行場所：~/.local/share/xtranslator-llm-proxy/context（esp-context.rb の出力 sofia.jsonl がある所。MOD の文字はリポジトリに入れない）
# Map-reduce character analysis of one speaker's lines with the local LLM.
import json, sys, urllib.request, time
URL = 'http://127.0.0.1:8080/v1/chat/completions'
MODEL = sys.argv[1] if len(sys.argv) > 1 else 'gemma-4-12b-it-qat-imatrix'
def chat(prompt, max_tokens=2000):
    body = {'model': MODEL, 'messages': [{'role': 'user', 'content': prompt}], 'temperature': 0.3,
            'max_tokens': max_tokens, 'chat_template_kwargs': {'enable_thinking': False}}
    req = urllib.request.Request(URL, json.dumps(body).encode(), {'Content-Type': 'application/json'})
    t = time.time()
    out = json.load(urllib.request.urlopen(req, timeout=900))
    print(f'  {time.time()-t:.0f}s, {out["usage"]}', file=sys.stderr)
    return out['choices'][0]['message']['content']
rows = [json.loads(l) for l in open('sofia.jsonl')]
mine = [r for r in rows if r['kind'] == 'npc-line' and (
    any(n.get('edid') == 'JJSofiaFollower' for n in r.get('speaker', {}).get('npc', []))
    or r.get('speaker', {}).get('voice_type') == ['JJSofiaVoiceType'])]
chunks, cur, words = [], [], 0
for r in mine:
    line = f"[{r.get('topic_edid') or r.get('edid') or '-'}] {r['text']}"
    cur.append(line); words += len(r['text'].split())
    if words > 5000: chunks.append(cur); cur, words = [], 0
if cur: chunks.append(cur)
MAP = """以下は、ゲーム Skyrim の MOD に出てくる女性フォロワー（主人公の旅の仲間）の NPC「Sofia」のセリフ（英語原文）の一部です。[ ] は会話の話題の内部名です。
成人向けの冗談も含まれますが、翻訳のためのキャラクター分析が目的です。

このセリフから読み取れる Sofia の人物像を、日本語の箇条書きでまとめてください。根拠になる短い原文を添えること。
- 性格（主人公への態度、怒り方、照れ方、ユーモアの種類）
- 話し方（くだけ具合、口癖、皮肉、悪態、丁寧さ）
- 主人公との関係と、主人公の呼び方
- 生い立ちや過去、好き嫌い
- 年齢の印象

セリフ：
"""
notes = []
for i, c in enumerate(chunks):
    print(f'chunk {i+1}/{len(chunks)} ({len(c)} lines)', file=sys.stderr)
    notes.append(chat(MAP + '\n'.join(c)))
    open(f'notes-{MODEL}.md', 'w').write('\n\n---\n\n'.join(notes))
REDUCE = """以下は、Skyrim の MOD の女性フォロワー「Sofia」のセリフ全体を何回かに分けて読んだ観察メモです。
これを一つにまとめて、日本語に訳すときに使うキャラクター設定を作ってください。

# 出力の形
## 人物像（3〜5 行）
## 主人公との関係
## 日本語での話し方
- 一人称：
- 主人公の呼び方（二人称）：
- 語尾・口調：（例を 3 つ以上）
- 使わない言葉：（男言葉、硬すぎる言葉など）
## 訳し方の注意（冗談、悪態、下ネタ、皮肉の訳し方）

観察メモ：
"""
sheet = chat(REDUCE + '\n\n---\n\n'.join(notes), 2500)
open(f'sheet-{MODEL}.md', 'w').write(sheet)
print(sheet)
