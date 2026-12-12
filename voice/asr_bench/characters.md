# 出場 6 体のキャラ（第12弾の案、2026-12-11）

誤字の癖（`notes.md` の計測、辞書なし・1,541 行）から、6 体それぞれにキャラを付ける。声は Irodori-TTS v5 Small のボイスデザインで作る。
各キャラに、自分の誤字をそのまま読ませる「誤字ゼリフ」と、それをごまかす「言い訳」をしゃべらせる。

- Voice caption は声そのもの（年齢・性別・高さ・響き・質感）だけ。感情や速さは Style caption とタグに書く（Irodori の `docs/inference.md` の決まり）
- タグ（`[...]`）は英語の小文字で短く。`docs/tags.csv` の tier 1・2 のよく使われるものを選ぶ（tier 3 は不安定）。溜息などの音はタグで出す（「はぁ」と書くと字として読む）。囲みのタグは `<whisper>` `<slow>` `<fast>` `<forceful>` `<soft>` `<emphasis>` `<stress>` の 7 つ
- タグは付けすぎるとくどい。ポイントを絞って、オチや決めゼリフのところだけに付ける（制作者、2026-12-11。Whisper の `<slow>`・`<whisper>`・`[long breathy sigh]` を全部のセリフに付けたら、ねっとりしすぎた）
- 実在の人に寄せない。Voice caption で作った声が偶然だれかに似ることもあるので、できた声は制作者が聞いて確かめる
- 誤字ゼリフの読み（グイラム、ドセロンなど）を Irodori が正しく読むかは、`voice/check.py --kana` のようには確かめられないので、聞いて確かめる

## 癖の数字（辞書なし、GPU。Kanaria は CPU）

| モデル | ひらがな | 漢字 | 英字を英字のまま | 数字を漢数字だけで | 句読点／行 | 「？」 | その子だけが外した行 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Haas | 62% | 25% | 309/463 | 18/327 | 1.85 | 208 | 14 |
| Kanaria | 59% | 26% | 115/463 | **237/327** | 1.07 | 137 | 144 |
| Nano | 63% | 25% | 301/463 | 15/327 | **2.24** | 192 | **8** |
| Whisper | 62% | 25% | 303/463 | 21/327 | **0.68** | 193 | 17 |
| Parakeet | **65%** | **22%** | 269/463 | 10/327 | 1.21 | 178 | **150** |
| Qwen3-ASR | 60% | 26% | 220/463 | 228/327 | 2.03 | **55** | 85 |

「その子だけが外した行」：4 字より長い行で、そのモデルの CER が、ほかの 5 体の中央値より 0.2 以上悪い行の数。

---

## 1. Haas ── 町内会長のゲンさん（ホーム）

- 癖：固有名詞をご近所さんの名前や地名にする（Ornith→大西、Nemotron→根本、のだ→野田、お題は→漕井は、だめじゃん→ダメさん、ド正論→土星論、自炊→治水）。
  ひとりで外すのは 14 行だけで、手堅い。制作者の音声入力で毎日働いている「ホーム」
- 人物：町内会長、60 代。町じゅうの人の名前を覚えていて、知らない言葉も知り合いの名前に聞こえる。世話焼きで声が大きい
- 一人称・口調：「わし」。「〜じゃよ」までは行かず「〜だよ、〜だねえ」。人を「〜さん」付けで呼ぶ
- Voice caption：`A friendly elderly man in his sixties with a mid-low pitch, warm and full chest resonance, slightly raspy texture.`
- Style caption：`陽気で世話焼きな話し方。声が大きめで、ゆったりしたテンポ。`
- よく使うタグ：`[laughing]` `[throat clearing]` `[cheerful]` `[amused]`

誤字ゼリフ：

```text
[cheerful]ジェマフォーのe4bと12b、大西さんとこのqb、それから根本ロンスリーナノの30b！[laughing]
```

言い訳：

```text
[throat clearing]いやあ、大西さんとこの息子さんかと思ってねえ。[amused]根本さんは、ほら、三丁目の。[pause][cheerful]知らない名前より、知ってる名前のほうが聞こえやすいもんだよ。
```

## 2. Kanaria ── 昭和の帳簿係のおねえさん（刺客）

- 癖：数字を全部漢数字で書く（237/327 行）。「4、4、4、4、4」を「四十四万四千四百四十」と足してしまう。CPU だけで動く倹約家。
  ほかに Gemini の勝ちじゃん→趣味にも勝ち算、CPU→シーティーユー、言ったじゃん→一発、本体と CUDA 用→本体特有だ用
- 人物：昭和の商店の帳簿係。大人の女性で、年齢は決めない（「おねえさん」は大人の女性全般、制作者 2026-12-11）。そろばんが手放せない。電気代にうるさい。数字は全部、帳簿の書き方で書く
- 一人称・口調：「あたし」。「〜ですわよ」ではなく「〜よ、〜なのよね」。きびきびした事務口調
- Voice caption：`A young woman in her late twenties with a mid-high pitch, a clear and bright feminine resonance, and a crisp, smooth texture.`
- Style caption：`きびきびした事務的な話し方。数字のところは、帳簿を読み上げるようにはっきり区切る。`
- よく使うタグ：`[brisk]` `[matter-of-fact]` `[exasperated sigh]` `[smug]` `[deadpan]`

誤字ゼリフ：

```text
[brisk, matter-of-fact]……四十四万四千四百四十。[pause]<emphasis>全部、四</emphasis>なのだ。
```

言い訳：

```text
[exasperated sigh]だって、四、四、四、四、四って並んでたら、足すでしょう普通。[matter-of-fact]帳簿はね、漢数字で書くものなの。[smug]書き換えられないように。
[deadpan]それと、あたしはグラボ使ってませんから。[brisk]電気代、タダみたいなものよ。
```

## 3. Transcribe 2 Nano ── 帰国子女の新入社員（新顔）

- 癖：句読点をいちばんきっちり打つ（1 行 2.24 個）。英字は英字のまま（Google）。ひとりで外すのは 8 行だけの優等生だけど、外すときは堂々と外す
  （汚名返上→おめえ返上、PLaMo の出番→果物では、聞いちゃった→消えちゃった、五十銭で放火→50戦で他）。2026-12-07 に出たばかりの 0.45B
- 人物：12 月 7 日に入社した新人、20 代前半。英語まじりで話す。自信家。落語の言葉（銭・放火）には弱い
- 一人称・口調：「僕」。「〜っすね」と英単語が混ざる。「アグリーです」
- Voice caption：`A young man in his early twenties with a mid-high pitch, bright and light resonance, smooth and clear texture.`
- Style caption：`自信たっぷりで明るい話し方。テンポはやや速め。英単語は英語らしく発音する。`
- よく使うタグ：`[confident]` `[cheerful]` `[smug chuckle]` `[stammering]` `[quick gasp]`

誤字ゼリフ：

```text
[confident, cheerful]おめえ返上なのだ！
```

言い訳：

```text
[smug chuckle]いや、文脈的にはアリっすよ。[confident]返上するのは、おめえ。you。[pause][quick gasp][stammering]え、あ、汚名……？[breathy laugh]それ、入社前の研修になかったっす。
```

## 4. Whisper large-v3 ── 往年のスター（前チャンピオン）

- 癖：句読点をいちばん打たない（1 行 0.68 個）。ときどき詩人になる（whisper-cli→ウィスパーし言える愛、大規模言語モデル→大規模ゲームモデル、
  あーしは？→おしまい、汚名返上→お名片状、勝負事→勝負ボード）。ファイルがいちばん重く（3.10GB）、いちばん遅い（RTF 0.095）
- 人物：日本の音声認識を長く引っぱってきたベテラン、50 代。ロマンチストで、言葉は「感じたまま」に書く。息継ぎしない（句読点がない）
- 一人称・口調：「私」。キザ。「〜さ」「〜だろう？」
- Voice caption：`A deep, low-pitched adult masculine voice with warm chest resonance and a smooth, velvety texture.`
- Style caption：`キザで余裕のある話し方。声は張らず、テンポはふつう。語尾を少し気取る程度で、甘くしすぎない。`（最初は「ゆったりと、ささやくように甘く語る」で、ねっとりしすぎた）
- よく使うタグ：`[smug chuckle]` `[breathy]` `[long breathy sigh]` `[dramatic pause]` `<whisper>` `<slow>`

誤字ゼリフ：

```text
[breathy, alluring]だから使い方もそっくり。試すのが<whisper>ウィスパーし言える愛</whisper>……。[long breathy sigh]
```

言い訳：

```text
[smug chuckle]言葉はね、聞こえたままに愛せばいいのさ。[dramatic pause]<slow>句読点？</slow>[breathy]そんなもので、愛を区切れるかい？
```

## 5. Parakeet ── 早口のインコ（速さの鬼）

- 癖：いちばん速い（RTF 0.0056）。ひらがながいちばん多く、漢字がいちばん少ない。ひとりで外す 150 行は、ほとんど「漢字にしない」だけ
  （さいしょにもどったのだ、いっしゅんでかえってきたのだ）。ほかに llama-server→だまサーバー、角かっこ→かくかくこ、十吉→チュウキチ、VRAM→グラムぐらむ
- 人物：インコ（Parakeet）。とにかく速い。漢字は「あとで」と言って書かない。名前の「チュウキチ」は自分の仲間だと思っている
- 一人称・口調：「ボク」。短く、跳ねるように。語尾に「ピッ」は付けない（ずんだもんの「のだ」とかぶらないよう、癖は早口だけにする）
- Voice caption：`A high-pitched, youthful voice with a bright, thin resonance and a light, chirpy texture.`
- Style caption：`とても早口で、跳ねるように元気に話す。息つぎが短い。`
- よく使うタグ：`[excited]` `[quick gasp]` `[playful]` `[breathless]` `<fast>`

誤字ゼリフ：

```text
[excited]<fast>だまサーバーにつっこむまえに、なかみをかくにんするのだ！</fast>
```

言い訳：

```text
[breathless, playful]<fast>かんじは、あとで！</fast>[quick gasp]<fast>はやさがいのち！</fast>[pause][excited]だって、ウィスパーさんがいちぎょう書くあいだに、ボク、じゅうななぎょう書けるもん！
```

（「じゅうななぎょう」：RTF は Parakeet 0.0056、Whisper 0.0948 で約 17 倍。Haas も 0.0057 でほぼ同じ速さなので、Haas には言わない）

## 6. Qwen3-ASR ── お寺育ちの小坊主（新顔）

- 癖：物騒・和風・お経（屠るって字じゃん。屋台、物騒すぎ→おふるって地蔵、屋台、仏像過ぎ。律儀すぎ→見知りすぎ。言ったじゃん→一羽さん。
  Claude→クラウド）。数字は漢数字（228/327 行、お経の数え方）。「？」をほとんど付けない（55 行。問わない、悟っている）
- 人物：山寺で育った小坊主、10 歳くらい。悟ったような顔で、ほかのモデルの誤字をばっさり斬る毒舌（制作者「少々毒があってもおもろい」）
- 一人称・口調：「拙僧」。「〜でござる」は使わず、落ち着いた丁寧語で毒を吐く。「〜ですな」「煩悩ですな」
- Voice caption：`A young boy's voice, around ten years old, with a mid-high pitch, clear and slightly nasal resonance, and a smooth texture.`
- Style caption：`落ち着き払った淡々とした話し方。悟ったように静かだが、言葉に毒がある。`
- よく使うタグ：`[deadpan]` `[calm, matter-of-fact]` `[scoffing]` `[soft chuckle]` `[weary sigh]` `<slow>`

誤字ゼリフ：

```text
[calm, matter-of-fact]おふるって地蔵。[pause]屋台、仏像過ぎ。
```

言い訳：

```text
[deadpan]物騒も仏像も、色即是空ですな。[pause][scoffing]それより、グイラム、グイラムと三体そろって唱えておられた方々。[weary sigh]<slow>拙僧はブイラムと聞きましたぞ。</slow>[soft chuckle]煩悩の数だけ、聞き違えなされ。
```

（VRAM、VRAM、ずっと VRAM（ep01 の 121 行）：グイラムは Haas・Nano・Whisper、クイラムは Kanaria、グラムぐらむは Parakeet。正しくブイラムと書いたのは Qwen だけ）

---

## 7. 吹替翻訳家の伊達さん（第14弾から、ASR ではない）

第14弾（Skyrim の MOD の翻訳）は下ネタの掛け言葉が多いので、VOICEVOX のキャラ（めたん・ずんだもん・つむぎ）には読ませず、
Irodori の男性キャラ 2 人でやる（制作者、2026-12-12）。1 人は Nano（英語の裏の意味をばらす役）、もう 1 人がこの人（日本語で包む役）。
ゲンさん（Haas）は「じいさんすぎて合わない」（制作者）ので、もう少し若い、粋な人にした。名前は伊達で決まり（制作者、2026-12-12）。

- 人物：昔のハリウッド映画を、テレビの洋画劇場の吹替台本に書いてきた翻訳家、50 代後半。見た目は地味な裏方（カーディガンに老眼鏡。耳の鉛筆は「眼鏡の人はやらない」ので外した）だが、話すと粋。最初の絵は「伊達男すぎる、裏方にしてはかっこよすぎる」（制作者 2026-12-12）。
  検閲の時代の脚本の掛け言葉が好きで、「はっきり言わないほうが色っぽい」が信条。英語の細かい俗語は新人の Nano に聞くが、日本語の言葉遊びは引き出しが多い
- 一人称・口調：「私」。くだけた「〜だね」「〜なんだよ」。Nano を「新人くん」と呼ぶ。下品な言葉は使わず、品よく匂わせる
- Voice caption：`A man in his late fifties with a low pitch, smooth and rich baritone resonance, slightly husky texture.`
- Style caption：`落ち着いた、気さくな話し方。テンポはやや速めで歯切れよく、さらっと話す。`（第14弾の台本を作ってから、「ときどきにやりと笑う」を外した。笑いはタグを外しても「なんかいやらしい」ので、笑いはなし（制作者 2026-12-12）。初めは「色気のある話し方。ゆったりしたテンポで」。間延びするのでテンポを変えた（長さの倍率で縮めると違和感が出る）。色気も要らない（制作者 2026-12-12）)
- よく使うタグ：`[pause]`（笑いのタグは使わない）

紹介のひとこと（声の候補を作る用）：

```text
どうも、ふきかえ屋の伊達です。[pause]きわどいセリフはね、はっきり言わないほうが色っぽいんだよ。[smug chuckle]
```

---

## 掛け合いの種

- ド正論（ep11）：土星論（Haas・Nano）、ドセロン（Kanaria・Qwen）、土星案（Parakeet）、ドセオン（Whisper）。全員ちがう。ずんだもんの「ド正論」をつむぎが聞く場面が作れる
- あーしは？（sp01）：おしまい（Whisper）、足は?（Haas・Kanaria・Nano）、私は（Qwen）。つむぎが自分の一人称を当ててもらえない
- VRAM（ep01 の締め）：グイラム（Haas・Nano・Whisper）、クイラム（Kanaria）、グラムぐらむ（Parakeet）、正解は Qwen だけ。第1弾のずんだもんの決めゼリフ
- 汚名返上（ep06）：おめえ返上（Nano）、お名片状（Whisper）
- 小坊主の毒舌を、最後に小坊主自身の誤字（一羽さん）で返す
