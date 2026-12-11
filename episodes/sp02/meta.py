"""第7弾外伝（sp02）の概要欄とサムネイル。

概要欄の先頭に強いネタバレ注意を置く（ep07 の方針と同じ）。
"""

REPO = "https://github.com/kusanaginoturugi/local-llm-video"
HUMANLM_OPINION = "https://github.com/kusanaginoturugi/humanlm-opinion"
MODEL = "https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507-FP8"

THUMBNAIL = {
    "number": "7外伝",
    "color": (130, 195, 225),
    "title": "13.5万トークン丸ごと",
    "title2": "ミオとサシ飲み",
    "pill": ("Colab L4", "256K読破"),
    "metan": "met_s214",
    "zundamon": "zunmon_3022",
    # 押しの強い型（2026-12-11 に全回をこの型へ入れ替えた。上は前の型で作るときに使う）
    "style": "bold",
    "live2d": True,
    "topic": "13.5万トークン丸ごと",
    "hook": ("ミオと", "サシ飲み"),
    "accent": (200, 60, 0),
    "hero": ("metan", "exp_laugh2"),
}


def description(chapters):
    return "\n".join([
        "※ 後半の対談パートには、SF 小説『星を継ぐもの』（J・P・ホーガン）の結末・核心までのネタバレがそのまま含まれます。未読の人は対談の前で止めて、先に本を読んでから戻ってきてください。",
        "",
        "『ローカル LLM で遊ぼう』第7弾の外伝。ローカルの 12GB GPU では入らなかった『星を継ぐもの』1冊丸ごと（134,971 トークン）を、Google Colab の L4 GPU でネイティブ 256K 対応の Qwen3-4B-Instruct-2507-FP8 ＋ vLLM Prefix Caching に読み込ませ、読者ペルソナ「ミオ」と制作者がサシ飲みで感想戦をやりました。",
        "A100 が満員で取れない・本文が 128K を超えていた・最新 vLLM が cutlass モジュールを探して落ちる、といったリアルなハマり経緯も含めてまとめています。",
        "",
        "■ 目次",
        *chapters,
        "",
        "■ リンク",
        f"Colab ノートブック（colab_kenji_bookchat.ipynb / humanlm-opinion）: {HUMANLM_OPINION}",
        "本の本文は入っていません。読ませる本は自分で用意してください。",
        f"使用モデル（Qwen3-4B-Instruct-2507-FP8）: {MODEL}",
        f"台本と演出のメモ: {REPO}/tree/main/episodes/sp02",
        "",
        "■ 実測環境",
        "Google Colab（Google AI Pro 特典 / L4 GPU VRAM 24GB）",
        "モデル: Qwen/Qwen3-4B-Instruct-2507-FP8（重み 4.22 GiB + FP8 KV キャッシュ 15.03 GiB）",
        "コンテキスト: 本文 134,971 tokens / max_model_len=151,355（vLLM Prefix Caching 有効）",
        "",
        "■ 本",
        "ジェイムズ・P・ホーガン『星を継ぐもの』池央耿 訳（創元SF文庫）",
        "制作者が買った紙の本を自分でスキャンして使用。動画には本文を出していません。",
        "",
        "■ これまでの回",
        "第1弾：llama-server を立ち上げよう https://youtu.be/3Sk9T1VqNsg",
        "第2弾：音声入力で Hello, Computer? https://youtu.be/k-ploGYRc_Q",
        "第3弾：声で会話するローカル AI https://youtu.be/y-qOTJw_oSw",
        "第4弾：0.8B で爆速ページ翻訳 https://youtu.be/TUADm3MbcKE",
        "第5弾：スキャンした本を検索できる PDF に https://youtu.be/jIOJKEpbWB0",
        "第6弾：Kindle の英語の本を、手元の LLM で訳して読む https://youtu.be/H36xadg0i-M",
        "第7弾：人間を演じる AI で、架空の読者会 https://youtu.be/eia4rQo36k0",
        "第8弾：GGUF なのに動かない!? 3秒で×4超解像 https://youtu.be/odDQq-Zn41s",
        "番外編：めたんとずんだもんの落語『二人癖』 https://youtu.be/UoK0OB19OG0",
        "",
        "■ 制作",
        "Colab ノートブック・台本・演出・動画の組み立て: Gemini（Antigravity）",
        "",
        "■ クレジット",
        "音声: VOICEVOX:四国めたん / VOICEVOX:ずんだもん / VOICEVOX:春日部つむぎ / VOICEVOX:離途 / VOICEVOX:剣崎雌雄",
        "Live2D モデル: 四国めたん・ずんだもん（坂本アヒル式）東北ずん子・ずんだもんプロジェクト公式ショップ",
        "Live2D モデル: 春日部つむぎ（坂本アヒル式）KASUKABEproject（イラスト 坂本アヒル／モデリング 株式会社Live2D・nizima ACTION!!）",
        "https://kasukabe294.booth.pm/items/8818575",
        "BGM: 魔王魂『アコースティック51』 https://maou.audio/bgm_acoustic51/ （CC BY 4.0）",
        "背景写真: SankalpSasnur『RGB desktop computer setup with keyboard and monitor』（CC0）",
        "https://commons.wikimedia.org/wiki/File:RGB_desktop_computer_setup_with_keyboard_and_monitor.jpg",
        "",
        "#ローカルLLM #GoogleColab #Qwen3 #vLLM #星を継ぐもの #ずんだもん #四国めたん #春日部つむぎ #VOICEVOX",
    ])
