# CLAUDE.md

YouTube の解説動画シリーズ「ローカル LLM で遊ぼう」を作るリポジトリ。台本（TSV）から VOICEVOX で声を合成し、
Live2D のキャラ（四国めたん・ずんだもん・春日部つむぎ）が掛け合う動画・字幕・英語字幕・概要欄・サムネイルまでを Python で組み立てる。
ファイルの一覧・素材の取り方・ライセンスは README.md、これまでの回の一覧は EPISODES.md、キャラの設定と回をまたいだ決めごとは characters.md、
回ごとの経緯・計測・読みの確認の記録は `episodes/epNN/notes.md`。

エージェント向けの手順はこのファイルにまとめてある（AGENTS.md・GEMINI.md はここを指すだけ）。手順を変えるときはここを直す。
ユーザーとのやり取り・コメント・ドキュメント・コミットメッセージは日本語。コミットは「第N弾：〜」の形。
文中の「制作者」は、このリポジトリで動画を作っている人（フォークした人なら、その人）。

## フォークして別の動画を作る

この節は、フォークした人が自分の題材で 1 本作るときのもの。ユーザーが「〜の動画を作りたい」と言ったら、まずここを見て、
足りないもの（下の「最低限そろえるもの」）を確かめてから台本に入る。

### 最低限そろえるもの

- Python 3（Pillow・numpy）、ffmpeg、VOICEVOX ENGINE（`http://localhost:50021`、`VOICEVOX_URL` で変える）
- フォント：Noto Sans CJK JP・PlemolJP Console・Noto Color Emoji。パスは `video/render.py` の先頭に Arch Linux の場所で直書きなので、ほかの OS では書き換える
- BGM：`sh assets/fetch_bgm.sh`
- Live2D モデル（坂本アヒル式。めたん・ずんだもんは東北ずん子・ずんだもんプロジェクト公式ショップで 0 円で購入〔手続きは要る〕、つむぎは KASUKABEproject の Booth で無料）を
  （めたん https://shop.zunko.jp/products/live2d%E3%83%A2%E3%83%87%E3%83%AB-%E5%9B%9B%E5%9B%BD%E3%82%81%E3%81%9F%E3%82%93-%E5%9D%82%E6%9C%AC%E3%82%A2%E3%83%92%E3%83%AB%E5%BC%8F 、ずんだもん https://shop.zunko.jp/products/live2d%E3%83%A2%E3%83%87%E3%83%AB-%E3%81%9A%E3%82%93%E3%81%A0%E3%82%82%E3%82%93-%E5%9D%82%E6%9C%AC%E3%82%A2%E3%83%92%E3%83%AB%E5%BC%8F 、つむぎ https://kasukabe294.booth.pm/items/8818575 ）
  `assets/live2d/` に展開して `.venv-live2d` を作る（README の「Live2D」）。第7弾からの見た目（`render.py` の `LIVE2D`）はこれがないと組み立てられない。
- オチで出す SD 絵（`react` に `zunmon_3017` などと書く行）を使うなら、`sh assets/fetch_official.sh` → `python3 video/make_mouths.py`
- NVIDIA の GPU がなければ `VCODEC=x264`

英語字幕・文字起こしの比較・見た目の確認は、手元に LLM のサーバーがなければ省いてよい（下の「外部のサービス」）。

### 新しい回の作り方

1. いちばん新しい回（`episodes/` の `ep` で始まるもの）を `episodes/epNN/` に写し、`out/`・`notes.md`・`subtitles_en.tsv`・`slides/`・`demo/` は持ってこない。
   中身は、`build_script.py`・`build_direction.py`・`slides.py`・`meta.py`・`dict.tsv`（見出しの行だけ残す）。フォルダの名前の数字が「第N弾」になる
2. `build_script.py` の `DIALOGUE` に台本を書く（`#` 行が章、1 行が「話し手<TAB>セリフ」）。話し手は `voice/synth.py` の `SPEAKERS` にある名前だけ
3. `build_direction.py` の `SCREENS`（行番号ごとの画面の説明）と演出、`slides.py`（行番号ごとに背景へ出す画面。部品は `video/slidekit.py`）、
   `meta.py`（概要欄・サムネイル・クレジット）を書き換える。`meta.py` の `REPO`・記事の URL・「これまでの回」は元のシリーズのものなので、自分のものにする
4. 下の「コマンド」で合成から動画まで通し、「公開する前に」の手順で読みを確かめる

シリーズ名「ローカル LLM で遊ぼう」は `video/make_thumbnail.py`・`video/translate_srt.py`・`video/review_en.py` に直書き。別のシリーズにするなら書き換える。
キャラの口調・呼び方は characters.md に従う。元のシリーズの続きでない動画なら、「新しい回を作る前に読むもの」の前回のフリは拾わなくてよい。

## 構成

- `episode.py` — 作る回を決める。環境変数 `EPISODE=ep11` で選び、なければ `ep` で始まるいちばん新しい回。番外編は `sp01` など（第N弾が付かない）
- `episodes/epNN/` — 1 回分
  - `build_script.py` → `script.tsv`（no / speaker / text）
  - `build_direction.py` → `direction.tsv`（演出・`yomi`・`sound`）と `screens.tsv`（章・画面）。これがある回は TSV を直接直さず、こちらを直して作り直す
  - `slides.py`（`SLIDES`、補足の `NOTES`）/ `meta.py`（概要欄の `description()` とサムネイルの `THUMBNAIL`）
    サムネイルは `"style": "bold"`（第11弾から。2026-12-11 に第1〜10弾・外伝・番外編もこの型に作り直して、Studio で差し替えた）。一覧の大きさ（320x180）で読めない小さい文字は入れない。主役（`"hero"`）の表情は `make_thumbnail.py --hero metan:exp_angry3 --out 〜` で見比べられる
  - `dict.tsv`（その回の読み）/ `subtitles_en.tsv`（英訳。手で直した訳はここに残る）/ `glossary_en.tsv`（その回の英訳の用語）
  - `notes.md`（経緯と「## 読みの確認」）/ `demo/`（撮影・検証の素材）/ `out/`（生成物。git 管理外）
- `voice/` — `synth.py`（合成 → `out/voice/`）、`check.py`（読みのカナ・文字起こしとの比較）、`dict_common.tsv`（シリーズ共通の読み）、
  `mecari.py`（Mecari の読みとアクセント。`synth.py` のアクセントと `reading_diff.py --mecari` で使う）
- `video/` — `render.py`（動画・字幕・概要欄）、`live2d_frames.py`（`.venv-live2d` で動く子プロセス）、`make_thumbnail.py`、
  `translate_srt.py` / `review_en.py`（英語字幕）、`publish_check.py`（公開前の確認）、`look_check.py`（任意）、
  `glossary_en.tsv`（シリーズ共通の英訳の用語）。`*_bench/` は測った記録（`notes.md`）
- `assets/` — 背景写真だけが git 管理。公式の絵・BGM・Live2D モデルは、それぞれの配布元から取ってきて置く（再配布できないため。README）

## コマンド

```sh
# 1 回分（EPISODE を付けなければいちばん新しい回）
python3 episodes/ep11/build_script.py && python3 episodes/ep11/build_direction.py
python3 voice/synth.py                     # 合成（wav がある行は飛ばす。--only 3,5 で行を指定、--force で全部）
python3 voice/check.py --kana              # 読み（カナ）を全行出す。「※合成し直し」が残っていないか
python3 voice/check.py                     # 文字起こしと比べる（ASR_URL のサーバーが要る）
python3 video/render.py                    # 動画・字幕・概要欄（--preview 30 / --still 64 / --srt / --description）
python3 video/make_thumbnail.py
python3 video/translate_srt.py             # 英訳（LLM_URL の llama-server）。--srt で TSV から SRT だけ
python3 video/review_en.py                 # 英訳の怪しい行を挙げさせる（agy）
python3 video/publish_check.py             # NG が残っていたら公開しない
sh video/check_captions.sh                 # 公開した全回の再生ページに、手で入れた字幕（日本語・英語）が出ているか
EPISODE=ep10 python3 video/render.py       # 前の回を作り直す
```

## 外部のサービス

| 使うところ | 既定 | 変え方 | ないとき |
| --- | --- | --- | --- |
| 合成（`synth.py`） | VOICEVOX ENGINE `http://localhost:50021` | `VOICEVOX_URL` | 必須 |
| アクセント（`synth.py`、第15弾から） | Mecari を `~/src/mecari` でビルドしたもの（README の「Mecari」） | `MECARI_BIN` / `MECARI_MODEL`、`ACCENT=voicevox` で使わない | VOICEVOX のアクセントのまま作る（注意が出る） |
| 第12弾の音声認識 6 台の声（`synth.py`） | Irodori-TTS v5 Small を uv で用意した `voice/asr_bench/out/Irodori-TTS/.venv/bin/python`（`voice/asr_bench/notes.md` の「Irodori」） | `IRODORI_PY` | 第12弾は必須 |
| 文字起こし（`check.py` の比較） | whisper-server 互換 `http://127.0.0.1:7860/inference`（制作者の音声入力 Haas） | `ASR_URL` | 省く。読みは `--kana` で確かめられる |
| 英訳（`translate_srt.py`） | llama-server `http://127.0.0.1:8080`、モデル `plamo-3-translate-0.8b` | `LLM_URL` / `TRANSLATE_MODEL` | 英語字幕を省く |
| 英訳の見直し（`review_en.py`） | `agy`（Antigravity の CLI）の `gemini-4-hydrogen-medium` | `REVIEW_MODEL` | エージェントが全行を見比べる |
| 隠れた文字探し（`look_check.py`、任意） | 検査専用 llama-server の Qwen3.5-4B | `LLM_URL` / `LOOK_MODEL` | 使わなくてよい |
| 映像のエンコード（`render.py`） | NVENC（NVIDIA） | `VCODEC=x264` | x264 にする |

## 作業上の決まり

- 声は VOICEVOX が基本。できるかぎり自然に、正確に読ませる（制作者、2026-12-24）。
  キャラとして立てたい役（第15弾の Luna など）も VOICEVOX から選ぶ。Irodori-TTS は、その回だけの「AI が演じる人間役」に限る（第12弾・第14弾）。
  英語の名前は日本語でふつうに通じる読みにする（Luna は「ルナ」、Opus は「オーパス」）
- 読みの直し：1 か所だけなら `yomi`（`build_direction.py` がある回はそちら）、その回で何度も出るなら `dict.tsv`、シリーズ共通なら `voice/dict_common.tsv`。
  VOICEVOX 本体のユーザー辞書は変えない。数字の読みはシリーズの決まりに合わせる（12B は「ジューニビー」、7B は「ナナビー」）
- アクセント（句の区切りと、どこで下がるか）は Mecari のもので合成する（第15弾から。VOICEVOX のままだと「のだ」を別の句に切り、英字のあとに息継ぎが入って聞くに耐えない、制作者 2026-12-15）。
  読みと無声化は VOICEVOX のまま。Mecari と読みが食い違う行は、その行だけ VOICEVOX のアクセントになる（第13弾で 97 行中 8 行）。
  どちらで作ったかはクエリの `accent` に残り、作り直すときは前と同じほうで作るので、公開済みの回を `--only` で直しても、その行だけアクセントが変わることはない。
  直したいアクセントがあれば、これまでどおり `kana` 列に書く。記録は `voice/kana_bench/notes.md` の「Mecari」
- 公開（動画そのものの「公開」ボタン）は制作者が押す
- 測ったこと・決めたこと・直したことは、その回の `notes.md` に日付付きで書く（制作者の判断なら「制作者」と書く）

## 新しい回を作る前に読むもの

このシリーズは回をまたいで話がつながっている（キャラの口調の変化、前回のフリ、締めの型）。
題材の検証だけでなく、シリーズの流れを把握してから台本を書くこと。

1. `characters.md`：キャラの設定と、次の回でやると決めたこと（「第N弾から〜」「第N弾は〜から入る」など）
2. 直前の回の `script.tsv`：口調、掛け合いの間、冒頭と締めの型。最後で次の回への予告やフリをしていないか
3. 直前の回の `meta.py`：概要欄の構成と、そこで約束・お詫びしていること
4. 直前の回の `direction.tsv`：react・motion などの演出の密度

書き終えたら、上で拾ったフリや決めごとを回収できているか、台本と見比べて確かめる。

## 合成したあと、公開する前に（読みの確認）

読み違いは、公開してから気づくことが多かった（第1弾の「Qwen 3」、第6弾の「5分の1」、第7弾の「章ごと」「読みたい度」）。
文字起こしは、同じ字の読み違いが見えない（「5分の1」を「ゴフンノイチ」と読んでも、書き取りは「5分の1」に戻る）。
制作者も字幕を見ながら何度も聞くうちに耳が慣れる。だから、読みは担当のエージェント（Claude でも Gemini でも）が字で確かめる。

1. `python3 voice/check.py --kana` で、合成した読み（カナ）を全行出し、1 行ずつ台本と見比べる。
   見るのは読みの間違いで、アクセントは見なくてよい。間違えやすいのは、
   - 数字と助数詞（5分の1 → ゴフン、1本・3升・一枚など）
   - 1 字の漢字で読みが何通りもあるもの（章 → アキラ、度 → タビ、方、生、行、上手、今日、一日など）
   - 人名・地名・古い言葉・専門用語（連濁するかどうかも：速記本、四斗樽など）
   続けて毎回 `python3 voice/check.py --llm nemetron-bolt` を `--only` なしで実行し、VOICEVOX の全行を調べる。
   辞書と合成の両方が「空のコマンド」を「ソラ」と読む場合もある。読みの違いと判定不能の候補を台本の文脈と照らし、誤検出は除く。
2. 直すときは、1 か所だけなら `direction.tsv` の `yomi` 列（`build_direction.py` で作る回は、そちらに書く）、その回で何度も出るなら `dict.tsv`、シリーズ共通なら `voice/dict_common.tsv`。
   直したら `voice/synth.py --only 行番号` で合成し直し、もう一度 `--kana` で「※合成し直し」が出ないことを確かめる。
   読みを直した行は `python3 voice/check.py --llm nemetron-bolt --only 行番号` でも再確認する。
3. `python3 voice/check.py` で文字起こしと比べる（音声入力で常駐している Haas に送る）。ずれの大きい行のうち、
   `--kana` の読みが正しいのに書き取りがずれている行は、聞き取りにくい言い方の候補として制作者に伝える。
4. 何行見て、何を直したか（直さなかったが迷ったものも）を、その回の `notes.md` に「## 読みの確認」の見出しで書く。
   `--llm` のモデル名、確認行数、読みの違いと判定不能の件数も記録する。実行できなかった場合は理由と未確認の範囲を書く。
   この見出しがないと、`video/render.py` で公開用の動画を作るときに注意が出る。
5. `python3 video/translate_srt.py` で英語字幕を作る（ブラウザ翻訳と共用の PLaMo 3 Translate 0.8B）。訳はその回の `subtitles_en.tsv` に入るので、
   続けて `python3 video/review_en.py` で、agy の gemini-4-hydrogen-medium に見直させる（1〜2 分）。全行は読まずに、挙がった行だけを日本語と見比べ、
   採る直しを `subtitles_en.tsv` に書いて、`translate_srt.py --srt` で SRT を作り直す（Opus に全行を読ませるのはもったいない、制作者 2026-12-06）。
   ep10 では、意味の間違い 7 行のうち 6 行を拾い、外れは 12 行中 1 行だった。見逃しやすいのは「水が止まらない」のような言い回しの取り違え。
   `TRANSLATE_MODEL=Hy-MT3-7B` で別の訳も試せる。Hy-MT3 は、話し手と動作の主語を取り違えやすい（AI がやったことを「I」、モデルがやる問題を「I'll fix」にする）。日本語が変わっていない行は訳し直さないので、直した訳は残る。
   シリーズ共通の用語（キャラの名前など）は `video/glossary_en.tsv`、その回だけのものはその回の `glossary_en.tsv` に書く。
6. `python3 video/publish_check.py` で、動画・音量・字幕・英語字幕・概要欄（「これまでの回」の URL）・サムネイル・読みの確認・合成し直しがそろっているかを確かめる。NG が残っていたら公開しない。
7. 最後に、制作者が画面を見ずに音だけで通して聞く。エージェントはここまで済んだことを伝えて、頼む。

手元の LLM（gemma-4-12B など）だけで読みを確かめる案は、測ったうえで見送った（2026-11-30、`voice/kana_bench/notes.md`）。
英字の読み違いはよく見つけるが、いちばん大事な漢字の読み違い（訳、行、一枚上、面の皮など）を見逃す。読みの確認は Claude か Gemini がやる。

## 動画の音量

`video/render.py` は、合成した声（`all.wav`）だけを先に −14 LUFS（トゥルーピーク −1.5 dBFS 以下）にそろえてから、BGM を重ねる（Issue #1）。
YouTube は大きい動画を下げるが、小さい動画は上げない。第1〜10弾は −21 LUFS 前後のまま公開してしまい、ほかの動画より小さく聞こえていた。

- 声と BGM を混ぜたあとで全体を持ち上げる方式は、やめた。声の息継ぎで浮く BGM まで大きくなって、右に振った声が一瞬左に寄って、ガサついて聞こえたため（2026-12-06、制作者が ep10 の行 89 で聞き比べて決めた）。
- 書き出したあとの値は、最後に表示される。目標から外れたら、エラーで止まる。その動画は公開しない。
- ffmpeg を直接たたくなど `render.py` を通さずに作った動画は、`python3 video/render.py --loudnorm` でそろえてから公開する（こちらは BGM ごと持ち上げる）。
- 測り直すときは `ffmpeg -i video.mp4 -vn -af ebur128=peak=true -f null -` の Summary を見る。

## 見た目の確認（必須ではない）

`python3 video/look_check.py` で、キャラに隠れて読めないスライドの文字を手元の Qwen3.5-4B に探させられる（第10弾の 92 コマで約 3 分、静止画の生成を除く）。常駐モデルは降ろさない。
多少隠れても声で説明しているので問題ない、というのが制作者の考え（2026-12-06）。公開の条件にはしない。
グラフの項目名や表のように、隠れると意味が分からなくなる画面が多い回に使う。結果は `out/video/look.tsv` に記録する。
測った記録は `video/look_bench/notes.md`。

## YouTube Studio への入力（Claude in Chrome）

概要欄と英語字幕は、制作者の了承を得て Claude in Chrome で入れられる（2026-12-06、ep10 で試した）。公開ボタン（動画そのものの公開）は制作者が押す。

- 概要欄：`studio.youtube.com/video/<ID>/edit` の 2 つ目の `#textbox[contenteditable]` を全選択し、`description.txt` の中身を ClipboardEvent の paste で貼る。
  `innerText` が `description.txt` と同じになったか（末尾の改行 1 つは差がない）を確かめてから「保存」。読み直して URL が入ったかも見る。
- 英語字幕：`/video/<ID>/translations` → 英語の行 → 「手動字幕起こし」の「追加」 → ⋮ → 「ファイルをアップロード」 → 「タイムコードあり」。
  「続行」を押すと OS のファイル選択が開いて操作できなくなるので、押さずに、ダイアログの中のファイル入力欄へ `subtitles.en.srt` を直接渡す。読み込まれたら「公開」。
- YouTube は英語の吹き替え音声（オートダビング）・自動翻訳の字幕・タイトルと説明の英訳を勝手に作って公開する。説明の英訳は、日本語の概要欄を直しても古いまま残る。
  吹き替えは「英語 (アメリカ合衆国)」の行に入る。下書きのうちに英語字幕を入れた回（第12弾から）は、こちらの字幕が「英語」の別の行になって、チャンネルの言語の数が 3 になる（第11弾は公開後に「英語 (アメリカ合衆国)」の行へ入れたので 2）。
  視聴者に見える英語字幕はどちらも、手で入れた 1 本と「英語 (自動生成)」だけで、実害はない（2026-12-13 に第11弾・第14弾の再生ページで確かめた）。
- 公開済みの回の概要欄を直すときは、丸ごと貼り替えずに、公開中の `innerText` の該当行だけを置き換えて貼る（制作者が手で直した部分を消さないため）。
  置き換える元の文字列が 1 か所だけかを確かめ、貼ったあと `innerText` が狙いどおりかを見てから保存する。
- 新しい回を公開したら、その回の URL を次の回の `meta.py` の「これまでの回」に足す（公開日の順。外伝・番外編も入れる）。
  `EPISODES.md`（回の一覧の記録。README から移した）にも、動画・記事・作ったツールの URL と `episodes/epNN/` を足す。
  公開済みの回の一覧に抜けがないかは、各回の公開ページ（`https://www.youtube.com/watch?v=<ID>`）を curl で取り、`shortDescription` の「これまでの回」を見れば分かる。
  各回の ID と公開日は Studio の「コンテンツ」に並んでいる（2026-12-06 に第4〜9弾・外伝・番外編の抜けをこの方法で直した）。
- 新しい回の動画のアップロード（動画・タイトル・概要欄・サムネイル・字幕）も Claude in Chrome で進め、公開設定の「公開」を押す手前で止めて制作者に渡す。第12弾（2026-12-11）で試した。
  動画本体は Claude in Chrome の file_upload の上限（1 回 10MB）を超えるので、制作者が「作成」→「動画をアップロード」で選び、詳細の画面からエージェントが入れる。
  タイトルと概要欄は `ytcp-uploads-dialog #textbox[contenteditable]` の 1 つ目・2 つ目に ClipboardEvent の paste で入れる（概要欄は末尾に改行が 1 つ増えるだけで、ほかは同じになる）。
  サムネイルの A/B テストは「サムネイル」の「A/B テスト」で 3 枠に file_upload →「テストを設定」。日本語字幕は「動画の要素」の「字幕」から（言語は動画の言語の日本語）、
  英語字幕は別のタブで `/video/<ID>/translations` から上と同じ手順で入れる（下書きのうちでも入る）。
- 字幕はファイルを入れただけだと下書きのまま。字幕の編集画面の「公開」まで押す。動画を公開したあと `sh video/check_captions.sh` で、再生ページに `.ja`（と `.en` か `.en-US`）が出ているかを見る。
  第1〜6弾・第11弾は日本語字幕を入れ忘れていて、2026-12-13 にこのスクリプトで見つけて入れた（各回の `out/video/subtitles.srt`。終わりの時刻が公開中の動画の長さと合うのを確かめてから）。

## 落とし穴

- `EPISODE` を付け忘れると、いちばん新しい回を作り直してしまう。前の回を触るときは必ず付ける
- `out/` は git 管理外。作り直せないものが混ざる回がある（ep11 の 62 行目の `out/dub/dub_92_quiet.wav` は YouTube の吹き替えを録ったもの）
- `direction.tsv` / `screens.tsv` / `script.tsv` を直接直しても、`build_*.py` を流すと上書きされる
- `render.py` の Live2D は OpenGL で描くので、デスクトップのセッションの中で動かす（見えないウィンドウを作る）。`render.py` 自体はシステムの Python
- Hy-MT3 は、ずんだもんのわざと崩した英語（「エヴェリョオネ」など）を正しい英語に戻して、ネタを消すことがある
