# 実行場所：~/.local/share/xtranslator-llm-proxy/context（esp-context.rb の出力 sofia.jsonl がある所。MOD の文字はリポジトリに入れない）
# Translate a sample of Sofia's lines three ways: no context, speaker context, speaker context + character sheet.
import json, re, random, sys, urllib.request, concurrent.futures as cf
URL = 'http://127.0.0.1:8080/v1/chat/completions'; MODEL = 'gemma-4-12b-it-qat-imatrix'
RULES = """You are a professional English (en) to Japanese (ja) translator for the video game The Elder Scrolls V: Skyrim.
Your goal is to accurately convey the meaning and nuances of the original English text while adhering to Japanese grammar, vocabulary, and the style of the official Japanese localization.
Produce only the Japanese translation, without any additional explanations or commentary.
Keep exactly the same number of lines as the source text.
Keep angle-bracket placeholders such as <mag>, <dur> and <Alias=Player> exactly as they are.
For titles, spell names, effect names, item names, and noun phrases, output a Japanese noun phrase, not a full sentence."""
SHEET = open('sheet-gemma-4-12b-it-qat-imatrix.md').read()
def ctx(r, sheet):
    s = ["Context: this is a line spoken aloud by Sofia, a female NPC (a young woman) who travels with the player as a companion. The player is male.",
         "Translate it as natural spoken Japanese dialogue in her voice: a woman's casual speech, never masculine speech (no 俺, ぜ, だぞ). Drop pronouns such as 私は where Japanese speakers would omit them."]
    if r.get('prev'): s.append(f"The line she said just before: {r['prev']}")
    if r.get('next'): s.append(f"The line she says next: {r['next']}")
    if sheet: s.append("Character sheet for Sofia (in Japanese):\n" + SHEET)
    return '\n'.join(s)
def prompt(r, mode):
    parts = [RULES]
    if mode != 'plain': parts.append(ctx(r, mode == 'sheet'))
    parts.append("Please translate the following English text into Japanese:\n\n\n" + r['text'])
    return '\n\n'.join(parts)
def chat(p):
    body = {'model': MODEL, 'messages': [{'role': 'user', 'content': p}], 'temperature': 0, 'max_tokens': 400,
            'chat_template_kwargs': {'enable_thinking': False}}
    req = urllib.request.Request(URL, json.dumps(body).encode(), {'Content-Type': 'application/json'})
    return json.load(urllib.request.urlopen(req, timeout=300))['choices'][0]['message']['content'].strip()
MASC = re.compile(r'俺|オレ|おれ|僕|ボク|だぜ|ぜ[。！!？?」…]|ぜ$|だぞ|じゃねえ|ねえよ|てめえ|だろうが|貴様')
rows = [json.loads(l) for l in open('sofia.jsonl')]
sofia = [r for r in rows if r['kind'] == 'npc-line' and r.get('ja') and (
    any(n.get('edid') == 'JJSofiaFollower' for n in r.get('speaker', {}).get('npc', []))
    or r.get('speaker', {}).get('voice_type') == ['JJSofiaVoiceType'])]
masc = [r for r in sofia if MASC.search(r['ja'])]
random.seed(14); other = random.sample([r for r in sofia if not MASC.search(r['ja'])], 35)
sample = [dict(r, group='masc') for r in masc] + [dict(r, group='other') for r in other]
out = open('compare.jsonl', 'w')
for i, r in enumerate(sample):
    res = {m: chat(prompt(r, m)) for m in ('plain', 'speaker', 'sheet')}
    out.write(json.dumps({'text': r['text'], 'group': r['group'], 'oct': r['ja'], **res}, ensure_ascii=False) + '\n'); out.flush()
    if i % 20 == 0: print(i, file=sys.stderr)
