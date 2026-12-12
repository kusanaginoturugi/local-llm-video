# 第13弾のメモ：OCR 頂上決戦（NDLOCR-Lite 2.0 vs Stockmark-OCR）

## 方針（2026-12-12、制作者）

- 王者 NDLOCR-Lite（第5弾から使っている国会図書館の OCR）に、新顔の Stockmark-OCR が挑む。3 試合：
  1. 王者のホーム：第5弾の『一寸法師』（1935、旧字・旧かな、保護期間満了）。「NDLOCR に有利すぎる対戦」なので 1 試合ぶん。
  2. 中立の土俵：制作者の自炊本 1 冊（『星を継ぐもの』）。人が確定した正解の行で採点。本文とページは出さない（数字と、数語だけ）。
  3. 挑戦者のホーム：印刷された事務的な文書。総務省『令和7年版 情報通信白書』（CC BY 4.0）。
- 「Stockmark に勝たせておいて、それでいて、このシステムでは NDLOCR しか選択肢がない、というやり方でも全然いい」（制作者）。
  勝ち負けは実測のまま。勝者は Stockmark、本線に採るのは NDL（行の座標・原本どおりの字）、最後はパ／バ段のタッグ、で締める。
- 背景（bookscan-epub の docs/ocr-engines.md）：Stockmark-OCR を 5 冊の正解行で試し（2026-12-11）、パ／バ段の第3の読みとして組み込んだ（2026-12-12）。
  完成版に残っていたパ／バの誤り 32 箇所を見つけた。NDLOCR-Lite の issue #72 に、行の縮め方（高さ 24px、1 字あたり約 8px）が原因ではないかとコメントした。

## 選手と環境

- NDLOCR-Lite 2.0.0（PyPI `ndlocr-lite==2.0.0`、`demo/.venv-ndl2`、`onnxruntime-gpu[cuda,cudnn]==1.32.0`）。通常モード、縦中横なし。
  - 最初、CPU 版の `onnxruntime` も一緒に入って GPU 版を隠し、`--device cuda` でも CPU で動いていた（`get_available_providers()` に CUDA がない）。
    `onnxruntime` と `onnxruntime-gpu` を両方抜いて GPU 版だけ入れ直した。読みは同じモデルなので、試合の数字は入れ直したあとの GPU の実行のもの。
- Stockmark-OCR（stockmark/Stockmark-OCR、0.8B、Apache-2.0）。vLLM `v0.26.0` の Docker、`--gpu-memory-utilization 0.5`（約 5.7GB）。
  読ませ方は bookscan-epub の `bin/stockmark-read.py`（公式クライアントと同じ縮め方、PNG、温度 0、同時 8 件）。
- RTX 4070（12GB）。VOICEVOX ENGINE と Haas-ASR が常駐（合わせて約 2.9GB）。

## 第1試合：『一寸法師』（`demo/issun/`）

- 第5弾の `ndl/issun-boshi.pdf` の 6〜114 コマ（本文）を、`pdfimages -j` で元の JPEG のまま抜き、見開きを真ん中で割って 218 ページ（右ページが先）。
  （最初 pdftoppm で描き直したら遅すぎたのでやめた）
- 採点は第5弾の `compare_aozora.py`（青空文庫と 1 字ずつ並べ、3 回以上の置き換えは表記の違いとする）。青空文庫は新字・新かなの全集が底本なので、
  新字に直す Stockmark はむしろ得をする比べ方。
  | | NDLOCR-Lite 2.0 | Stockmark-OCR | （参考）第5弾の v1.4.0 |
  |---|---|---|---|
  | 青空文庫と違うところ（誤りの候補） | 597 か所・1,451 字 | 952 か所・2,870 字 | 628 か所・1,671 字 |
  | 10 字以上の塊 | 26（読み落とし 24） | 34（足した 24、落とした 10） | |
- 旧字を原本どおり書いたか（`demo/oldforms.py`、NDL の表記の違いの組のうち 20 回以上出る 1 字対 1 字の漢字 37 組。結果は `issun/oldforms.tsv`）：
  NDL は旧字 2,427・新字 16（99%）、Stockmark は旧字 248・新字 2,015（約 11%。9 割を新字に書き換えた）。
  旧かなはおおむね残す（へ・ふ・は はそのまま）が、ゐ は NDL 862 に対して Stockmark 453（半分を い にした）。
- Stockmark の作文：ノンブルの「15」を「第百五章」と書いた（p012-2、画像で確認）。引つぱつて → 引つばつて（パ／バを外した）。
- 2 ページで、くの字点（〵）と「ク」を延々とくり返し、8,192 トークンで止められた（p017-1、p056-1）。そのページの本文はほとんど落ちた
  （p056-2 側に 340 字の塊。compare_aozora は 200 字以上の塊を数えないので、上の 2,870 字には入っていない）。
- 判定：NDLOCR-Lite の圧勝。
- 速さ：NDL 218 ページ 60 秒（モデルの読み込み込み）。Stockmark は本の作り直しの読みと同じサーバーを取り合ったので、1,141 秒は参考にならない。

## 第2試合：自炊本『星を継ぐもの』

- bookscan-epub の抜き取り検査の正解行（153 ページ・200 行・7,545 字）。NDL は PDF 1 冊（324 ページ）を 300dpi で 93 秒。
  Stockmark は 2026-12-11 の試験の読み（`work/stockmark-ocr/hoshi-wo-tsugu-mono/`）。採点は `demo/score.py`（行ごとに、ページの中の一番近い部分と比べる）。
  作業の場所は bookscan-epub と scratchpad（本文があるので、このリポジトリには入れない）。
  | | NDLOCR-Lite 2.0 | Stockmark-OCR |
  |---|---|---|
  | ずれた字 | 34 字（0.45%） | 21 字（0.28%） |
  | 完全に一致した行 | 186/200 | 186/200 |
  | うち記号（〈〉→<>、〝〟→""） | 11 | 11 |
- NDL の誤り（見間違い）：口座 → ロ座、ランプ → ランブ、ブロンド → プロンド（パ／バ）、「これで、」「ええと」の読み落とし、われわれ → われわれわれ、―→-、】の落ち。
- Stockmark の誤り（10 字のうち 6 箇所が書き換え）：情況 → 状況、素晴しい → 素晴らしい、どちらとも → どちらも、嚙 → 噛、挾 → 挟、降船隔室 → 降船隔壁室。
  ほかに チャーリー → チャリー、―→――。
- 判定：字数では Stockmark。ただ Stockmark の誤りは読んで自然なので、人が見ても気づかない。

## 第3試合：情報通信白書（`demo/doc/`）

- 総務省『令和7年版 情報通信白書』第Ⅱ部第2章の第5節「サイバーセキュリティ政策の動向」（n2250000.pdf）と第7節「ICT技術政策の動向」（n2270000.pdf）の 18 ページ。
  CC BY 4.0（`doc/src/r07riyou.pdf`）。ただし別添の「自由な二次利用の対象外となる図表」（図表 2-2-5-2・2-2-5-3・2-2-7-1 など）は画面に出さない。
  「AI の動向」の節（2 ページ）や市場の節は、第三者の図表ばかりなのでやめた。
- 正解は PDF の文字（`pdftotext`）。300dpi で描いて両方に読ませた。採点は `demo/score.py --min 20`（20 字以上の本文の行。図の中の短い字や、
  縦に並んだ「総務省」の飾りを外すため）。
  | | NDLOCR-Lite 2.0 | Stockmark-OCR |
  |---|---|---|
  | ずれた字（556 行・25,073 字） | 325 字（1.30%） | 27 字（0.11%） |
  | 完全に一致した行 | 464/556 | 539/556 |
  | （参考）8 字以上の行（722 行・27,232 字） | 672 字（2.47%） | 288 字（1.06%） |
- NDL の誤り：IoT → IOT・loT、URL が崩れる（https///wwwwinisc…）、注の番号（*1 など）が落ちる・化ける、「ResourcePublic-KeyInfrastructure」が崩れる。
- Stockmark の誤り：閣議 → 関議（1）、URL の #f00393 の f 落ち、「」→[]、注の番号 1 つ。書き換えは見当たらない（新しい文書には、直すものがない）。
- 速さ（18 ページ）：NDL 18 秒（読み込み込み）、Stockmark 35 秒（単独、同時 8 件）。
- 判定：Stockmark の圧勝。

### PDF から文字を抜く：pdftotext と Stockmark（2026-12-12、制作者「OCR 問題の解像度を高めるために崩れた画面を出す。Stockmark の利点も強調しないと、勝ったのに使わない意地悪な人に見える」）

- 見本は白書 181 ページ（n2250000-5、図表Ⅱ-2-5-1「トラストサービスのイメージ」。二次利用の対象外のリストに入っていない）。
- `pdftotext`（PDF に入っている本当の文字）：段落の「最終取」と「りまとめ」のあいだに「第2 章」が割り込む。
  ページ横の縦書き「総務省におけるICT政策の取組状況」が「総総総総総総総 総総総 総総総総総総総」に化けて文の途中に入る。図の中の「Ａさん」「Ｂさん」「A」が本文に散らばる。
- Stockmark（`doc/stockmark/p0005.json`）：page_header・title・text・figure・page_number のブロックに分け、読む順（order）と枠（bbox）を付けて返す。
  段落は一続き。縦書きの飾りも「総務省におけるＩＣＴ政策の取組状況」と読む（text、右端の枠）。図は中身を書かずに figure の枠だけ。
  ただし、このページでも見出しと段落を 1 組、2 回書いている（order 24・25 と 27・28 が同じ）。
- 台本では、Stockmark の本当の土俵は「PDF でしか残っていない書類を LLM に読ませる前の下ごしらえ」（RAG の前処理）とした。
  判定の章に「Stockmark が悪いんじゃない。制作者の注文（古い本を一字一句そのまま）のほうが特殊」を足した。

## 結果

- Stockmark-OCR の 2 勝 1 敗。
- それでも bookscan-epub の本線は NDLOCR-Lite：検索できる PDF には行ごとの座標が要り（Stockmark は段落の枠だけ）、原本の字のまま残したい（Stockmark は旧字を新字にし、言い回しを直す）。
- Stockmark はパ／バ段の第3の読みとして組んだ（bookscan-epub d106d7f）。

## 作り直す手順（`episodes/ep13/demo` で）

```sh
uv venv -p 3.11 .venv-ndl2 && uv pip install -p .venv-ndl2 'ndlocr-lite==2.0.0' && uv pip install -p .venv-ndl2 'onnxruntime-gpu[cuda,cudnn]==1.32.0'
# （CPU 版の onnxruntime が一緒に入ったら抜く。.venv-ndl2/bin/python -c "import onnxruntime as o; print(o.get_available_providers())" に CUDA が出ること）
# 第1試合：第5弾の PDF から本文の 6〜114 コマを抜いて、見開きを割る（右ページが -1）
mkdir -p issun/spread issun/pages && pdfimages -j -f 6 -l 114 ../../ep05/demo/ndl/issun-boshi.pdf issun/spread/s   # 割るのは Python（PIL）で
img2pdf --imgsize 300dpi issun/pages/*.jpg -o issun/pages.pdf
.venv-ndl2/bin/ndlocr-lite --sourcedir issun/pages --output issun/ndl2 --device cuda
~/src/bookscan-epub/bin/stockmark-server.sh
~/src/bookscan-epub/.venv-ndl/bin/python ~/src/bookscan-epub/bin/stockmark-read.py issun/pages.pdf issun/stockmark
python3 ../../ep05/demo/compare_aozora.py issun/ndl2 ../../ep05/demo/aozora/issun-boshi.txt issun/aozora-ndl2.tsv
python3 oldforms.py issun/aozora-ndl2.ortho.tsv ndl2=issun/ndl2 stockmark=issun/stockmark
# 第3試合：白書（https://www.soumu.go.jp/johotsusintokei/whitepaper/ja/r07/pdf/ の n2250000.pdf・n2270000.pdf・r07riyou.pdf を doc/src に）
pdftoppm -r 300 -png doc/src/n2250000.pdf doc/pages/n2250000   # n2270000 も。正解は pdftotext -f i -l i で 1 ページずつ doc/gold/NAME.txt に
pdfunite doc/src/n2250000.pdf doc/src/n2270000.pdf doc/whitepaper.pdf
.venv-ndl2/bin/ndlocr-lite --sourcedir doc/pages --output doc/ndl2 --device cuda
~/src/bookscan-epub/.venv-ndl/bin/python ~/src/bookscan-epub/bin/stockmark-read.py doc/whitepaper.pdf doc/stockmark
python3 score.py doc/gold ndl2=doc/ndl2 stockmark=doc/stockmark --min 20 --diff doc/diff-20.tsv
```

## 台本

- 第1稿（2026-12-12、101 行・8 章）。第2稿で、まとめを得意な土俵の違いとして言う形にし、第3試合に PDF の抜き出しの比べを足した（114 行）：https://claude.ai/artifact/6LKAoHfiqPA7AmAPsA53zU 。制作者の確認待ち。
- 6 台の声を作った第12弾と違い、今回は OCR にキャラの声を付けない（めたん・ずんだもん・つむぎの 3 人）。

## 読みの確認（2026-12-12、Claude）

`voice/check.py --kana` で 114 行を全部見た。直したもの（`build_direction.py` の YOMI と `dict.tsv`）：

- 「行」がクダリになる（8・41・83・85）→ ぎょう。「行ごと」（8・84）と「一行」（8・102、イッコオになる）は `dict.tsv`。
- 「章、」がアキラ（28）、「勝ったのに」がマサッタノニ（82）、「関議」がセキギ（61）、「樣」が読まれない（29）、「節」がフシ（52）、「日本」がニッポン（6）。
- 「IoT」がイオティイ（59）→ アイオーティー（`dict.tsv`）。「wwww」がウウウウウ（60）→ ダブリュー四つ。

迷ったが直さなかったもの：「情況」と「状況」（45）は同じ音なので、声では区別できない。画面の表で見せる。

`voice/check.py`（Haas で書き取り）で比べて、聞き取りにくい 2 行を言い換えた：
- 28「章、増やしすぎ」が「賞、悔しすぎ」と聞こえた → 「百五章って、盛りすぎ」。
- 8・84「行ごと」が「行事」と聞こえた → 「一行ごと」「一行ずつ」。
ほかに比べの低い行は、英字（Stockmark・NDLOCR）、数字の「字」が「時」になる、「総総総総」が「そうそう」になる、など、読みは合っているもの。

## 英語字幕（2026-12-12）

Hy-MT3-7B で 114 行を訳し（`glossary_en.tsv` にこの回の用語）、`review_en.py`（gemini-4-hydrogen-medium）が挙げた 24 行を見比べて、24 行とも直した。
主語の取り違え（OCR がやったことを「I」）が 11 行、「第5弾・第9弾」が Episode 13 になる 3 行、「ホーム」が home page、「悪いんじゃないの」が逆の意味、
「百五章」が Chapter 150、「自炊した文庫本」に Aozora Bunko が足される、など。

### NDLOCR の読み（2026-12-12、制作者）

- 「前と同じかなあ？」→ 違っていた。第5弾は辞書で「エヌディーエルオーシーアール、ライト」（アクセントはヌ。辞書に「ディー」と書くと VOICEVOX は「デ・イ・イ」と読む）。
  第13弾の最初の合成は辞書なしで「エ'ヌディイエル…」（アクセントはエ）。
- 「、」の無音が長すぎて間抜けになる（制作者）。辞書で読点を抜いて一続きにすると、「ライト」のアクセントが消える。
- 5 通りを作って聞き比べ、「エヌディイエ'ル/オオシイア'アル/ラ'イト」（3 つに区切り、間は空けない）に決めた。
  辞書では「/」を書けないので、NDLOCR を含む 17 行は `build_direction.py` の KANA（direction.tsv の kana 列）で指定した。

## アップロード（2026-12-12）

動画 ID `B6GuSOY0q80`。動画は制作者が選び、タイトル（「OCR 頂上決戦・国会図書館 vs 0.8B の新星 『ローカル LLM で遊ぼう』#13」）・概要欄（description.txt と一致を確認）・
サムネイルの A/B テスト 3 枚（めたん・つむぎ・前の型）・日本語と英語の字幕を Claude in Chrome で入れた。初期チェック（著作権・ガイドライン）は問題なし。
公開設定の画面で止めて、「公開」は制作者が押した。https://youtu.be/B6GuSOY0q80 （2026-12-12 公開）

- 英語字幕を YouTube に読み込んだら、13 行に `"…""…""…"` の引用符が出た。`subtitles_en.tsv` の英訳を直したとき、CSV 風の引用（引用符を含む欄を `"` で囲み、中の `"` を `""` にする）で書いていた。
  TSV はそのまま読まれるので、囲みを外して `""` を `"` に戻し、SRT を作り直して読み込み直した（公開した英語字幕は直したほう）。TSV を書くときは csv モジュールの引用を使わない。
