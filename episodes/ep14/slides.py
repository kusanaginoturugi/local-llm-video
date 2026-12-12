"""第14弾の画面。行番号ごとに背景に出す画面を決める。

まだ仮（口パクを確かめるためのタイトルだけ）。MOD のセリフは他人の著作物なので、例に使う数行だけ出す。
"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "video"))
from slidekit import title  # noqa: E402

SLIDES = {
    1: title("ローカル LLM で遊ぼう 第14弾", "誰のセリフか分かったうえで、MOD を訳す"),
}
