# 音声認識ガチバトル・地獄耳はどいつだ（第12弾の題材、2026-12-11〜）

これまでの回で合成した声（台本が正解）を、手元の音声認識モデルに全部書き取らせて、点数をつける。
題材は制作者が決めた（2026-12-11）。台本・演出はまだ。回のフォルダ（`episodes/ep12/`）は、台本に入るときに作る
（先に作ると、`EPISODE` を付けないコマンドが ep12 を向いてしまうため）。

## 出場する 6 体（制作者が決めた、2026-12-11）

| 枠 | モデル | パラメータ | 使うファイル | ライセンス | 動かし方 |
| --- | --- | --- | --- | --- | --- |
| ホーム | Haas-ja-v1.0（Third Intelligence。GGUF は `sakasegawa/Haas-ja-v1.0-GGUF`） | 未確認（f16 1.23GB から約 0.6B） | q8_0 0.66GB（f16 1.23GB） | Apache-2.0 | speech.cpp 0.11.0（`speech asr haas-ja-v1.0`）。制作者の音声入力で常駐しているもの |
| 刺客 | Kanaria v1.0（`Parakeet-Inc/kanaria`） | 0.26B（RNN-T、ReazonSpeech k2-v2 を追加学習） | encoder.q8.onnx 0.26GB（FP32 1.03GB）＋decoder・joiner 0.02GB | Apache-2.0 | sherpa-onnx（配布元の `examples/v1_0/python/recognize.py`） |
| 新顔 | Cohere Transcribe 2.0 Nano（`CohereLabs/cohere-transcribe-2.0-nano`） | 0.45B | model.safetensors 0.91GB | Apache-2.0 | transformers（2026-12-07 公開。14 言語、ja を含む） |
| 前チャンピオン | Whisper large-v3（`ggerganov/whisper.cpp` の `ggml-large-v3.bin`） | 1.54B | 3.10GB（q5_0 1.08GB） | Apache-2.0 | whisper.cpp 1.9.5（`whisper-cli`、第2弾と同じ） |
| 速さの鬼 | NVIDIA Parakeet TDT-CTC 0.6B ja | 0.6B | q8_0 0.66GB（f16 1.24GB） | CC-BY-4.0 | speech.cpp（`parakeet-tdt_ctc-0.6b-ja`） |
| 新顔 | Qwen3-ASR 1.7B | 1.7B | q8_0 2.18GB | Apache-2.0 | speech.cpp（`qwen3-asr-1.7b`） |

ファイルの大きさは Hugging Face と `speech models` の表示（2026-12-11）。量子化をどれにするかは、測る前に決める（下の「決めること」）。
候補から外したもの：whisper-large-v3-turbo、kotoba-whisper-v2.2、Cohere Transcribe 03-2026、ReazonSpeech k2-v2。

モデルカードの値（作った側の数字）：Kanaria は asr-ja-bench 5 セットの加重平均 CER（strict）で 6.19、Haas-ja-v1.0 6.12、Parakeet ja 7.23、ReazonSpeech k2-v2 7.99。
ネットの比較記事（HEROZ 2026-08-18、Neosophie 2026-04-30、Classmethod 2026-09-01）は、データも CER の数え方も違うので、動画で並べるときは出典ごとに分ける。

## 問題

- これまでの全回（ep01〜ep11・sp01・sp02）の、声を合成した行。お囃子と歌の行、ep11 の 62 行目（YouTube の吹き替えを録った音）は飛ばす。
  1,541 行、131.7 分（`refs.tsv`）。
- 正解は `script.tsv` の台本の字。それとは別に、合成したときに保存した読み（`out/voice/NNN_*.json` の kana）も正解として持つ。
- 合成し直したのは ep01〜05・07・08・10・11・sp02（2026-12-11、いまの辞書で）。公開した動画の声とは、辞書を直した行で少し違うことがある。
- VOICEVOX の声は雑音がなく、はっきりしている。差が付くのは、英字のモデル名・専門用語・短い相づち・ずんだもんの崩した言い方のはず。

## 集める結果

モデルごと：
- 大きさ：パラメータ数、使ったファイルの大きさ（GB、量子化）
- 速さ：読み込みの時間、全行の書き取りの時間、RTF（書き取りの時間 ÷ 音声の長さ）。GPU と、CPU だけ（ノート PC でも使えるか）の 2 通り
- メモリ：VRAM の最大（測る前との差、`nvidia-smi` を 0.2 秒ごと）、RAM の最大（子プロセスの最大 RSS）

精度：
- CER（台本の字と比べる。NFKC・句読点と記号を除く・カタカナをひらがなに、は `check.py` の `normalize` と同じ）
- カナ CER（書き取った字を VOICEVOX でカナにして、合成した読みと比べる）。「Qwen」と「クウェン」、「5分」と「五分」のような書き方の違いを数えない
- 完全一致した行の割合

部門別（動画のネタ用）：
- キャラ別（めたん・ずんだもん・つむぎ）
- 英字を含む行（モデル名・専門用語）
- 短い行（相づち・「え？」など）
- 事故：何も返さない、同じ言葉をくり返す・作り話（台本の 2 倍より長い）、「(音楽)」のような注記
- 珍回答：ずれの大きい行（「クエン酸」「根本ロンスリーナノ」の類）

## 辞書（用語集）あり・なし（制作者の指摘、2026-12-11）

これまで、どのモデルにも言語（ja）しか渡していなかった（`voice/check.py` も同じ）。用語集を渡せるかは、モデルで違う。

| モデル | 用語集を渡す口 |
| --- | --- |
| Whisper（whisper.cpp） | `--prompt`（最初のプロンプト。n_text_ctx の半分まで） |
| Qwen3-ASR（speech.cpp） | `prompt`（`speech info` で「steers」） |
| Haas・Parakeet（speech.cpp） | なし（オプションは `language` だけで、それも「checked, not used」） |
| Kanaria | 配布元の手順にはない |
| Transcribe 2 Nano | なし（カスタム語彙は非対応と公表） |

用語集は新しく作らず、シリーズの読みの辞書（`voice/dict_common.tsv`＋その回の `dict.tsv`、約 330 語）の表記の列を使う。条件は 3 つ：

1. 辞書なし
2. 後処理の辞書（6 体全部）：書き取りの中に辞書の読み（カタカナかひらがな）があれば表記に戻す。IME のユーザー辞書のようなもの。採点のときに計算する
3. プロンプトで渡す（Whisper・Qwen3-ASR）：その回の用語集の表記を「、」でつないで渡す。回ごとに分けて書き取る

用語集は台本から作ったので、答えに近いヒントになる。動画では「その回の用語集を渡した場合」と言う。

## 6 体のキャラ（案、2026-12-11）

誤字の癖から 6 体それぞれにキャラを作り、その誤字をしゃべらせる。声は Irodori-TTS v5 Small（`Aratako/Irodori-TTS-v5-Small`、MIT、約 1.19B）の
ボイスデザイン（声を文章で説明する）で 6 体ぶん作る（制作者が決めた、2026-12-11）。VOICEVOX の既存のキャラを借りないため、手元で声まで作るため。
Irodori の条件：実在の人の声のクローン・なりすましをしない。生成した音には電子透かしが入る。

- Qwen3-ASR を実在の芸人（ゼンジー北京）に寄せる案は見送りを勧めた：実在の人のなりすましに近い（Irodori の条件にも当たる）、
  中国のモデルにカタコトの日本語を当てると国籍のステレオタイプになる。代わりにデータの癖（屋台、物騒→地蔵、仏像）から「お寺育ちの小坊主」にした（制作者、2026-12-11。「少々毒があってもおもろい」ので、毒は口の悪さやセリフで出す）
- オチ案：Irodori でしゃべらせた誤字を、6 体にもう一度書き取らせる

## 決めること

- 量子化：speech.cpp のモデルは既定の q8_0 にそろえる案。Whisper は f16（3.10GB）か q5_0、Kanaria は q8 か FP32、Nano は bf16 のまま
- ランタイムがモデルごとに違う（speech.cpp は Vulkan、whisper.cpp、sherpa-onnx、transformers）。「そのモデルをふつうに動かしたときの値」として比べる
- 計測の PC：この PC は RTX 3060（12GB）＋ Ryzen 7 3700X。第8弾の記録の PC（RTX 4070）とは違う
- 測るときは、llama-server（`llama.cpp.service`）と Haas の常駐（`voice-input-asr.service`）が VRAM を使っている。下ろすかどうか

## ラリー（制作者の案、2026-12-11）

本番は、ラリー形式で決まった順にステージを走らせ、総合順位で優勝を決める（制作者）。ステージごとに結果・短評・ステージ優勝インタビュー。
処理の速さはスペシャルステージ（制作者）。最初にエントリー紹介（制作者）。組み立ては `rally.md`、数字は `rally.py`（`out/rally.json`）。

- ステージ（並びはこの順）：SSS1 GPU の速さ → SS1〜3 めたん・ずんだもん・つむぎの行 → SS4 5 字以下の行 → SS5 英字の行 → SS6 用語 →
  SSS2 CPU の速さ → SS7 一字一句 → SS8 地獄耳（耳点） → SS9 辞書持ち込み（後処理の辞書かプロンプトのよいほう）。
  めたん・ずんだもん・つむぎの 3 つで全行になるので、全行の字幕の誤り率は別のステージにしない（二重に数えない）
- 最初はポイント制（10-8-6-4-2-1）にしたが、制作者の指摘でタイム制に変えた（2026-12-11）。「ふつうのステージはあまり差がつかず、SS で一気に詰めたり逆転したりするのがラリーの見どころ」。
  順位でポイントを配ると、967 字対 969 字の 2 字差にも 2 ポイントの差が付き、小さな差が大きく効いてしまう
- タイム制：ステージのタイム = 基準タイム ×（1 + 損）。損は、誤り率ならそのまま、数（用語・一字一句）は取りこぼした割合、SSS は RTF。
  ふつうのステージの基準は 5 分、SSS は 30 秒（本物のスーパー SS がふつうのステージの 1/10 ほどなのに合わせた。結果を見て決めた値ではない）。合計タイムの少ない順
- SSS の基準タイムで優勝が変わる：7 秒未満なら Whisper、7〜46 秒なら Nano、47 秒以上なら Haas（ふつうのステージは 5 分のまま）
- SS5・SS7 は Nano と Whisper が字数まで同じで同タイム
- SSS の基準 30 秒で進める（制作者が了承、2026-12-11）。呼び名は SS（ふつうのステージ）と SSS（速さ）のまま
- CPU の速さは、点数を競わない本番前のシェイクダウンにした（制作者、2026-12-11）。声の長さより遅い Whisper（3.6 時間）は時間切れのリタイア扱い。
  辞書持ち込みの SS9 は、用語集をプロンプトで受け取れるのが Whisper と Qwen だけなので、走ったあとでキャンセルにした（制作者、2026-12-11）
- SS9 は後処理の辞書だけに限れば 6 体とも同じ条件で走れる（Whisper 7.95%、Nano 8.02%、Haas 8.09%。総合は変わらない）が、
  差がほとんどつかないので、キャンセルのままにした（制作者、2026-12-11）。SS6 は辞書なしで 6 体とも同じ条件なので、そのまま
- インタビューの聞き手（rally.md の Q）はめたん（制作者、2026-12-11）
- エントリー紹介で、各車の書き取りの癖（ネタ元）を、台本と書き取りを並べて見せる（制作者、2026-12-11）。「野田さん」のように、インタビューのネタは元を見せないと通じないため。rally.md の「クセ（ネタ元）」の表
- VRAM の使用量のステージ SSS2 を足した（制作者、2026-12-11）。Day 3 の頭に置く。損は使った VRAM ÷ 12GB（RTX 3060）、基準は SSS と同じ 30 秒。Kanaria は CPU なので 0
- この 3 つを入れた結果：Nano、Whisper +6.02 秒、Haas +25.06 秒、Qwen +109.73 秒、Parakeet +143.52 秒、Kanaria +173.55 秒。
  VRAM のステージがないと Whisper が 0.36 秒差で勝っていた。SSS の基準が 7 秒未満なら Whisper、それより長ければ Nano
- ステージが多いので、インタビューは全ステージではやらない（制作者、2026-12-11）。3 日（Day 1：SSS1〜SS3、Day 2：SS4〜SS6、Day 3：SSS2〜SS9）に分け、
  Day 1・Day 2 の終わりの首位（Haas・Whisper）、SSS2 の大逆転（Kanaria と、落ちた Whisper）、SS8 地獄耳（Nano）、総合表彰で拾う
- SSS のタイムは json の rtf（4 桁に丸めてある）ではなく、total_sec・load_sec・audio_sec から計算し直す。それでも SSS1 の Haas（45.5 秒）と Parakeet（44.7 秒）は 1/100 秒まで同タイム
- Kanaria は GPU で動かないので、SSS1 も CPU のタイムで走る。SSS2 の CPU のタイムは先頭 200 行の RTF から（Kanaria だけ全行）
- ポイント制での結果（やめた）：Nano 84、Whisper 80、Haas 72、Kanaria 38、Parakeet 38、Qwen 35
- タイム制（SSS 30 秒、CPU も SSS2 として総合に入れていたとき）の結果：Nano、Haas +9.76 秒、Whisper +26.68 秒、Qwen +107.10 秒、Parakeet +139.91 秒、Kanaria +172.39 秒
- `asr_bench.py score` が行ごとの点を `out/<結果>.lines.tsv` に書くようにした（score.tsv は変わらないことを確かめた）

## Irodori（6 体の声、2026-12-11）

- 置き場所：`voice/asr_bench/out/Irodori-TTS`（GitHub の Aratako/Irodori-TTS、671c62b）。環境は上流の手順どおり `uv sync --extra cu128`（Python 3.12、torch 2.10.0+cu128）。
  最初は uv がなくて pip で作りかけたが、制作者が uv を入れたので作り直した
- torchcodec 0.10 がこの PC の FFmpeg 9 に対応しておらず読み込めない。Irodori は音声の読み書きを soundfile に切り替えるので、そのまま動く
- VOICEVOX ENGINE が GPU を 5GB 使っているので、fp32 だと VRAM が足りなかった（CUDA out of memory）。`--model-precision bf16` で動く（1 本 2 秒ほど）
- `irodori_voices.py audition`：rally.md の「紹介のひとこと」を、characters.md の Voice caption・Style caption で、seed 1〜4 の 4 候補ずつ作った（`out/irodori/audition/`）。
  Haas（ポート 8082）に書き取らせると、24 本ともセリフどおりで、タグは読み上げていない。Kanaria の「二百九十メガ」は「290m」と書き取られた
- 声の候補は制作者が聞いて選ぶ。実在の人に似ていないかも、ここで確かめる
- 制作者が選んだ seed（2026-12-11）：Haas 2、Nano 4、Whisper 2、Parakeet 3、Qwen 1。
  Kanaria は seed 2 を選んだが「男声に聞こえる」。声の高さ（自己相関でざっと測った中央値）は 4 候補とも 137〜173Hz で、Voice caption が文になっておらず、
  高さも mid だった。characters.md の Kanaria の Voice caption を、女性で少し高め（mid-high）と書いた文に直して 6 候補を作り直した（240〜289Hz）。
  制作者「低い声でも女性の声ならいい」ので、低めでもはっきり女性（alto）の案も 6 候補作った（`kanaria_low_seed*`、124〜186Hz）。どちらにするかは制作者が聞いて決める
- Kanaria は高め版の seed 4 に決めた（制作者、2026-12-11）。characters.md の Voice caption（mid-high の文）のまま
- `irodori_voices.py lines`：選んだ候補を参照音声（ref_wav）にして、rally.md のキャラのセリフ 28 行を作った（`out/irodori/lines/`、3 分）。めたんの Q は VOICEVOX なので作らない。
  Haas の書き取りで同音の違い（試走→思想、二字→二次、用語集→擁護集）のほかに怪しいのは、22 行目の VRAM（「vr」）、24 行目の「広い」（「白い」）、25 行目の「三位」（「サイン」）。制作者が聞いて確かめる
- Whisper が「ねっとりしすぎ」（制作者）。Style caption の「ささやくように甘く」と、ほぼ全部のセリフに付けた `<slow>`・`<whisper>`・`[long breathy sigh]` が重なっていた。
  聞き比べ（`out/irodori/whisper_*.wav`）：今／A Style caption だけ軽く／B A に加えてタグを全部外す・弱める／C A に加えてタグを 1 セリフ 1 つまでに絞る（rally.md を C に書き換えた）。
  9 行の長さは 70.3 → 63.9 / 50.4 / 49.3 秒。C は 24 行目の「広い楽屋」も書き取りで「広い」になった（前は「白い」）
- C に決めた（制作者「過剰な効果は逆効果」、2026-12-11）。characters.md の Whisper の Style caption を軽いほうに直した。
  ほかの 5 体も、rally.md のセリフのタグを 1 つまでに絞った（14 行。Style caption で足りる [cheerful]・[deadpan] などを外し、オチの [laughing]・[pause] を残す）。
  28 行を作り直して 149.1 秒。書き取りでまだ怪しいのは 22 行目の VRAM（「vr」）と 25 行目の「三位」（「サイン」）。characters.md の誤字ゼリフ・言い訳のタグはまだ絞っていない
- 決めた声の参照音声は、候補（`out/irodori/audition/<key>_seedN.wav`、git 管理外）を FLAC にして `voice/asr_bench/voices/<key>.flac` に置いた（git 管理、6 本で 1.1MB）。
  `irodori_voices.py` の `lines`・`batch` はここを読むので、別の PC でも同じ声になる（2026-12-11、家でも続けるため）
- 2026-12-11：`batch` が一度だけ `CUBLAS_STATUS_NOT_SUPPORTED`（bf16 の行列積）で落ちた。同じものを流し直すと通った。GPU をほかのプロセス（音声入力など）と取り合ったときの一時的なものとみている
- ポート 8082 の Haas は OpenAI 互換（`/v1/audio/transcriptions`、model は「Haas-ja-v1.0」か省く）。whisper-server 互換の `/inference` はない

## 動かし方

```sh
python3 voice/asr_bench.py refs                   # 全回の合成した行を集める（先に各回を EPISODE=epNN python3 voice/synth.py）
python3 voice/asr_bench.py run haas               # haas / parakeet / qwen3asr / kanaria / nano / whisper
python3 voice/asr_bench.py run whisper --prompt   # 用語集をプロンプトで渡す（whisper・qwen3asr）
python3 voice/asr_bench.py run haas --device cpu --limit 200   # CPU だけの速さ（先頭 200 行）
python3 voice/asr_bench.py score                  # → score.tsv。ずれの大きい行は out/<結果>.worst.txt、行ごとの点は out/<結果>.lines.tsv
python3 voice/asr_bench/rally.py                  # ラリーの各ステージと総合順位 → out/rally.json（rally.md の数字）
python3 voice/asr_bench/dashboard_data.py         # まとめページのデータ → out/dash_*.json
```

- 環境：Kanaria と Transcribe 2 Nano は `.venv-asr`（Python 3.14、torch 2.15.0+cu132、transformers 5.28.0.dev0（Nano のため GitHub の main）、
  onnxruntime 1.24.4、kaldi-native-fbank 1.23.0、soundfile 0.13.1）。作り方：`python3 -m venv .venv-asr` →
  `.venv-asr/bin/pip install huggingface_hub kaldi-native-fbank==1.23.0 onnxruntime==1.24.4 soundfile==0.13.1 torch "transformers[torch,audio] @ git+https://github.com/huggingface/transformers"`
- モデルのファイルは `voice/asr_bench/out/models/`（Kanaria は `hf download Parakeet-Inc/kanaria --revision v1.0 --local-dir voice/asr_bench/out/models/kanaria onnx/v1_0/…`、
  Whisper は `ggml-large-v3.bin`）。speech.cpp のモデルは初回に `~/.cache/speech.cpp/models/` へ落ちてくる。Nano は Hugging Face のキャッシュ
- Kanaria のワーカー（`run_kanaria.py`）は配布元の `recognize.py` と同じ手順で、モデルを 1 回だけ読み込むようにしたもの。sha256 は `model.json` と一致
- 読み込みの時間は、短い 1 行だけを書き取らせた 2 回目の時間（1 回目は Vulkan のシェーダー作りで Haas が 12 秒かかった）
- VRAM は GPU 全体の使用量の増分なので、ほかのプロセス（VOICEVOX・llama-server）の揺れも入る。Kanaria（CPU）で 48MiB 出たのは、その揺れ

## 記録

- 2026-12-11：試しに先頭 30 行。Whisper は「大規模言語モデル」を「大規模ゲームモデル」と書き取った。用語集を渡すと「チャットGPT」→「ChatGPT」になった。
  Qwen3-ASR は 1 度だけ「NVVM compilation failed: 3」で落ちた（初回のシェーダー作り）。流し直すと通る

- 2026-12-11：出場の 6 体を決めた（制作者）。Haas の常駐の中身は speech.cpp の `haas-ja-v1.0`（systemd のユーザーサービス `voice-input-asr.service`、ポート 8082）。
  `voice/check.py` の既定の `ASR_URL`（`http://127.0.0.1:7860/inference`）は、この PC では誰も待ち受けていない。この PC で `check.py` を使うときは `ASR_URL=http://127.0.0.1:8082/v1/audio/transcriptions`
- 2026-12-11：全 1,541 行を流した（GPU は 6 体＋用語集あり 2 本、CPU は先頭 200 行・20.5 分で速さだけ）。結果は `score.tsv`、各モデルの時間とメモリは `<結果>.json`。
- 採点の穴を 3 つ直した（2026-12-11）。書き取りをカナにするとき、(1) 英字の大文字・小文字を台本と用語集にそろえる（Haas は「gpu」「llm」と小文字で書き、
  VOICEVOX が「グウ」「ルム」と読んで耳点で損をしていた。89 行）、(2) その行の読みの指定（`direction.tsv` の `yomi`）も通す、
  (3) 字が台本とまったく同じ行は、カナのずれを数えない（訳→ヤク／ワケ、他→タ／ホカのような VOICEVOX の読みの揺れ）。Haas の耳点が 4.70% → 2.49% になった
- Qwen3-ASR に用語集をプロンプトで渡すと、ep04 の 45 行で用語集を丸ごと読み上げた（「まずは TranslateGemma、0.8B、Hy-MT2、Local LLM Translator、PLaMo…」）。事故として数える

## 結果（2026-12-11、RTX 3060 12GB・Ryzen 7 3700X）

字幕点＝字の CER（`check.py` の正規化のあと）、耳点＝カナ CER。用語＝台本に出てくる用語集の語（885 回）を書けた数。RTF は読み込みを除く。VRAM は GPU 全体の増分。

| モデル | 耳点 | 字幕点 | ＋後処理辞書 | ＋プロンプト | 完全一致 | 用語 | 読み込み | RTF（GPU） | RTF（CPU） | VRAM | RAM |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Whisper large-v3 | 1.78% | 12.12% | 7.95% | 6.43%（耳点 1.60%、用語 792） | 624 | 342 | 1.30 秒 | 0.0948 | 1.66 | 4,150MiB | 782MiB |
| Transcribe 2 Nano | 1.78% | 12.08% | 8.02% | — | 624 | 335 | 8.48 秒 | 0.0365 | 0.60 | 1,536MiB | 2,683MiB |
| Haas-ja-v1.0 | 2.49% | 12.14% | 8.09% | — | 611 | 312 | 0.37 秒 | 0.0057 | 0.055 | 1,165MiB | 384MiB |
| Qwen3-ASR 1.7B | 2.67% | 15.59% | 11.42% | 10.51%（耳点 2.85%、用語 688、事故 1） | 481 | 266 | 1.01 秒 | 0.0366 | 0.40 | 3,144MiB | 499MiB |
| Kanaria v1.0 | 3.14% | 18.02% | 12.15% | — | 467 | 142 | 0.67 秒 | — | 0.025 | — | 515MiB |
| Parakeet ja | 3.78% | 16.02% | 12.01% | — | 451 | 242 | 0.36 秒 | 0.0056 | 0.053 | 1,174MiB | 363MiB |

- 耳点は差が小さい（1.6〜3.8%）。VOICEVOX の声ははっきりしているので、どれもほぼ聞けている。字幕点の差は、ほとんどが書き方（漢数字、ひらがな、英字の書き方）
- Kanaria の字幕点が悪いのは、数字を漢数字で書くため（237/327 行）。Parakeet はひらがなで書くため。耳点ではそれほど悪くない
- CPU だけなら Kanaria（0.025）・Parakeet・Haas（約 0.05）が実用。Whisper large-v3 は 1.66 で、実時間より遅い
- CPU の計測でも VRAM が増えたもの（Nano 979MiB、Whisper 893MiB）は、CUDA の初期化かほかのプロセスの揺れ。CPU の行の VRAM は見ない
- 2026-12-11：結果を artifact（Data タイプ）にまとめた：https://claude.ai/artifact/HeJFuBDZBiqTWn6JpYjUs2 。
  載せたデータは `voice/asr_bench/dashboard_data.py` で作る（`out/dash_*.json`）。ページの HTML の元は `out/dash_index.html`
