"""第8弾の概要欄とサムネイル。"""

REPO = "https://github.com/kusanaginoturugi/local-llm-video"
TOOL_REPO = "https://github.com/kusanaginoturugi/kandinsky-imagesr"
MODEL = "https://huggingface.co/kandinskylab/Kandinsky-ImageSR-2.0-GGUF"

THUMBNAIL = {
    "number": 8,
    "color": (110, 210, 190),
    "title": "GGUFなのに動かない!?",
    "title2": "3秒で×4超解像",
    "pill": ("12GB GPU", "3.5秒"),
    "metan": "met_s214",
    "zundamon": "zunmon_3022",
    # 押しの強い型（2026-12-11 に全回をこの型へ入れ替えた。上は前の型で作るときに使う）
    "style": "bold",
    "live2d": True,
    "topic": "Kandinsky ImageSRで超解像",
    "hook": ("GGUFなのに", "動かない!?"),
    "accent": (230, 30, 60),
    "hero": ("zundamon", "exp_angry3"),
}


def description(chapters):
    return "\n".join([
        "『ローカル LLM で遊ぼう』第8弾。Hugging Face で見つけた Kandinsky-ImageSR-2.0-GGUF を、手元の RTX 4070（12GB）で動かします。",
        "GGUF だから llama-server に入ると思ったら、中身は LLM ではなく画像超解像の Diffusion Transformer でした。",
        "uv で Python 環境を作り、裏で動く llama-server と同居させるために自動 CPU offload を入れて、3 秒台で ×4 超解像＆ブラウザ比較デモまで作っています。",
        "今回は初めて、環境構築から台本・スライド・動画の組み立てまで丸ごと Gemini に任せてみました。",
        "",
        "■ 目次",
        *chapters,
        "",
        "■ リンク",
        f"作った CLI と Web デモ（kandinsky-imagesr）: {TOOL_REPO}",
        f"Kandinsky-ImageSR-2.0-GGUF: {MODEL}",
        f"台本と演出のメモ: {REPO}/tree/main/episodes/ep08",
        "",
        "■ 実測環境",
        "GPU: NVIDIA GeForce RTX 4070（VRAM 12GB / 裏で llama-server 等が約 5GB 使用中）",
        "256×256 → 1024×1024（×4 / Creativity 4）: 3.51 秒",
        "",
        "■ これまでの回",
        "第1弾：llama-server を立ち上げよう https://youtu.be/3Sk9T1VqNsg",
        "第2弾：音声入力で Hello, Computer? https://youtu.be/k-ploGYRc_Q",
        "第3弾：声で会話するローカル AI https://youtu.be/y-qOTJw_oSw",
        "第4弾：0.8B で爆速ページ翻訳 https://youtu.be/TUADm3MbcKE",
        "第5弾：スキャンした本を検索できる PDF に https://youtu.be/jIOJKEpbWB0",
        "第6弾：Kindle の英語の本を、手元の LLM で訳して読む https://youtu.be/H36xadg0i-M",
        "第7弾：人間を演じる AI で、架空の読者会 https://youtu.be/eia4rQo36k0",
        "番外編：めたんとずんだもんの落語『二人癖』 https://youtu.be/UoK0OB19OG0",
        "",
        "■ 制作",
        "環境構築・Web デモ・台本・演出・動画の組み立て: Gemini（Antigravity）",
        "",
        "■ クレジット",
        "音声: VOICEVOX:四国めたん / VOICEVOX:ずんだもん / VOICEVOX:春日部つむぎ",
        "Live2D モデル: 四国めたん・ずんだもん（坂本アヒル式）東北ずん子・ずんだもんプロジェクト公式ショップ",
        "Live2D モデル: 春日部つむぎ（坂本アヒル式）KASUKABEproject（イラスト 坂本アヒル／モデリング 株式会社Live2D・nizima ACTION!!）",
        "https://kasukabe294.booth.pm/items/8818575",
        "BGM: 魔王魂『アコースティック51』 https://maou.audio/bgm_acoustic51/ （CC BY 4.0）",
        "背景写真・比較元素材: SankalpSasnur『RGB desktop computer setup with keyboard and monitor』（CC0）",
        "https://commons.wikimedia.org/wiki/File:RGB_desktop_computer_setup_with_keyboard_and_monitor.jpg",
        "",
        "#ローカルLLM #KandinskyImageSR #GGUF #超解像 #ずんだもん #四国めたん #春日部つむぎ #VOICEVOX",
    ])
