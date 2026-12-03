"""第9弾の概要欄とサムネイル。"""

REPO = "https://github.com/kusanaginoturugi/local-llm-video"
BOOKSCAN_REPO = "https://github.com/kusanaginoturugi/bookscan-epub"

THUMBNAIL = {
    "number": 9,
    "color": (255, 204, 86),
    "title": "自炊本をePub3に＆",
    "title2": "5モデル徹底比較",
    "pill": ("1冊2円で", "98.4%"),
    "live2d": True,
    "metan": "exp_wink",
    "zundamon": "exp_surprise2",
    "tsumugi": "pose_peacesign",
}


def description(chapters):
    return "\n".join([
        "『ローカル LLM で遊ぼう』第9弾。第5弾（検索可能 PDF）の続きとして、自炊本を縦書き・ルビ付きの ePub 3 にする 6 段階パイプラインを解説します。",
        "さらに、最後に残る「人間の目視レビュー（1 冊 30〜60 か所）」を AI に任せられるか、正解済みの 61 問を 5 つのモデル（Claude Opus / Sonnet / Haiku、Gemini Flash / Flash-Lite）で横並び比較しました。",
        "予想を裏切る結果（1 位は 1 冊約 2 円の Gemini Flash、実効正解率 98.4%）と、各モデルの意外な失敗パターン、頻出カタカナ辞書を添えたハイブリッド運用まで紹介します。",
        "※今回からサムネイルのキャラクターも Live2D モデル（坂本アヒル式）に刷新しました。",
        "",
        "■ 目次",
        *chapters,
        "",
        "■ リンク",
        f"自炊本→検索可能PDF・ePub 3 パイプライン（bookscan-epub）: {BOOKSCAN_REPO}",
        f"台本と演出のメモ: {REPO}/tree/main/episodes/ep09",
        "",
        "■ 5 モデル横並び比較（正解済み 61 問 / 10 問ごとのコンタクトシート）",
        "1位 Gemini Flash: 実効 98.4%（60/61、完全一致 58/61）/ 約 130 秒 / API 換算 約 2〜3 円",
        "2位 Claude Opus: 実効 96.7%（59/61、完全一致 57/61）/ 96.6 秒 / 約 125 円（$0.84）",
        "3位タイ Claude Haiku: 82.0%（50/61）/ 171.5 秒 / 約 5 円（$0.03）",
        "3位タイ Gemini Flash-Lite: 82.0%（50/61）/ 約 30 秒 / 約 0.5 円",
        "5位 Claude Sonnet: 77.0%（47/61）/ 107.6 秒 / 約 63 円（$0.42） ※固有名詞 10 問を除くと 97.7%",
        "",
        "■ これまでの回",
        "第1弾：llama-server を立ち上げよう https://youtu.be/3Sk9T1VqNsg",
        "第2弾：音声入力で Hello, Computer? https://youtu.be/k-ploGYRc_Q",
        "第3弾：声で会話するローカル AI https://youtu.be/y-qOTJw_oSw",
        "第4弾：0.8B で爆速ページ翻訳 https://youtu.be/TUADm3MbcKE",
        "第5弾：スキャンした本を検索できる PDF に https://youtu.be/jIOJKEpbWB0",
        "第6弾：Kindle の英語の本を、手元の LLM で訳して読む https://youtu.be/H36xadg0i-M",
        "第7弾：人間を演じる AI で、架空の読者会",
        "第8弾：GGUF なのに動かない！？ Kandinsky ImageSR 2.0 で爆速超解像",
        "番外編：めたんとずんだもんの落語『二人癖』",
        "",
        "■ 制作",
        "検証・台本・演出・スライド・動画の組み立て: Gemini（Antigravity）",
        "",
        "■ クレジット",
        "音声: VOICEVOX:四国めたん / VOICEVOX:ずんだもん / VOICEVOX:春日部つむぎ",
        "Live2D モデル: 四国めたん・ずんだもん（坂本アヒル式）東北ずん子・ずんだもんプロジェクト公式ショップ",
        "Live2D モデル: 春日部つむぎ（坂本アヒル式）KASUKABEproject（イラスト 坂本アヒル／モデリング 株式会社Live2D・nizima ACTION!!）",
        "https://kasukabe294.booth.pm/items/8818575",
        "BGM: 魔王魂『アコースティック51』 https://maou.audio/bgm_acoustic51/ （CC BY 4.0）",
        "背景写真: SankalpSasnur『RGB desktop computer setup with keyboard and monitor』（CC0）",
        "https://commons.wikimedia.org/wiki/File:RGB_desktop_computer_setup_with_keyboard_and_monitor.jpg",
        "",
        "#ローカルLLM #ePub #自炊 #GeminiFlash #Claude #OCR #ずんだもん #四国めたん #春日部つむぎ #VOICEVOX",
    ])
