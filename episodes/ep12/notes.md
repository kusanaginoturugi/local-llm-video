# 第12弾：音声認識ガチバトル・地獄耳はどいつだ

計測・ラリーの決め方・声は `voice/asr_bench/notes.md`、ステージの数字とモデルのセリフは `voice/asr_bench/rally.md`。

## 台本（2026-12-11、案）

- `build_script.py` に 147 行・9 章で書いた。モデルのセリフ 28 行は rally.md と同じ文（タグ付き）で、`irodori.tsv` に出す。script.tsv の字幕はタグを外す
- 第11弾の締め（ずんだもんの英語の声が知らない人＝ないがしろ）を受けて「今回は声そのものが主役」から入り、締めは「ないがしろにされなかった」→ つむぎ「野田さんって呼ばれてたけどね」
- エントリー紹介で各車の癖（台本 → 書き取り）を見せる（制作者、2026-12-11）。ネタ元の行の話し手：のだ→野田・四十四万…・おめえ返上・大規模ゲームモデル・だまサーバーはずんだもん、地蔵・仏像はつむぎ
- インタビューの Q はめたんで、敬語にする。つむぎ「なんで敬語なの」→「インタビューだから」
- 第11弾の 84 行より長いが、盛りだくさんなのでこのまま（制作者、2026-12-11。これまでの長さに理由があったわけではない）
- 制作者の音声入力を Haas から Nano に替えるかは検討中（制作者、2026-12-11）。Nano に寄っている理由は Irodori で作ったキャラの声が気に入ったからで、書き取りの質はあまり気にしていない。どれを使うかはバランスを見て決める。締めの「制作者の音声入力は、どうすんの？」はこれに合わせて直す
- まだやっていないこと：`voice/synth.py` の SPEAKERS に 6 台がない（Irodori で作った wav を使う仕組みが要る）。build_direction.py・slides.py・meta.py もまだ

## 演出とスライド（2026-12-11、案）

- 締めを「音声入力を Nano に替えるか検討中、理由はキャラの声」に直した（制作者「くだらん理由で選ぶのも示唆に富んでいて良い。どれもすごいんだから」）。153 行
- `slides.py`：ステージの結果の表は `voice/asr_bench/rally.md` の表を読む（数字を二重に書かない）。インタビューは吹き出し（chat）で 1 行ずつ増やす
- 表と吹き出しの名前の欄は絵文字を描けない（豆腐になる）ので、絵文字は吹き出しの本文の頭にだけ付けた。「≒」も豆腐になるので「約」にした
- `build_direction.py`：めたんの Q の行は pose_microphone。6 台の行（Irodori）には react を付けない
- render.py は meta.py がないと動かないので、スライドの見た目は meta を仮に差し替えて draw_slide だけで確かめた（12・16・17・41・53・63・66・69・88・89・101・121・131・135・139 行）

## 読みの確認

（合成前の下見、2026-12-11）VOICEVOX の行 125 行の読み（カナ）を全行見た。合成したあと、`check.py --kana` でもう一度見る。
- `dict.tsv` に Haas=ハース（「優勝は Haas」「Parakeet と Haas」でエイチアースになる）、Day=デイ（デーになる）
- `yomi`：「行」がくだりになる 63・71・97・99・120 行を、ぎょうに。96 行「高すぎ」がこうすぎ → たかすぎ。62 行「あーしの声」がのごえ → のこえ
- 直さなかった：26 行の「汚名返上」と「おめえ返上」は、どちらもオメエヘンジョオ（汚名＝おめい）。音では同じに聞こえるので、違いはスライドの字で見せる

（合成したあと、2026-12-11）`check.py --kana` で VOICEVOX の 125 行を台本と見比べた。Irodori の 28 行（6 台の声）はカナが出ないので、制作者が耳で聞く。
- 39 行「信心深くない」がシンジンフカクナイ（連濁しない）→ yomi で「しんじんぶかく」。合成し直して、`--kana` で「※合成し直し」が出ないことを確かめた
- ほかの 124 行は読みの間違いなし。数字（1,541 行・3,755 字・0.26B・1.7B・6.02 秒差・25.06 秒差・12GB など）、Cohere＝コヒア、Qwen3-ASR＝クウェンスリー エーエスアール、楽屋代、写真判定、デビュー 4 日目＝ヨッカメ も合っていた
- 26・128 行の「汚名返上」と「おめえ返上」は、下見のとおり同じ音のまま（Haas も両方「汚名返上」と書き取った）

`check.py`（Haas）との比較で、読みは正しいのに書き取りがずれた行（聞き取りにくい候補）：
- 57 行「749 行」→「749 秒」、98 行「624 行」→「624 秒」。タイムの話の中なので、ギョウがビョウに聞こえると取り違えやすい
- 72 行「1 字差」→「一時差」、104 行「2 字差」→「二次差」（同じ音）
- 54 行「12 分半以内」→「12 分範囲内」
- 96 行「楽屋代」→「楽屋台」
- Nano が「なの」「七」「名の」になる行が多い（74・83・105・144 など）。25・121 行の「2.0 Nano」は「2.07」

Irodori の 28 行は、耳で聞く前の下見として Haas に書き取らせて台本と並べた（2026-12-11）。言葉の抜けや言い換えはなし。制作者が聞くときに気にしてほしい行：
- 132 行「三位で十分だよ」→「サインで十分だよ」。頭の [laughing] に「三位」が食われているかもしれない
- 88 行「あれは試走さ」→「思想さ」（同じ音。直前の 87 行で「シェイクダウン」と言っているので通じるはず）
- 69・84 行の笑い声は `irodori.tsv` のタグ（[laughing]・[smug chuckle]）どおり
- 合成のとき、llama-server のルーターが gemma-4-E4B（3.8GB、寝かせない設定）を GPU に載せていて、Irodori が CUDA のメモリ不足で落ちた。`curl -X POST 127.0.0.1:8080/models/unload -d '{"model":"gemma-4-E4B-it-qat"}'` で下ろしてから通った

## meta.py と synth.py（2026-12-11）

- `voice/synth.py`：SPEAKERS に 6 台（Haas・Kanaria・Nano・Whisper・Parakeet・Qwen、slug は asr_〜、中央）を足した。`irodori` のある話者は、
  その回の `irodori.tsv`（タグ付きの文）を `voice/asr_bench/irodori_voices.py batch` にまとめて渡して作る（モデルを読むのは 1 回）。参照音声は `out/irodori/audition/` の決めた候補（git 管理外）
- Irodori の声は VOICEVOX より 8 dB ほど大きかった（Irodori −16 LUFS 前後、VOICEVOX −24 前後）ので、行ごとに −24 LUFS にそろえる（`IRODORI_LUFS`）
- 全 153 行を合成して 820.6 秒。Irodori 28 行は 3 分のうち 1 分半ほど。Irodori は電子透かし（SilentCipher）を入れるので、そのときの表示が出る
- `video/render.py` の COLOR・VOICE_SLUG に 6 台を足した。吹き出しがめたんと字幕に隠れたので `CHAT_BOTTOM = 180`（第7弾・第8弾と同じ）
- `meta.py`：サムネイルの主役はマイクを持っためたん（pose_microphone）。「これまでの回」の第11弾は URL がまだない（公開したら入れる。publish_check.py が止める）
- クレジット：Irodori-TTS v5 Small は MIT。モデルカードの倫理上の決まり（なりすましの禁止など）があるので、概要欄に「実在の人の声ではありません」と書いた

## 別の PC で続ける（家など、2026-12-11）

git に入っているのは台本・演出・スライド・meta・計測の結果（`voice/asr_bench/*.tsv`・`*.json`・`rally.md`）と、6 台の声の参照音声（`voice/asr_bench/voices/*.flac`）。
`out/` は入っていないので、合成からやり直す。動画を作るのに要るのは 1〜3 で、4 は計測をやり直すときだけ。

1. ふだんの回と同じもの（CLAUDE.md の「最低限そろえるもの」）：VOICEVOX ENGINE、フォント、`sh assets/fetch_bgm.sh`、Live2D モデルと `.venv-live2d`
2. Irodori-TTS（6 台の声）。uv が要る
   ```sh
   git clone https://github.com/Aratako/Irodori-TTS.git voice/asr_bench/out/Irodori-TTS
   git -C voice/asr_bench/out/Irodori-TTS checkout 671c62b
   (cd voice/asr_bench/out/Irodori-TTS && uv sync --extra cu128)   # Python 3.12、torch 2.10.0+cu128
   ```
   モデル（Hugging Face の `Aratako/Irodori-TTS-v5-Small` と、音声の符号化の `Aratako/Semantic-DACVAE-Japanese-32dim`）は、初回に `~/.cache/huggingface/hub/` へ落ちてくる（この PC では合わせて 6GB ほど）。
   モデルは bf16 で載せる（この PC の 12GB では、VOICEVOX の 5GB と並べると fp32 は足りなかった）。torchcodec が読めなくても soundfile で動く。
   環境を別の場所に置いたときは `IRODORI_PY=<その .venv/bin/python>`
3. 作る
   ```sh
   EPISODE=ep12 python3 voice/synth.py          # VOICEVOX 125 行＋Irodori 28 行、3 分ほど
   EPISODE=ep12 python3 voice/check.py --kana   # 合成したあとの読みの確認（Irodori の 28 行は出ない。耳で聞く）
   EPISODE=ep12 python3 video/render.py
   EPISODE=ep12 python3 video/make_thumbnail.py
   ```
   ep12 はいちばん新しい回なので EPISODE は省いてもよいが、付けておくと取り違えない
4. 計測のやり直し（任意）：`voice/asr_bench/notes.md` の「出場する 6 体」と「動かし方」。speech.cpp（Haas・Parakeet・Qwen3-ASR はモデルが初回に `~/.cache/speech.cpp/models/` へ落ちる）、
   whisper.cpp と `ggml-large-v3.bin`、`.venv-asr`（Kanaria・Transcribe 2.0 Nano。Nano は Hugging Face の `CohereLabs/cohere-transcribe-2.0-nano`、
   Kanaria は `hf download Parakeet-Inc/kanaria --revision v1.0`）。結果の数字は git に入っているので、動画を作るだけなら要らない

残り：合成したあとの読みの確認（`check.py --kana`、Irodori の行は耳で）、動画を通して作る、英語字幕（`translate_srt.py`・`review_en.py`）、
第11弾を公開したら `meta.py` の「これまでの回」に URL、`publish_check.py`、制作者が音だけで通して聞く（6 台の声が実在の人に似ていないかも）

## 英語字幕（2026-12-11）

`glossary_en.tsv` に、6 台のモデル名・ゲンさん（Old Gen）・野田さん・地獄耳（Devil's Ears）・スーパースペシャル・シェイクダウン・汚名返上／おめえ返上・拙僧などを入れた。
`translate_srt.py`（Hy-MT3-7B、153 行で 52 秒）→ `review_en.py`（Gemini 4 Hydrogen medium、39 秒）で 23 行が挙がった。前後の行・話し手と見比べて、23 行とも直した（言い回しは少し変えた）。外れはなし。
主語の取り違えが 15 行。めたんのインタビュー（「シェイクダウンではリタイアでしたが」「おめえ返上と書いてましたが」）の相手を「I」にするのが目立った。ほかは、写真判定（photo recognition）、「244 行」を 244 行目、「本番で会おう」を in person など。
挙がっていない行でも、ネタの行（22・26・34・38・64・118・149）は崩れたり平たくなったりしていたので直した。34 行の「ひらがなばっか」は英語では見えないので、訳に「all in plain hiragana」と足した。

## ずんだもんが v1 のまま書き出していた（2026-12-11）

この PC で pull したあと、README の「ずんだもんを v1 から v2 にする」を見落として、v1 のまま動画を書き出した。ずんだもんは首から上が映らなかった（制作者が見て気づいた）。
v2 の zip を置いて差し替え、動画・サムネイルを作り直した。英語字幕・概要欄は Live2D と関係ないので、そのまま。
同じことが起きないように、`live2d_frames.py` で、ずんだもんのテクスチャが `zundamon.4096/` でなければ止めるようにした。
差し替えた直後に Live2D（`--snapshot` と `--still`）が SIGSEGV で 4 回続けて落ちた。そのあとは同じ指定で何度動かしても落ちず、原因は分からない。
104 行の順位表のいちばん下（Parakeet）の端が、めたんとずんだもんに少しかかる。

## Irodori-TTS の紹介と Nano の乱入を足した（2026-12-11、制作者の依頼）

制作者「6 台の声を当てたモデルの紹介が本文にないのは片手落ち。ちょっとしたキャラ設定だけでこれだけの声が出るのは驚き」。
- 41〜48 行：エントリーの最後（Qwen のひとことのあと）に、Irodori-TTS で声を作ったこと、声は英語で一文・話し方は日本語で一文・笑いはタグ、Haas の設定の全文、作るたびに別の人の声になるので制作者が選んだこと、実在の人の声ではないこと。Haas に「わしは、たった二行で生まれたんだよ」と言わせた
- 155 行：「キャラの声が、気に入ったから」のあとに Nano が乱入（「声で採用っすか！ 明日から出社します！」）。続くつむぎを「理由、そこ？ てか、その声作ったの、Irodori じゃん」にした
- 153 行 → 162 行。`build_direction.py`・`slides.py` の行番号は、40 行までそのまま、41〜146 行は +8、147 行からは +9 にずらした（前の版と文で照らし合わせて、演出のずれは 0）。合成した wav も番号を付け替えて使い回し、作り直したのは新しい行と 156 行だけ
- 新しい行の読み（`--kana`）は間違いなし。Irodori の 2 行（46・155）は Haas の書き取りでセリフどおり
- 英訳：`translate_srt.py` は行番号で前の訳を引くので、番号がずれた 122 行を訳し直してしまい、手で直した訳が消えた。前の TSV から話し手と日本語が同じ行の訳を戻し（152 行）、
  新しい 10 行は見比べて直した（43 行の Haas の設定は、訳し戻しでなく Voice caption の原文に）。`translate_srt.py` は、番号が違っても同じ話し手・同じ日本語の行は前の訳を使うようにした
- 概要欄に「■ 6 台の声（Irodori-TTS v5 Small）」、結果のまとめのページに「6 体の声とキャラ設定」の表（人物・口調・Voice caption・Style caption・タグ・選んだ候補・ひとこと）を足した
- 「三位で十分だよ」は 141 行になった

## サムネイルのテストと比較（2026-12-11）

3 枚：1 枚目めたん（押しの強い型、`thumbnail.png`）、2 枚目つむぎ（同じ型、`thumbnail_tsumugi.png`）、3 枚目は前の型（淡い一色の背景・黒い大きな文字・SD 絵の 3 人、`thumbnail_zundamon.png`）。
同じ型で主役だけ替えるより、1 枚は型ごと違うほうがテストに向く（制作者）。言葉を「優勝は入社4日目!?」にした案（押しの強い型、ずんだもん）も作ったが、前の型にした。

## アップロード（2026-12-11）

https://youtu.be/654IK6xQf8M （2026-12-11 公開）。動画は制作者が選び、タイトル・概要欄（description.txt と一致を確認）・サムネイルの A/B テスト 3 枚・日本語と英語の字幕を Claude in Chrome で入れた。
初期チェック（著作権・ガイドライン）は問題なし。公開設定の画面で止めて、「公開」は制作者が押す。
