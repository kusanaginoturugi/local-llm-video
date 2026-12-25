#!/usr/bin/env python3
"""公開する前に、キャラに隠れて読めないスライドの文字がないかを、手元の Qwen3.5-4B に探させる。

  python3 video/look_check.py            # いちばん新しい回
  EPISODE=ep11 python3 video/look_check.py
  python3 video/look_check.py --no-stills  # 静止画を書き出し直さない（render.py --stills 済みのとき）

1. render.py --stills で全行の 1 コマを out/video/stills/ に書き出す
2. VRAM の空きを確認し、検査専用の llama-server を起動し、全コマの検査後に停止する（LLM_URL 指定時は既存の API を使う）
3. キャラの立つ左下と右下を切り抜いて「隠れている文字はあるか」を聞き、あると言ったものは
   「キャラが隠している／画像の端で切れている／切れていない」を聞き直す（video/look_bench/notes.md）
4. 怪しいコマを一覧にし、out/video/look.tsv に書く

ep10 では 19 コマ中 14 コマを検出し、隠れていない 73 コマ中 9 コマを誤検出した。
公開の条件ではない（多少隠れても声で説明しているので問題ない、2026-12-06）。グラフや表が多い回に使う。
"""
import argparse
from contextlib import contextmanager
from pathlib import Path
import json
import os
import re
import signal
import subprocess
import sys
import tempfile
import time
import urllib.request

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, os.path.join(HERE, "look_bench"))
import episode  # noqa: E402
import look  # noqa: E402  video/look_bench/look.py（聞き方は測ったものをそのまま使う）

DEFAULT_MODEL = "Qwen3.5-4B-Q4_K_M"
MODEL = os.environ.get("LOOK_MODEL", DEFAULT_MODEL)
STILLS = os.path.join(episode.VIDEO_OUT, "stills")
RESULT = os.path.join(episode.VIDEO_OUT, "look.tsv")


# 第10弾の実測で約 3,900 MiB を使った。描画などの変動に 600 MiB を残す。
MIN_FREE_MIB = 4500


def check_vram():
    try:
        result = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=memory.free", "--format=csv,noheader,nounits"],
            text=True, timeout=5,
        )
        free = int(result.splitlines()[0])
    except (OSError, subprocess.SubprocessError, ValueError, IndexError):
        print("警告: nvidia-smi で空き VRAM を確認できないため、検査を続けます。", file=sys.stderr)
        return
    print(f"空き VRAM: {free:,} MiB（検査に必要な目安: {MIN_FREE_MIB:,} MiB）", file=sys.stderr)
    if free < MIN_FREE_MIB:
        sys.exit(f"VRAM が {MIN_FREE_MIB - free:,} MiB 不足しています。GPU の空きを増やしてから再実行してください。")


@contextmanager
def image_server():
    """既存の API を明示した場合や別モデルを指定した場合は従来の接続先を使う。"""
    if os.environ.get("LLM_URL") or MODEL != DEFAULT_MODEL:
        yield look.LLM
        return

    hf_home = Path(os.environ.get("HF_HOME", Path.home() / ".cache/huggingface"))
    cache = Path(os.environ.get("HF_HUB_CACHE", hf_home / "hub"))
    repo = cache / "models--unsloth--Qwen3.5-4B-GGUF"
    ref = repo / "refs/main"
    if not ref.exists():
        sys.exit("画像モデルを取得してください: hf download unsloth/Qwen3.5-4B-GGUF Qwen3.5-4B-Q4_K_M.gguf mmproj-F16.gguf")
    snapshot = repo / "snapshots" / ref.read_text().strip()
    model = snapshot / f"{MODEL}.gguf"
    projector = snapshot / "mmproj-F16.gguf"
    if not model.is_file() or not projector.is_file():
        sys.exit(f"{snapshot} に {model.name} と {projector.name} が必要です")
    check_vram()
    cmd = ["/usr/bin/llama-server", "-m", str(model), "--mmproj", str(projector),
           "-c", "4096", "-np", "1", "-ngl", "all", "--alias", MODEL,
           "--host", "127.0.0.1", "--port", "0", "--no-webui", "--reasoning", "off"]
    with tempfile.TemporaryDirectory() as tmp:
        log = Path(tmp) / "server.log"
        with log.open("w") as output, subprocess.Popen(cmd, stdout=output, stderr=output) as proc:
            try:
                for _ in range(120):
                    if proc.poll() is not None:
                        break
                    match = re.search(r"listening on (http://127[.]0[.]0[.]1:[0-9]+)", log.read_text(errors="replace"))
                    if match:
                        base = match.group(1)
                        try:
                            with urllib.request.urlopen(base + "/health", timeout=1) as response:
                                ready = response.status == 200
                        except OSError:
                            ready = False
                        if ready:
                            yield base
                            return
                    time.sleep(1)
                sys.exit("画像用 llama-server の起動に失敗しました。\n" + log.read_text(errors="replace")[-1500:])
            finally:
                proc.terminate()
                try:
                    proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    proc.kill()


def parse_answer(answer):
    """モデルの応答から (hidden: bool, where: str) を取り出す。"""
    m = re.search(r"\{.*\}", answer, re.S)
    if m:
        try:
            obj = json.loads(m.group(0))
            return bool(obj.get("hidden")), str(obj.get("where", ""))
        except json.JSONDecodeError:
            pass
    is_hidden = '"hidden": true' in answer.replace('"hidden":true', '"hidden": true')
    wm = re.search(r'"where":\s*"([^"]*)"', answer)
    return is_hidden, (wm.group(1) if wm else "")


def check_frame(path):
    """怪しい切り抜きごとに (左下か右下か, 見えている文字) を返す。"""
    im = Image.open(path).convert("RGB")
    found = []
    for where, box in look.CROPS.items():
        png = look.png_bytes(im.crop(box))
        a = look.ask(MODEL, png, look.PROMPT_CROP.format(where=where))
        is_hidden, text = parse_answer(a)
        if not is_hidden:
            continue
        why = look.ask(MODEL, png, look.PROMPT_VERIFY.format(text=text)).strip()
        if why.lstrip("(").startswith("A"):  # キャラが隠している
            found.append((where, text))
    return found


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-stills", action="store_true", help="静止画を書き出し直さない")
    args = ap.parse_args()
    if not args.no_stills:
        subprocess.run([sys.executable, os.path.join(HERE, "render.py"), "--stills"], check=True,
                       stdout=subprocess.DEVNULL)
        print(file=sys.stderr)
    frames = sorted(f for f in os.listdir(STILLS) if f.endswith(".png"))
    if not frames:
        sys.exit(f"静止画がありません: {STILLS}")
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
    with image_server() as base:
        look.LLM = base
        inspect_frames(frames)


def inspect_frames(frames):
    t0, suspects = time.time(), []
    with open(RESULT, "w") as out:
        out.write("no\twhere\ttext\n")
        for i, f in enumerate(frames, 1):
            for where, text in check_frame(os.path.join(STILLS, f)):
                suspects.append((f[:3], where, text))
                out.write(f"{f[:3]}\t{where}\t{text}\n")
            print(f"\r{i} / {len(frames)}", end="", file=sys.stderr)
    print(f"\r{len(frames)} コマを {time.time() - t0:.0f} 秒で見た（{MODEL}）", file=sys.stderr)
    if not suspects:
        print("キャラに隠れている文字は見つかりませんでした。")
    else:
        print(f"キャラに隠れているかもしれないコマ（{len(suspects)} か所）:")
        for no, where, text in suspects:
            print(f"  {no} {where}: {text}  （{os.path.relpath(os.path.join(STILLS, no + '.png'), episode.ROOT)}）")
    print(RESULT, file=sys.stderr)


if __name__ == "__main__":
    main()
