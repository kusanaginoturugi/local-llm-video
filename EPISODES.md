# ローカル LLM で遊ぼう：これまでの回

このパイプライン（[README](README.md)）で作っている YouTube の解説動画シリーズの記録です。新しい回を公開するたびに、ここへ足していきます。

- 第1弾：llama-server を立ち上げよう（2026-10-18 公開、`episodes/ep01/`）
  - 動画: https://youtu.be/3Sk9T1VqNsg
  - 記事: https://claude.ai/code/artifact/2be896e8-2ab9-4dd7-bf05-cff1beb45e71
  - 台本: https://claude.ai/code/artifact/45ace86b-536a-4dd5-a09a-cb9db2f17fa1
- 第2弾：whisper.cpp で音声入力を作ろう（2026-10-22 公開、`episodes/ep02/`）
  - 動画: https://youtu.be/k-ploGYRc_Q
  - 記事: https://claude.ai/artifact/Bdmebajj8SxkXZtU4cznmS
  - 台本: https://claude.ai/artifact/PJcRLgEeSwghav4EFVSSHE
  - 解説しているスクリプト: https://github.com/kusanaginoturugi/voice-input/tree/main/lite
- 第3弾：声で話しかけると声で返事をする AI（`episodes/ep03/`）
  - 動画: https://youtu.be/y-qOTJw_oSw
  - 記事: https://claude.ai/artifact/XUxWANTPfE6osvRi4zTb6U
  - 台本: https://claude.ai/artifact/XVRqxtD2fCeVedg1qbSC9c
  - 作った voice-chat: https://github.com/kusanaginoturugi/voice-chat
  - 台本は `episodes/ep03/build_script.py` から script.tsv と screens.tsv を書き出す。デモの返事（「パソコンのずんだもん」などの行）は `demo/run_demos.py` で実際に作った `demo/demos.json` を使う
- 第4弾：Local LLM Translator と PLaMo 3 Translate 0.8B（`episodes/ep04/`）
  - 動画: https://youtu.be/TUADm3MbcKE
  - 解説ページ: https://local-llm-plamo-translate-guide.brownhost.chatgpt.site/
  - 台本は `episodes/ep04/build_script.py`、演出は `episodes/ep04/build_direction.py` から生成する
  - `demo/benchmark.py` で拡張の Custom 設定に近い API リクエストを実測。`demo/results-gpu.json` と `demo/results-cpu.json` が原記録
  - 動画の速度画面は、拡張で同じ記事を翻訳した `demo/browser-translategemma12b-glow-tab.mkv` と `demo/browser-plamo-glow-tab.mkv` の実録。PLaMo は等速と4倍スローで見せる。両方ともキャッシュをオフにして Translation glow effect を有効にした
  - `demo/capture_tab.mjs` はブラウザのタブを直接録画する。12B はスクロール開始を8秒遅らせ、PLaMo は2秒後に開始する。12B の llama.cpp に言語を指定するため、録画時だけ `demo/translategemma_proxy.py` を使った
  - API の実測値と計測条件は `demo/results-gpu.json` と解説ページにまとめる。ブラウザの実録は体感用
  - 拡張の PLaMo 設定と実測条件は `episodes/ep04/notes.md` を参照
  - つむぎの乱入は公式イラストを参考にしたSD絵の怒り・笑顔差分を中央に表示する。画像は再配布せず、ローカルの `assets/official/tsumugi-sd-angry.png` と `assets/official/tsumugi-sd-happy.png` に置く

- 第5弾：スキャンした本を NDLOCR-Lite で検索できる PDF に（`episodes/ep05/`）
  - 動画: https://youtu.be/jIOJKEpbWB0
  - 記事: https://claude.ai/artifact/QaLfsP48pZJ9tTHoK1QNLQ（ソースは `episodes/ep05/article.html`）
  - 台本は `episodes/ep05/build_script.py`、演出と章は `episodes/ep05/build_direction.py` から生成する
  - デモの本は国立国会図書館デジタルコレクションの江戸川亂歩『一寸法師』（1935、保護期間満了）。`demo/fetch_ndl.sh` で取ってきて PDF にし、青空文庫版も落とす
  - OCR の環境は `demo/setup.sh`（NDLOCR-Lite v1.4.0 と onnxruntime-gpu）。答え合わせは `demo/compare_aozora.py` と `demo/crop_candidates.py`、紙を白くする実験は `demo/clean.py`
  - CPU と GPU の端末の画面は `video/termrec.py` で実行の記録を取り、時刻どおりに再生して作った（`demo/rec/`）。Firefox の検索の画面は `demo/rec/record_firefox.sh` で撮った
  - 計測と答え合わせの数字、判断の経緯は `episodes/ep05/notes.md`

- 第6弾：Kindle の英語の本を、手元の LLM で訳して読む（`episodes/ep06/`）
  - 動画: https://youtu.be/H36xadg0i-M
  - 作った kindle-ja: https://github.com/kusanaginoturugi/kindle-ja
  - 台本は `episodes/ep06/build_script.py`、演出と章は `episodes/ep06/build_direction.py` から生成する
  - デモの本は Kindle の 0 円の『地下の国のアリス』（Alice's Adventures Under Ground、1886 年の手書き本の複製、保護期間満了）。制作者が買った本のページや本文は出さない
  - 計測・実録・静止画は `demo/record_kindle.sh`（ワークスペース 9 に Firefox と kindle-ja の Emacs を並べて撮る）。実録は `demo/rec/`、静止画は `slides/`
  - 計測の数字、撮影でつまずいたこと、判断の経緯は `episodes/ep06/notes.md`
  - 第6弾は RTX 3060 の PC で作った（第5弾までは RTX 4070）。この PC にはつむぎの SD 絵がないので、確認用の動画はダミーの絵で組み立てた

- 番外編：めたんとずんだもんの落語『二人癖』（`episodes/sp01/`）
  - 動画: https://youtu.be/UoK0OB19OG0
  - 原作は柳家小さん（3代目）口演の速記（国立国会図書館デジタルコレクション、保護期間満了）。翻刻は `source/futari-guse.txt`
  - 台本は `build_script.py`、演出と章は `build_direction.py` から生成する。出囃子と追い出し太鼓は `demo/debayashi.py`（ホルスト「木星」より）と `demo/gaya.py`（客席のがや）で作り、
    動画で使う音は `sound/` に FLAC で入れてある（ほかの PC で作り直さずに組み立てられるように）
  - 候補の噺、権利、LLM で現代語訳を試した結果、決めたことは `episodes/sp01/notes.md`

- 第7弾：人間を演じる AI で、架空の読者会（`episodes/ep07/`）
  - 動画: https://youtu.be/eia4rQo36k0

- 第7弾外伝：13.5 万トークン丸ごと、ミオとサシ飲み（`episodes/sp02/`）
  - 動画: https://youtu.be/G53cLLA6EI8

- 第8弾：GGUF なのに動かない！？ Kandinsky ImageSR 2.0 で爆速超解像（`episodes/ep08/`）
  - 動画: https://youtu.be/odDQq-Zn41s
  - 作った CLI と Web デモ（kandinsky-imagesr）: https://github.com/kusanaginoturugi/kandinsky-imagesr
  - 台本は `episodes/ep08/build_script.py`、演出と章は `episodes/ep08/build_direction.py` から生成する
  - 比較スライドは `demo/make_demo_images.py` で CC0 背景写真 `assets/bg/rgb_desk.jpg` を `256×256` に縮小し、`Kandinsky-ImageSR-2.0-GGUF` で実際に `×4` 超解像（`1024×1024`）した実測出力から生成している
  - 実測値、OOM 回避（自動 CPU offload）、制作メモは `episodes/ep08/notes.md` を参照

- 第9弾：自炊本を ePub 3 に ＆ 目視レビュー 5 モデル徹底比較（`episodes/ep09/`）
  - 動画: https://youtu.be/LbviBbvNAhw
  - パイプライン（bookscan-epub）: https://github.com/kusanaginoturugi/bookscan-epub
  - 台本は `episodes/ep09/build_script.py`、演出と章は `episodes/ep09/build_direction.py`、5 モデル比較グラフは `demo/make_charts.py` から生成する
  - この回からサムネイル（`video/make_thumbnail.py`）も Live2D モデル（坂本アヒル式）に対応し、`video/render.py` / `video/live2d_frames.py` で話者以外のキャラへの継続表情指定（`ずんだもん:exp_sleep` 等）にも対応した
  - 読みの確認と制作メモは `episodes/ep09/notes.md` を参照

- 第10弾：物干し台のキャップを 3D プリンタで作り直す（`episodes/ep10/`）
  - 動画: https://youtu.be/uqMQFZlZnRQ
  - 英語字幕 `out/video/subtitles.en.srt` は、公開後に作った（訳は `subtitles_en.tsv`）

- 第11弾：英語字幕を手元の LLM で作る（`episodes/ep11/`）
  - 動画: https://youtu.be/t_MmfEy2Jlk
  - 記事: https://claude.ai/artifact/DMwSXUqiPkvLArfe32sdyu
  - 字幕を手元の Hy-MT3-7B で訳し、Gemini 4 Hydrogen に怪しい行を挙げさせる形にした経緯と数字は `video/translate_bench/notes.md`

- 第12弾：音声認識ガチバトル・地獄耳はどいつだ（`episodes/ep12/`）
  - 動画: https://youtu.be/654IK6xQf8M
  - 結果のまとめ（ステージごとの表・グラフ・6 台のキャラ設定）: https://claude.ai/artifact/HeJFuBDZBiqTWn6JpYjUs2
  - 音声認識 6 台の計測とラリーの組み立ては `voice/asr_bench/notes.md`・`voice/asr_bench/rally.md`。6 台の声は Irodori-TTS v5 Small で作った
  - サムネイルは YouTube の A/B テストで 3 枚（めたん・つむぎ・前の型）を比べている

- 第13弾：OCR 頂上決戦・国会図書館 vs 0.8B の新星（`episodes/ep13/`）
  - 動画: https://youtu.be/B6GuSOY0q80
  - 台本: https://claude.ai/artifact/6LKAoHfiqPA7AmAPsA53zU
  - NDLOCR-Lite 2.0 と Stockmark-OCR の 3 試合（一寸法師・自炊本・情報通信白書）の計測と判断は `episodes/ep13/notes.md`。採点は `episodes/ep13/demo/score.py`
  - Stockmark-OCR は bookscan-epub のパ／バの判定に 3 人目の読み手として入れた
  - サムネイルは YouTube の A/B テストで 3 枚（めたん・つむぎ・前の型）を比べている

- 第14弾：Skyrim の MOD を手元の LLM で訳し直す・美人なのに「俺」!?（`episodes/ep14/`）
  - 動画: https://youtu.be/NLRygZS83TM
  - Sofia Follower の話し手を esp から取ってプロンプトに足す（xtranslator-llm-proxy）。計測と判断は `episodes/ep14/notes.md`
  - 出演は Nano と伊達さん（Irodori-TTS の声、Z-Image-Turbo と FLUX.2 klein の立ち絵、声の大きさで口パク）
  - サムネイルは YouTube の A/B テストで 3 枚（Nano・伊達さん・「179行→0」）を比べている

第1〜3弾の制作には Claude Code、画面の撮影には Claude in Chrome を使用しました。第4弾の台本・記事・検証・動画の組み立てには Codex GPT-6-Sol、第5・6弾には Claude Code（Claude Opus 5.5）、第8弾の環境構築・Web デモ・台本・演出・動画の組み立てには Gemini（Antigravity）を使用しました。
