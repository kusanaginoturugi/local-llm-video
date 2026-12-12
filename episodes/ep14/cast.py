"""第14弾の出演者（Live2D ではなく、1 枚の立ち絵を口パクとまばたきで動かす）。

render.py と synth.py が読む。めたん・ずんだもん・つむぎはこの回は出ない（制作者、2026-12-12）。
crop は立ち絵（832x1216）から胸から上を切る範囲。絵は cast/<slug>.png（土台。口を閉じた絵）・_mouth1（半開き）・_mouth2（開き）・_blink。作り方は demo/make_cast.py。
伊達さんの土台は、ひげをそろえるために差分から貼った date_mouth0.png（notes.md）。
"""
CAST = {
    "Nano": {"side": "left", "base": "nano", "pan": -0.35, "crop": (16, 20, 816, 820)},
    "伊達": {"side": "right", "base": "date_mouth0", "slug": "date", "pan": 0.35, "crop": (16, 140, 816, 940)},
}
