# local-llm-video：AI マルチモデルの動画制作パイプライン

コーディングエージェント（Claude Code ほか）を中心に、クラウドと手元の複数の AI を工程ごとに使い分けて、キャラクターが掛け合う解説動画を作るパイプラインです。
台本（TSV）から VOICEVOX で声を合成し、Live2D のキャラクターが動く動画・字幕・英語字幕・概要欄・サムネイルまでを組み立てます。
このパイプラインで作っているのが、YouTube の解説動画シリーズ「[ローカル LLM で遊ぼう](EPISODES.md)」です。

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
    mt["英訳<br>PLaMo 3 Translate 0.8B"]:::local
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
| 英語字幕の翻訳 | 手元の PLaMo 3 Translate 0.8B（llama-server） |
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

YouTube の解説動画シリーズ「ローカル LLM で遊ぼう」を作っています。各回の動画・記事・作ったツールのリンクと、回ごとの制作メモの場所は [EPISODES.md](EPISODES.md) にまとめています。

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
| `video/look_check.py` | 全行の 1 コマを書き出し、キャラに隠れて読めないスライドの文字を手元の Qwen3.5-4B に探させる（必須ではない） |
| `video/translate_srt.py` | 字幕を手元の PLaMo 3 Translate 0.8B で英語に訳し、`subtitles_en.tsv` と英語字幕 `subtitles.en.srt` を作る |
| `video/review_en.py` | 英訳を agy の gemini-4-hydrogen-medium に見直させ、意味の変わっている行と直した訳を一覧にする |
| `video/publish_check.py` | 公開前に、動画・音量・字幕・概要欄・サムネイル・読みの確認・合成し直しを、まとめて確かめる |
| `video/make_thumbnail.py` | サムネイル `thumbnail.png`（1280x720）を作る |
| `assets/fetch_official.sh` | 公式の SD 絵（ふだんの絵とリアクション用の表情違い）を zunko.jp から取ってくる |
| `assets/fetch_bgm.sh` | BGM（魔王魂）を取ってくる |
| `assets/live2d/` | 公式ショップの Live2D モデル（坂本アヒル式）。リポジトリには入れない |
| `assets/bg/rgb_desk.jpg` | 背景写真（CC0） |

### 文字の隠れを調べる（任意）

初回に `hf download unsloth/Qwen3.5-4B-GGUF Qwen3.5-4B-Q4_K_M.gguf mmproj-F16.gguf` で本体と画像用ファイルを取得する。
`python3 video/look_check.py` は専用の `/usr/bin/llama-server` を起動し、全コマを調べてから停止する。常駐の翻訳モデルはそのまま使える。
起動直前に `nvidia-smi` で空き VRAM を表示する。4,500 MiB 未満ならモデルを読み込む前に終了し、取得できない環境では警告して続行する。
既存のサーバーを使うときは `LLM_URL` にベース URL を、別のモデルを使うときは `LOOK_MODEL` にそのサーバーのモデル名を指定する。

## 必要なもの

- Python 3（Pillow、numpy）
- ffmpeg
- VOICEVOX ENGINE（既定は `http://localhost:50021`。`VOICEVOX_URL` で変えられる）。GPU を空けておくため常駐させず、docker の `voicevox` コンテナを合成するときだけ `docker start voicevox` で起こし、終わったら `docker stop voicevox` で止める。起動が `libnvidia-egl-wayland2.so…: no such file` で失敗したら、NVIDIA のライブラリが更新されて CDI の定義が古くなっているので、`sudo systemctl start nvidia-cdi-refresh.service` を実行してから起こし直す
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

- `python3 voice/check.py --kana`：合成した読み（カナ）を全行出します。「5分の1」を「ゴフンノイチ」と読むような、同じ字の読み違いもカナなら見つけられます。辞書や読みを直したのにまだ合成し直していない行には「※合成し直し」と付きます。
- `EPISODE=ep15 python3 voice/check.py --llm nemetron-bolt --only 75,76,91`：読み違いの候補を探す補助用です。`--only` を省くと全行のうち VOICEVOX の台詞が対象になります。
  Mecari で台本を語に分け、漢字・数字・英字などを含む語を一つずつ、台本の文脈からどういう意味でどう読むか LLM に聞きます。
  合成時のカナと辞書の読みは伏せます。たとえば「空のコマンド」を「ソラノコマンド」と読んだとき、LLM が「カラ」と答えれば行番号と両方の読みが出ます。
  予測自体も間違えるので、結果は確認候補です。判定不能の語も表示し、辞書や音声は書き換えません。
  Mecari と隣の `llamacpp-settings/bin/llm-batch.sh` を使います（場所は `LLM_BATCH_LIB` で変更可）。1 回の確認で専用サーバーを 1 回起動し、終了時に停止します。
  既存サーバーを使う場合は `LLM_URL=http://127.0.0.1:8080` のように指定します。
- 手元の LLM に読みを確かめさせる実験（`voice/kana_bench.py`、記録は `voice/kana_bench/notes.md`）。別の辞書の読みと突き合わせる `voice/reading_diff.py` は Sudachi を使います：`python3 -m venv .venv-sudachi && .venv-sudachi/bin/pip install sudachipy sudachidict_core`
- Mecari（Google の読みとアクセントの予測、Apache 2.0）：第15弾から、`voice/synth.py` はアクセント（句の区切りと、どこで下がるか）を Mecari のものにして合成します（読みは VOICEVOX のまま。ないときは VOICEVOX のアクセントのまま作ります）。
  読みの突き合わせにも使えます（`voice/mecari.py`、`python3 voice/reading_diff.py --mecari "文"`）。
  ビルドには bazelisk・clang・libc++ が要ります（Arch なら `pacman -S bazelisk clang libc++`）。Gloop が libstdc++ を受け付けないので、Bazel の自動設定に libc++ を渡します。
  `git clone https://github.com/google/mecari ~/src/mecari && cd ~/src/mecari && CC=clang CXX=clang++ BAZEL_CXXOPTS=-stdlib=libc++ BAZEL_LINKOPTS=-stdlib=libc++:-lm BAZEL_LINKLIBS=-lc++ bazelisk build -c opt //mecari:mecari_analyze_main`（初回は 5 分ほど）。
  モデルは [Releases](https://github.com/google/mecari/releases) の `mecari_prons_pitch.bin.xz` を `~/src/mecari-models/` に置いて `unxz` します。場所は `MECARI_BIN`・`MECARI_MODEL` で変えられます。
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
