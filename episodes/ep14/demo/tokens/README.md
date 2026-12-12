# クラウドの LLM でやったら何トークンか（2026-12-12）

各工程で Gemma 12B に送った文（プロンプト）と返ってきた文を作り直して、Gemma のトークナイザで数える。
使ったトークン数は記録していなかったので、作り直して数えた。MOD の文字を含むので、出力（OUT）はリポジトリの外に置く。

1. 全部訳し直す（プロキシ経由）：本番と同じプロキシを別のポート（8098）で立て、上流に偽の LLM（8097、`fake_llm.py`）を置く。
   偽の LLM は届いたプロンプトを OUT/reqs.jsonl に書き、本番で出た訳（context/retranslate.jsonl）を返す。`drive.py` で retranslate.py と同じリクエストを流す。
   ```sh
   cp ~/.local/share/xtranslator-llm-proxy/session.jsonl $OUT/
   python3 fake_llm.py ~/.local/share/xtranslator-llm-proxy/context $OUT/reqs.jsonl &
   XTRANSLATOR_LISTEN_PORT=8098 XTRANSLATOR_UPSTREAM=http://127.0.0.1:8097/v1/chat/completions XTRANSLATOR_CACHE=$OUT/cache.jsonl \
     XTRANSLATOR_SESSION=$OUT/session.jsonl XTRANSLATOR_WARMUP=0 XTRANSLATOR_PLAYER_SEX=male ruby ~/src/xtranslator-llm-proxy/xtranslator-llm-proxy.rb --brief &
   python3 drive.py ~/.local/share/xtranslator-llm-proxy/plugins/SofiaFollower.jsonl
   ```
2. ほかの工程（キャラ分析・比較・掛詞・候補）：`collect.py $OUT` が各スクリプトの文面で作り直し、保存した出力と組にして OUT/stages.jsonl に書く。
3. 工程ごとに文をつないで `llama-tokenize -m <Gemma 12B の gguf> --file ... --show-count`（CPU で動く）。
