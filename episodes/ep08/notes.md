# 第8弾メモ：Kandinsky ImageSR 2.0 GGUF

## 作業計画

- テーマ：`kandinskylab/Kandinsky-ImageSR-2.0-GGUF`（画像超解像モデル）をローカル RTX 4070（12GB）で動かし、検証から Web デモ・動画化まで一貫して行う。
- 構成：
  1. GGUF だが LLM ではなく Diffusion Transformer なので `llama-server` では動かないことの確認
  2. `~/src/kandinsky-imagesr` で `uv` 環境構築、VRAM 不足（OOM）と自動 CPU offload での解決
  3. CC0 背景写真（`assets/bg/rgb_desk.jpg`）を `256×256` に縮小し、実測 `×4` 超解像（`1024×1024`）と `Creativity` 1 / 4 / 7 比較を作成
  4. FastAPI + 単一 HTML のローカル比較 Web デモ（Split / Loupe / Hold / 最大 1600% ズーム）の紹介
- フォーマット：第7弾と同じ Live2D（めたん・ずんだもん・つむぎ）、`build_script.py` / `build_direction.py` / `slides.py` / `meta.py` / `dict.tsv`。

## 実測記録（2026-11-29）

- 環境：Arch Linux / NVIDIA GeForce RTX 4070（VRAM 12GB、裏で `llama-server`・Whisper 等が約 5GB 使用中、空き約 6.5GB）
- 実行環境：`~/src/kandinsky-imagesr`（Python 3.12 / PyTorch 2.11.0+cu128 / `kandinsky-image-sr==1.1.1` / `gguf==0.19.0`）
- OOM の切り分け：
  - フル GPU 常駐では VAE デコード時に約 6.8 GiB 必要になり `CUDA out of memory`。
  - 空き VRAM が 7.5 GiB 未満のとき自動で `pipe.enable_model_cpu_offload()` を使うよう `upscale.py` に実装。
- 推論時間（`demo/bench.json` および CLI テスト）：
  - CLI `256×256 → 512×512`（`×2`, `c=4`）：モデル読み込み `1.72s` / 推論 `3.13s`
  - スライド素材 `256×256 → 1024×1024`（`×4`, `c=4`）：`3.51s`
  - 同 `×4, c=1`：`2.99s`
  - 同 `×4, c=7`：`2.70s`

## 作業記録

- 2026-11-29：
  - `demo/make_demo_images.py` で CC0 背景写真から実測比較スライド 3 枚（`compare-x4.png`, `compare-zoom.png`, `compare-creativity.png`）を生成。
  - `build_script.py`（77 行 / 8 章）、`build_direction.py`、`dict.tsv`、`slides.py`、`meta.py` を作成。
  - サムネイル生成後に `pill` 文字列がめたんと重なっていたため `("12GB GPU", "3.5秒")` に調整。
  - 67 行目の「長押し」が VOICEVOX で `ナゲシシ` と誤読されたため、`build_direction.py` の `YOMI` に `67: "長押し=ながおし"` を追加し、67 行目の音声再合成・字幕更新・動画再レンダリングを完了（485 秒 / `video.mp4` 166MB）。

## 引き継ぎ情報

- 動画・サムネイル・概要欄・字幕は `episodes/ep08/out/video/` に生成済み（`.gitignore` 対象）。
- YouTube 公開後に `README.md` の第8弾 URL と次回以降の `meta.py` の「これまでの回」へ URL を反映する。
- 関連ツール `~/src/kandinsky-imagesr` は https://github.com/kusanaginoturugi/kandinsky-imagesr として公開し、`episodes/ep08/meta.py` と `README.md` にリンクを反映済み。
