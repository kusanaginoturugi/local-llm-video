# 届いたリクエストを記録し、retranslate.jsonl の訳（本番で出た訳）を返す偽の LLM
import json, sys, http.server
ctx = sys.argv[1]; log = open(sys.argv[2], 'a')
ans = {}
for o in map(json.loads, open(ctx + '/retranslate.jsonl')):
    if o.get('new'): ans[o['text']] = o['new']
texts = sorted(ans, key=len, reverse=True)
class H(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        prompt = '\n'.join(m['content'] if isinstance(m['content'], str) else json.dumps(m['content']) for m in body['messages'])
        src = next((t for t in texts if t in prompt), None)
        out = ans.get(src, 'テスト')
        log.write(json.dumps({'messages': body['messages'], 'src': src, 'out': out}, ensure_ascii=False) + '\n'); log.flush()
        res = json.dumps({'id': 'x', 'object': 'chat.completion', 'model': body.get('model', 'x'),
                          'choices': [{'index': 0, 'message': {'role': 'assistant', 'content': out}, 'finish_reason': 'stop'}],
                          'usage': {'prompt_tokens': 0, 'completion_tokens': 0, 'total_tokens': 0}}).encode()
        self.send_response(200); self.send_header('Content-Type', 'application/json'); self.send_header('Content-Length', str(len(res))); self.end_headers(); self.wfile.write(res)
    def log_message(self, *a): pass
http.server.ThreadingHTTPServer(('127.0.0.1', 8097), H).serve_forever()
