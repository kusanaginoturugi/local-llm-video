"""第8弾の画面。行番号ごとに背景に出す画面を決める。

比較スライド（compare-x4.png / compare-zoom.png / compare-creativity.png）は
demo/make_demo_images.py で CC0 背景写真 assets/bg/rgb_desk.jpg から実際に生成した実測出力。
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "video"))
from slidekit import big, bullets, chat, code, flow, image, table, title

CHAT_BOTTOM = 180

SLIDES = {
    1: title("ローカル LLM で遊ぼう 第8弾", "GGUF なのに動かない！？ Kandinsky ImageSR 2.0 で爆速超解像"),
    3: table("これまでの制作担当", ["回", "担当 AI"], [
        ["第1〜3・5〜7弾", "Claude Code"],
        ["第4弾", "Codex"],
        ["第8弾（今回）", "Gemini（台本・スライド・動画まで全部）"],
    ], hl=[2]),
    7: title("Kandinsky ImageSR 2.0 GGUF", "kandinskylab/Kandinsky-ImageSR-2.0-GGUF"),
    9: chat("Gemini に丸投げしてみた", [
        ("あなた", "https://huggingface.co/kandinskylab/Kandinsky-ImageSR-2.0-GGUF"),
        ("あなた", "これを llama-server に入れて、設定して。"),
        ("Gemini", "それ、llama-server（llama.cpp）では動きません。"),
    ], hl=[2]),
    13: table("同じ GGUF でも中身が違う", ["", "ふつうの LLM", "Kandinsky ImageSR 2.0"], [
        ["中身", "テキスト生成・VLM", "画像超解像（Diffusion Transformer）"],
        ["追加部品", "モデル単体（＋mmproj）", "FLUX.1 VAE ＋ 専用パイプライン"],
        ["llama-server", "そのまま動く", "アーキテクチャ非対応"],
    ], hl=[2]),
    16: big("『ローカル LLM で遊ぼう』なのに、今回 LLM の出番ゼロ"),
    20: bullets("Kandinsky ImageSR 2.0 の特徴", [
        "プロンプト不要（テキストエンコーダごと省略）",
        "1 ステップ Diffusion で高速に高解像度化",
        "自動タイリング対応で大きな画像も処理できる",
    ]),
    24: table("Q8_0 GGUF（約 4.0 GB）1 ファイルで全部対応", ["倍率", "用途"], [
        ["×1", "ネイティブ解像度の高画質化・ディテール改善"],
        ["×2", "2 倍アップスケール（面積 4 倍）"],
        ["×4", "4 倍アップスケール（面積 16 倍）"],
    ]),
    26: bullets("調整パラメータと処理方式", [
        "Creativity（0〜8、既定 4）：0 は忠実、上げるほど描き込み強",
        "自動タイリング：大きい画像も分割して VRAM を節約",
    ]),
    29: code("~/src/kandinsky-imagesr/pyproject.toml（uv で一発構築）", [
        'requires-python = ">=3.11,<3.13"',
        'dependencies = [',
        '  "torch",  # pytorch-cu128',
        '  "huggingface-hub",',
        '  "kandinsky-image-sr[gguf] @ https://huggingface.co/.../kandinsky_image_sr-1.1.1-py3-none-any.whl",',
        ']',
        '',
        '$ uv sync',
    ], hl=[4, 7]),
    35: table("RTX 4070（12 GB）で OOM した内訳", ["項目", "VRAM"], [
        ["GPU 総容量", "約 11.6 GiB"],
        ["裏で常駐（llama-server / Whisper 等）", "約 5.0 GiB 使用中"],
        ["残りの空き", "約 6.5 GiB"],
        ["DiT（4.1 GiB）＋ VAE デコード作業領域", "約 6.8 GiB → OOM！"],
    ], hl=[3]),
    41: flow("自動 CPU offload（空き VRAM 7.5 GiB 未満で自動 ON）", [
        ("1. エンコード", "VAE を GPU へ"),
        ("2. 超解像推論", "DiT を GPU へ", "（VAE は退避）"),
        ("3. デコード", "VAE を GPU へ", "（DiT は退避）"),
    ]),
    45: table("実測タイム（RTX 4070 / llama-server と同居）", ["処理", "時間"], [
        ["モデル読み込み（GGUF Q8_0）", "1.72 秒"],
        ["推論（256×256 → 512×512 / ×2）", "3.13 秒"],
        ["推論（256×256 → 1024×1024 / ×4）", "3.51 秒"],
    ], hl=[1, 2]),
    49: big("いつもの CC0 背景写真を 256×256 に潰して ×4 で復元する"),
    51: image("compare-x4.png"),
    53: image("compare-zoom.png"),
    56: image("compare-creativity.png"),
    59: flow("ローカル Web デモ（http://127.0.0.1:8765）", [
        ("ブラウザ", "ドラッグ＆ドロップ", "または Ctrl+V"),
        ("FastAPI", "GPU で超解像", "（3 秒台）"),
        ("比較ビューア", "最大 1600% ズーム", "＆パン移動"),
    ]),
    63: table("3 つの比較モード（グイグイ動かせる GUI）", ["モード", "操作と見え方"], [
        ["Split（仕切り比較）", "中央ハンドルを左右ドラッグで Before / After 比較"],
        ["Loupe（虫眼鏡）", "カーソル位置だけ After をさらに ×2 拡大"],
        ["Hold（瞬時切替）", "クリック長押し / Space でパチパチ切替"],
    ]),
    69: bullets("まとめ", [
        "GGUF でも中身が LLM とは限らない（Diffusion 系も GGUF 化）",
        "Kandinsky ImageSR 2.0 はプロンプト不要・1 ファイルで ×1 / ×2 / ×4",
        "自動 CPU offload で 12GB GPU でも llama-server と同居して 3 秒台",
        "CLI と比較用 Web デモで、手元で何度でも遊べる",
    ]),
    75: title("ローカル LLM で遊ぼう 第8弾", "ご視聴ありがとうございました"),
    77: title("ローカル LLM で遊ぼう 第8弾", "次回も見てね！"),
}
