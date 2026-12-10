# local-llm-video：AI マルチモデルの動画制作パイプライン

コーディングエージェント（Claude Code ほか）を中心に、クラウドと手元の複数の AI を工程ごとに使い分けて、キャラクターが掛け合う解説動画を作るパイプラインです。
台本（TSV）から VOICEVOX で声を合成し、Live2D のキャラクターが動く動画・字幕・英語字幕・概要欄・サムネイルまでを組み立てます。
このパイプラインで作っているのが、YouTube の解説動画シリーズ「[ローカル LLM で遊ぼう](#これで作っているものローカル-llm-で遊ぼう)」です。

## パイプライン

人（制作者）は、題材を決め、台本やプレビューを見てはダメ出しして書き直させ、最後に音だけで通して聞いて、公開ボタンを押します。手を動かすのは、次の AI と道具です。

```mermaid
flowchart TD
  idea["題材を決める"]:::human

  subgraph S1["台本"]
    script["台本・演出・画面を書く<br>build_script.py / build_direction.py / slides.py"]:::agent
    readscript["台本を読んでダメ出し"]:::human
  end

  subgraph S2["声"]
    synth["声の合成<br>VOICEVOX ENGINE"]:::tool
    kana["読み（カナ）を字で確かめる<br>voice/check.py --kana"]:::agent
    asr["文字起こしと比べる<br>whisper-server 互換"]:::local
  end

  subgraph S3["動画"]
    render["動画・字幕・概要欄・サムネイル<br>Live2D + ffmpeg（声を −14 LUFS に）"]:::tool
    look["隠れた文字探し（任意）<br>gemma-4-12B"]:::local
    preview["プレビューを見てダメ出し<br>render.py --preview / --still"]:::human
  end

  subgraph S4["英語字幕"]
    mt["英訳<br>Hy-MT3-7B"]:::local
    review["怪しい行を挙げる<br>Gemini 4 Hydrogen（agy）"]:::cloud
    fix["挙がった行だけ確かめて直す"]:::agent
  end

  subgraph S5["公開"]
    check["そろっているか確かめる<br>video/publish_check.py"]:::agent
    listen["音だけで通して聞く"]:::human
    studio["YouTube Studio に入力<br>Claude in Chrome"]:::cloud
    publish["公開ボタンを押す"]:::human
  end

  idea --> script --> readscript
  readscript -- "書き直させる" --> script
  readscript --> synth --> kana
  synth -.-> asr -.-> kana
  kana -- "読み違いは直して合成し直す" --> synth
  kana --> render
  render -.-> look
  render --> preview
  preview -- "台本・演出・画面・読みを直させる" --> script
  render --> mt --> review --> fix
  fix --> check
  render --> check
  check --> listen --> studio --> publish
  listen -- "気になったところを直させる" --> script

  classDef human fill:#fde2e4,stroke:#c9184a,color:#000
  classDef agent fill:#e2ecfd,stroke:#1d4ed8,color:#000
  classDef local fill:#e3f6e5,stroke:#2b8a3e,color:#000
  classDef cloud fill:#fff3cd,stroke:#b8860b,color:#000
  classDef tool fill:#eeeeee,stroke:#555,color:#000
```

色：赤＝人（制作者）、青＝コーディングエージェント（Claude Code ほか）、緑＝手元の LLM、黄＝クラウドの AI、灰＝ツール。点線は補助の確認。

| 工程 | 担当 |
| --- | --- |
| 台本・演出・画面・組み立て（コマンドを流す） | コーディングエージェント：Claude Code（第4弾は Codex、第8弾は Gemini（Antigravity）） |
| 声 | VOICEVOX ENGINE（四国めたん・ずんだもん・春日部つむぎ） |
| キャラクターの動き | Live2D（live2d-py、坂本アヒル式のモデル） |
| 読みの確認 | エージェント（Claude か Gemini）が、合成した読み（カナ）を字で見る。文字起こし（whisper-server 互換）との比較も使う |
| 英語字幕の翻訳 | 手元の Hy-MT3-7B（llama-server） |
| 英語字幕の見直し | Gemini 4 Hydrogen（agy）が怪しい行を挙げ、エージェントがその行だけ確かめる |
| 隠れた文字探し（任意） | 手元の gemma-4-12B |
| 動画・音量 | ffmpeg（声を −14 LUFS にそろえてから BGM を重ねる） |
| YouTube Studio への入力 | Claude in Chrome（概要欄・英語字幕） |

どの工程をどの AI に任せるかは、測って決めています（記録は `video/translate_bench/`・`video/look_bench/`・`voice/kana_bench/` の `notes.md`）。
たとえば、読みの確認を手元の LLM に任せる案は、漢字の読み違いを見逃すので見送りました。

## 自分の動画を作る

フォークして Claude Code で開けば、`CLAUDE.md` に、そろえるもの・新しい回の作り方・公開前の確認の手順がまとめてあります（Codex は `AGENTS.md`、Gemini は `GEMINI.md` から同じものを読みます）。
声・Live2D モデル・BGM は、どれも無料で手に入ります（下の「必要なもの」と「ライセンスと利用条件」）。

## これで作っているもの：ローカル LLM で遊ぼう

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

第1〜3弾の制作には Claude Code、画面の撮影には Claude in Chrome を使用しました。第4弾の台本・記事・検証・動画の組み立てには Codex GPT-6-Sol、第5・6弾には Claude Code（Claude Opus 5.5）、第8弾の環境構築・Web デモ・台本・演出・動画の組み立てには Gemini（Antigravity）を使用しました。

## 構成

回ごとのファイルは `episodes/epNN/` にまとめ、作る回は環境変数 `EPISODE`（例 `EPISODE=ep01`）で選びます。指定がなければいちばん新しい回です。
番外編は `episodes/sp01/` のように `ep` で始まらない名前で置き、`EPISODE=sp01` で選びます（見た目は今のシリーズと同じ）。

| パス | 中身 |
| --- | --- |
| `episodes/epNN/build_script.py` | 台本を書くところ。`script.tsv` を書き出す（第3弾から） |
| `episodes/epNN/build_direction.py` | 演出と章。`direction.tsv` と `screens.tsv` を書き出す（これがある回は TSV を直接直さない） |
| `episodes/epNN/script.tsv` | 台本（行番号・話者・セリフ） |
| `episodes/epNN/direction.tsv` | 行ごとの演出（声のスタイル・抑揚・速さ `speed`・前の間・動き・リアクションの SD 絵／Live2D の表情）と、その行だけの読み（`yomi`）。`sound` 列に wav を書くと、その行は声の代わりにその音を鳴らす（番外編のお囃子） |
| `episodes/epNN/dict.tsv` | この回だけで使う読み |
| `episodes/epNN/screens.tsv` | 行ごとのセクション名と、台本の「画面」欄 |
| `episodes/epNN/slides.py` | 行番号ごとに背景に出す画面（表・ターミナル・スクショなど）。`NOTES` に書くと、画面の下に補足（※）を出す（番外編から） |
| `episodes/epNN/slides/` | その回の構成図とスクリーンショット |
| `episodes/epNN/meta.py` | 概要欄の文面とサムネイルの文言 |
| `episodes/epNN/demo/` | 撮影や検証に使った設定と素材 |
| `episodes/epNN/out/` | 生成物（音声 `voice/`、動画・概要欄・字幕・サムネイル `video/`）。リポジトリには入れない |
| `characters.md` | 登場キャラクターの公式設定と、この動画での扱い（話し方・お互いの呼び方） |
| `episode.py` | 作る回を決め、その回のファイルの場所を返す |
| `voice/dict_common.tsv` | シリーズ共通の読み（毎回出てくる技術用語） |
| `voice/synth.py` | VOICEVOX で一括合成し、その回の `out/voice/` に wav とタイムラインを出す |
| `voice/score.py` | 音名と長さを並べたテキストから、VOICEVOX の歌の楽譜（JSON）を作る。direction.tsv の sing 列に .txt を書けば synth.py が直接読む |
| `voice/check.py` | 合成した読み（カナ）を全行出す（`--kana`）。合成した声を文字起こしし、台本とずれている行を一覧にする |
| `video/slidekit.py` | `slides.py` で使う画面の部品（title・table・term・flow など） |
| `video/make_mouths.py` | 公式の SD 絵から口パク用の差分（閉じ・半開き・開き）を作る |
| `video/termshot.py` | コマンドを仮想の端末で動かし、画面を PNG にする（pyte が必要） |
| `video/termrec.py` | コマンドを仮想の端末で動かして出力と時刻を記録し、あとで動画にする（pyte が必要） |
| `video/live2d_frames.py` | 第7弾から：Live2D のめたんとずんだもんを台本の時間どおりに動かし、`render.py` に 1 コマずつ渡す |
| `video/render.py` | 動画 `video.mp4`、概要欄 `description.txt`、字幕 `subtitles.srt` を作る（字幕だけなら `--srt`） |
| `video/look_check.py` | 全行の 1 コマを書き出し、キャラに隠れて読めないスライドの文字を手元の gemma-4-12B に探させる（必須ではない） |
| `video/translate_srt.py` | 字幕を手元の Hy-MT3-7B で英語に訳し、`subtitles_en.tsv` と英語字幕 `subtitles.en.srt` を作る |
| `video/review_en.py` | 英訳を agy の gemini-4-hydrogen-medium に見直させ、意味の変わっている行と直した訳を一覧にする |
| `video/publish_check.py` | 公開前に、動画・音量・字幕・概要欄・サムネイル・読みの確認・合成し直しを、まとめて確かめる |
| `video/make_thumbnail.py` | サムネイル `thumbnail.png`（1280x720）を作る |
| `assets/fetch_official.sh` | 公式の SD 絵（ふだんの絵とリアクション用の表情違い）を zunko.jp から取ってくる |
| `assets/fetch_bgm.sh` | BGM（魔王魂）を取ってくる |
| `assets/live2d/` | 公式ショップの Live2D モデル（坂本アヒル式）。リポジトリには入れない |
| `assets/bg/rgb_desk.jpg` | 背景写真（CC0） |

## 必要なもの

- Python 3（Pillow、numpy）
- ffmpeg
- VOICEVOX ENGINE（既定は `http://localhost:50021`。`VOICEVOX_URL` で変えられる）
- フォント：Noto Sans CJK JP、PlemolJP Console（AUR の `ttf-plemoljp-bin`。第5弾までは Cica）（パスは `video/render.py` の先頭）
- 第7弾から：公式ショップの Live2D モデル（`assets/live2d/`）と、それを動かす `.venv-live2d`（下の「Live2D」）

## 作り方

```sh
sh assets/fetch_official.sh      # 公式イラストを取得（PSD の変換に ffmpeg を使う）
sh assets/fetch_bgm.sh           # BGM を取得
python3 video/make_mouths.py     # 口パク用の差分を作る
python3 voice/synth.py           # 音声を合成（--kana all で読みの確認）
python3 video/render.py          # 動画と概要欄と字幕を作る
python3 video/make_thumbnail.py  # サムネイルを作る
python3 video/translate_srt.py   # 英語字幕を作る
python3 video/review_en.py       # 英訳の怪しい行を挙げさせる（採る直しは subtitles_en.tsv に書いて --srt）
python3 video/publish_check.py   # 公開前に、そろっているかを確かめる
EPISODE=ep01 python3 video/render.py   # 前の回を作り直す
```

### Live2D（第7弾から）

第7弾（と番外編）から、めたん・ずんだもん・つむぎは Live2D で動かします。表情の付け方は `characters.md` の「見た目」を見てください。

```sh
# 公式ショップで 0 円で買った zip と、つむぎの zip（Booth）を assets/live2d/ に置いて展開する
# （中のフォルダ名を metan/ と zundamon/ と tsumugi/ にする。zip のファイル名は cp932 なので unzip -O cp932）
# ずんだもんは v2（2026-12-09 配布、zip は「〜Live2Dモデルv2.zip」）を使う。v2 の zip はそのまま unzip でよく、
# 中の「ずんだもん(坂本アヒル式) v2/zundamon_ahirushiki/」を zundamon/ にする。v1 とはキャンバスの大きさが違い、そのままでは切り抜く位置が合わない
#   assets/live2d/metan/shikoku_metan.model3.json
#   assets/live2d/zundamon/zundamon.model3.json
#   assets/live2d/tsumugi/kasukabe_tsumugi.model3.json
python3 -m venv .venv-live2d
.venv-live2d/bin/pip install live2d-py==1.0.0 glfw PyOpenGL numpy pillow
```

#### ずんだもんを v1 から v2 にする（2026-12-10 のコミットから）

`video/live2d_frames.py` は 2026-12-10 から v2 に合わせてある。v1 を置いたままの環境で pull すると、エラーは出ずに、ずんだもんが画面の右下にはみ出して耳しか映らない（切り抜く位置が v2 の 2 倍のキャンバスに合わせてあるため）。
pull したら、動画やサムネイルを作る前に差し替える。v2 の zip は git に入っていないので、公式ショップの購入履歴から取り直すか、手元のほかの PC の `assets/live2d/` から持ってくる。

```sh
cd assets/live2d
mv zundamon zundamon_v1            # 戻せるように残す（git 管理外）
unzip -q 'ずんだもん(坂本アヒル式) Live2Dモデルv2.zip'
mv 'ずんだもん(坂本アヒル式) v2/zundamon_ahirushiki' zundamon
rmdir 'ずんだもん(坂本アヒル式) v2'
ls -d zundamon/zundamon.4096       # v2 ならある（v1 は zundamon.2048）
```

確かめるときは、`EPISODE=ep09 python3 video/render.py --still 20` で `episodes/ep09/out/video/still_020.png` を見て、ずんだもんが右の列に頭から胸まで収まっていればよい（合成済みの回ならどれでもよい）。
`.venv-live2d` は作り直さなくてよい（live2d-py 1.0.0 のままで動く）。違いの詳細は `episodes/ep11/notes.md` の「ずんだもんの Live2D を v2 にした」。

`render.py` はシステムの Python のまま動き、`.venv-live2d` で `video/live2d_frames.py` を子プロセスとして立ち上げて、1 コマずつ絵を受け取ります。
GPU（OpenGL）で描くので、デスクトップのセッションの中で動かしてください（見えないウィンドウを作ります）。
live2d-py は Live2D Cubism SDK を使います。個人の制作では出版許諾契約は要りません（[SDK のライセンス](https://www.live2d.com/sdk/license/)）。

読みの置き換えは、行ごとの読み（`direction.tsv` の `yomi` 列、例 `九割五分=きゅうわりごぶ;黄色=きいろ`）→ この動画の辞書 → シリーズ共通の辞書の順に当てます。
VOICEVOX 本体のユーザー辞書は変更しません。英字の語は単語の区切りでだけ置き換えます（`ini` は `Gemini` には当たりません）。
1 か所だけの読み間違いは辞書に入れず、行ごとの読みで直してください。`annotate` 列が `yes` の語は、字幕で最初に出たときだけ「VRAM（ブイラム）」のように読みを添えます。

耳が VOICEVOX の読み方に慣れると、聞き間違えやすい読みに気づきにくくなります。公開の前に `voice/check.py` で 2 通りに確かめます（手順は `CLAUDE.md` の「合成したあと、公開する前に」）。

- `python3 voice/check.py --kana`：合成した読み（カナ）を全行出します。「5分の1」を「ゴフンノイチ」と読むような、同じ字の読み違いはここでしか見つかりません。辞書や読みを直したのにまだ合成し直していない行には「※合成し直し」と付きます。
- 手元の LLM に読みを確かめさせる実験（`voice/kana_bench.py`、記録は `voice/kana_bench/notes.md`）。別の辞書の読みと突き合わせる `voice/reading_diff.py` は Sudachi を使います：`python3 -m venv .venv-sudachi && .venv-sudachi/bin/pip install sudachipy sudachidict_core`
- `python3 voice/check.py`：合成した声を文字起こしのサーバー（既定は音声入力で常駐している Haas の whisper-server 互換の口 `http://127.0.0.1:7860/inference`。`ASR_URL` で変えられる）に送り、台本とずれている行を、ずれの大きい順に出します（第1弾では「Qwen 3」が「クエン酸」と書き取られて見つかりました）。英語をカタカナで書き取るだけのずれも出るので、上から耳で確かめてください。

確認用に、`video/render.py --preview 30`（先頭 30 秒）、`--start 1000 --preview 40`（1000 秒から 40 秒）、`--still 64`（64 行目の 1 コマ）、`--description`（概要欄だけ）が使えます。

## ライセンスと利用条件

このリポジトリのコード、台本、演出データ、構成図は MIT License です（`LICENSE`）。背景写真と、次に挙げる素材は除きます。

次のものは、それぞれの規約に従ってください。

- 音声：VOICEVOX で合成した四国めたん・ずんだもん・春日部つむぎの音声は、[VOICEVOX 利用規約](https://voicevox.hiroshiba.jp/term/)と各音源の利用規約に従います。公開時はクレジット表記「VOICEVOX:四国めたん」「VOICEVOX:ずんだもん」「VOICEVOX:春日部つむぎ」が必要です。
- イラスト：四国めたん・ずんだもんのイラストは[東北ずん子・ずんだもんプロジェクト](https://zunko.jp/)の公式素材です。[キャラクター利用ガイドライン](https://zunko.jp/guideline.html)に従ってください。再配布を避けるため、画像そのものと口パク差分はリポジトリに含めていません。
- Live2D モデル：[四国めたん](https://shop.zunko.jp/products/live2d%E3%83%A2%E3%83%87%E3%83%AB-%E5%9B%9B%E5%9B%BD%E3%82%81%E3%81%9F%E3%82%93-%E5%9D%82%E6%9C%AC%E3%82%A2%E3%83%92%E3%83%AB%E5%BC%8F)・[ずんだもん](https://shop.zunko.jp/products/live2d%E3%83%A2%E3%83%87%E3%83%AB-%E3%81%9A%E3%82%93%E3%81%A0%E3%82%82%E3%82%93-%E5%9D%82%E6%9C%AC%E3%82%A2%E3%83%92%E3%83%AB%E5%BC%8F)（坂本アヒル式）は東北ずん子・ずんだもんプロジェクト公式ショップで 0 円で購入したものです（購入の手続きは要りますが、無料です）。ローカルの `assets/live2d/` に置き、リポジトリには含めません。
- 春日部つむぎ：Live2D モデル（坂本アヒル式）は [KASUKABEproject の Booth](https://kasukabe294.booth.pm/items/8818575) で無料で配られているものです（加筆・加工しない、個人活動なら収益化してよい、二次配布しない）。ローカルの `assets/live2d/` に置き、リポジトリには含めません。第4弾のSD絵は[KASUKABEproject の公式立ち絵](https://kasukabe294.booth.pm/items/3474402)を参考に生成・編集したものです。画像はリポジトリに含めず、動画に使用します。
- スクリーンショット：`episodes/ep01/slides/hf-*.png` と `episodes/ep02/slides/hf-whisper-files.png` は Hugging Face の画面、`episodes/ep02/slides/voxtype-github.png` は GitHub の画面です。
- BGM：[魔王魂](https://maou.audio/)「[アコースティック51](https://maou.audio/bgm_acoustic51/)」（CC BY 4.0）。公開時はクレジット表記「BGM：魔王魂」が必要です。リポジトリには曲ファイルを含めていません。
- 背景写真：SankalpSasnur「[RGB desktop computer setup with keyboard and monitor](https://commons.wikimedia.org/wiki/File:RGB_desktop_computer_setup_with_keyboard_and_monitor.jpg)」（CC0、Wikimedia Commons）。
