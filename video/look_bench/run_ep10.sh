#!/bin/bash
# 実行例と採点条件は notes.md の「同じ条件で測る」を参照。
set -euo pipefail
model=$(realpath -s "${1:?モデル本体の GGUF を指定}")
projector=$(realpath -s "${2:?画像用の GGUF を指定}")
out=${3:?新しい結果ディレクトリを指定}
shift 3
test -s "$model" && test -s "$projector" || { echo "GGUF が見つかりません" >&2; exit 1; }
bench=$(dirname "$(realpath "$0")")
stills=episodes/ep10/out/video/stills
name=$(basename "$model" .gguf)
out=$(realpath -m "$out")
cd "$bench/../.."
sha256sum --quiet -c "$bench/ep10-stills.sha256"
test "$(find "$stills" -maxdepth 1 -name '*.png' | wc -l)" = 92
mkdir "$out"
cmd=(/usr/bin/llama-server -m "$model" --mmproj "$projector"
     -c 4096 -np 1 "$@" --alias "$name" --host 127.0.0.1 --port 0 --no-webui --reasoning off)
{
    git rev-parse HEAD
    sha256sum "$bench"/{look.py,score.py,ep10-stills.sha256} "$model" "$projector"
    /usr/bin/llama-server --version
    nvidia-smi --query-gpu=name,memory.total --format=csv
    printf '%q ' "${cmd[@]}"
    echo
} >"$out/settings.txt" 2>&1

cleanup() {
    for pid in "${job:-}" "${server:-}" "${monitor:-}"; do
        if [ -n "$pid" ]; then
            kill "$pid" 2>/dev/null || :
            wait "$pid" || :
        fi
    done
}
trap cleanup EXIT
trap 'exit 1' HUP INT TERM
nvidia-smi --query-gpu=memory.used,memory.free --format=csv,noheader,nounits -lms 500 >"$out/vram.csv" &
monitor=$!
"${cmd[@]}" >"$out/server.log" 2>&1 &
server=$!
for _ in {1..120}; do
    kill -0 "$server" || break
    base=$(sed -nE 's|.*listening on (http://127[.]0[.]0[.]1:[0-9]+).*|\1|p' "$out/server.log" | head -1)
    if [ -n "$base" ] && curl -fs --max-time 1 "$base/health" >/dev/null; then
        break
    fi
    sleep 1
done
if [ -z "$base" ] || ! curl -fs --max-time 2 "$base/health" >/dev/null; then
    tail -15 "$out/server.log" >&2
    exit 1
fi
CROP=1 VERIFY=1 LLM_URL="$base" python3 "$bench/look.py" "$name" "$stills" >"$out/results.tsv" &
job=$!
sleep 4
curl -fsS --max-time 60 http://127.0.0.1:8080/v1/chat/completions -H 'Content-Type: application/json' \
    -d '{"model":"plamo-3-translate-0.8b","messages":[{"role":"user","content":"画像を確認しています。"}],"chat_template_kwargs":{"source_lang":"ja","target_lang":"en"},"max_tokens":64}' |
    jq -er '.choices[0].message.content | select(length > 0)' >"$out/translation.txt"
wait "$job"
job=
sha256sum --quiet -c "$bench/ep10-stills.sha256"
python3 "$bench/score.py" "$out/results.tsv" | tee "$out/score.txt"
awk -F, 'NR == 1 || $2+0 < min {min=$2+0} END {if (!NR) exit 1; print "最小空き VRAM (MiB):", min}' "$out/vram.csv" | tee -a "$out/score.txt"
