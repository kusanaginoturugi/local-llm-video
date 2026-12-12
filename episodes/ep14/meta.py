"""第14弾の概要欄とサムネイル。数字は notes.md による。"""

REPO = "https://github.com/kusanaginoturugi/local-llm-video"
PROXY = "https://github.com/kusanaginoturugi/xtranslator-llm-proxy"
SOFIA = "https://www.nexusmods.com/skyrimspecialedition/mods/2180"
IRODORI = "https://huggingface.co/Aratako/Irodori-TTS-v5-Small"

THUMBNAIL = {
    "number": 14,
    "style": "bold",
    "color": (200, 160, 110),
    "topic": "スカイリムの MOD 翻訳",
    "hook": ("美人なのに", "「俺」!?"),
    "accent": (230, 30, 60),
    "hero": ("cast", "nano_mouth2"),
    "hero_height": 700,
    # YouTube Studio の「テストと比較」用の別案
    "variants": {
        "date": {"hero": ("cast", "date_mouth1"), "hero_height": 640},
        "zero": {"hook": ("男言葉", "179行→0"), "hero": ("cast", "nano_mouth2"), "hero_height": 700},
    },
}


def description(chapters):
    return "\n".join([
        "『ローカル LLM で遊ぼう』第14弾。Skyrim の MOD「Sofia Follower」を、手元の LLM（Gemma 12B）で日本語化し直しました。",
        "10 月の訳では、女性のソフィアのセリフ 179 行が「俺」「だぜ」の男言葉に。翻訳の道具が LLM に送るのは英語の文だけで、誰のセリフかを送っていないからです。",
        "MOD のファイル（.esp）から話し手をプログラムで取り出してプロンプトに足すと、男言葉は 0 行に。英語の掛詞（ダブルミーニング）の下ネタは、LLM が拾って候補を出し、人が選びました。",
        "今回は、第12弾の音声認識ガチバトルに出た Nano と、吹替翻訳家の伊達さんの 2 人でお送りします。",
        "",
        "■ 目次",
        *chapters,
        "",
        "■ 結果",
        "話し手が分かったセリフ：1,464 行のうち 1,460 行（手がかりなしは 4 行）",
        "217 行を訳し直した男言葉の行：10 月の訳 182 行 / 何も足さない 73 行 / 話し手を教える 0 行",
        "全部訳し直し（1,564 件、約 25 分）：男言葉は 179 行 → 0 行（1 行は人が直した）",
        "掛詞の行 108 行は、LLM が訳の候補を 3 つずつ出し、人が選んだ",
        "クラウドの LLM でやったら（Gemma のトークナイザで数えた目安）：送った約 225 万トークン・返ってきた約 11 万トークン。",
        "Claude の料金（2026-12-12 の公式の料金）で Opus 5.5 約 11 ドル、Sonnet 5.5 約 5.6 ドル、Haiku 5.5 約 0.28 ドル",
        "1 回の待ち時間（100 文字以内 50 件の中央値）：RTX 4070 0.3 秒、Cloudflare 1.0 秒、Gemini 3.5 Flash-Lite 1.2 秒。長い文（2,748 文字）はクラウドのほうが速い",
        "GPU は RTX 4070（12GB）。",
        "",
        "■ リンク",
        f"この動画の作り方（台本・演出・スクリプト）: {REPO}",
        f"計測の記録と判断の経緯: {REPO}/blob/main/episodes/ep14/notes.md",
        f"xTranslator 用の翻訳プロキシ（xtranslator-llm-proxy）: {PROXY}",
        f"Sofia Follower（John Jarvis、Nexus Mods）: {SOFIA}",
        "訳した日本語は MOD の作者の許可がないので配布していません。",
        "",
        "■ これまでの回",
        "第1弾：llama-server を立ち上げよう https://youtu.be/3Sk9T1VqNsg",
        "第2弾：音声入力で Hello, Computer? https://youtu.be/k-ploGYRc_Q",
        "第3弾：声で会話するローカル AI https://youtu.be/y-qOTJw_oSw",
        "第4弾：0.8B で爆速ページ翻訳 https://youtu.be/TUADm3MbcKE",
        "第5弾：スキャンした本を検索できる PDF に https://youtu.be/jIOJKEpbWB0",
        "第6弾：Kindle の英語の本を、手元の LLM で訳して読む https://youtu.be/H36xadg0i-M",
        "第7弾：人間を演じる AI で、架空の読者会 https://youtu.be/eia4rQo36k0",
        "第7弾外伝：13.5 万トークン丸ごと、ミオとサシ飲み https://youtu.be/G53cLLA6EI8",
        "第8弾：GGUF なのに動かない！？ Kandinsky ImageSR 2.0 で爆速超解像 https://youtu.be/odDQq-Zn41s",
        "第9弾：自炊本を ePub 3 に ＆ 目視レビュー 5 モデル徹底比較 https://youtu.be/LbviBbvNAhw",
        "番外編：めたんとずんだもんの落語『二人癖』 https://youtu.be/UoK0OB19OG0",
        "第10弾：物干し台のキャップを 3D プリンタで作り直す https://youtu.be/uqMQFZlZnRQ",
        "第11弾：英語字幕を手元の LLM で作る https://youtu.be/t_MmfEy2Jlk",
        "第12弾：音声認識ガチバトル・地獄耳はどいつだ https://youtu.be/654IK6xQf8M",
        "第13弾：OCR 頂上決戦・国会図書館 vs 0.8B の新星 https://youtu.be/B6GuSOY0q80",
        "",
        "■ 制作",
        "計測・台本・演出・スライド・動画の組み立て: Claude Code（Claude Opus 5.5）",
        "",
        "■ 出典",
        "Sofia Follower v2.51（作: John Jarvis、Sofia の声: Christine Slagman）。英語のセリフを数行、説明のために画面に出しています。",
        "",
        "■ クレジット",
        f"音声（Nano・伊達さん）: Irodori-TTS v5 Small（Aratako、MIT）で、文章で声を指定して作った声です。実在の人の声ではありません {IRODORI}",
        "立ち絵（Nano・伊達さん）: 手元で Z-Image-Turbo と FLUX.2 klein 4B（どちらも Apache-2.0）で描きました",
        "BGM: 魔王魂『アコースティック51』 https://maou.audio/bgm_acoustic51/ （CC BY 4.0）",
        "背景写真: SankalpSasnur『RGB desktop computer setup with keyboard and monitor』（CC0）",
        "https://commons.wikimedia.org/wiki/File:RGB_desktop_computer_setup_with_keyboard_and_monitor.jpg",
        "",
        "#ローカルLLM #スカイリム #Skyrim #MOD #翻訳 #xTranslator #Gemma #IrodoriTTS",
    ])
