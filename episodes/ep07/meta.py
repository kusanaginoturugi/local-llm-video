"""第7弾（抜粋版）の概要欄とサムネイル（下書き。公開の前に見直す）。

概要欄の先頭（目次やリンクより上）に、ネタバレの注意を置く（制作者の強い希望。notes.md の「方針」）。
抜粋版は核心に触れないので軽めの注意にして、完全版は未読なら見ないでほしいと書く。
"""

REPO = "https://github.com/kusanaginoturugi/local-llm-video"
HUMANLM_OPINION = "https://github.com/kusanaginoturugi/humanlm-opinion"
HUMANLM = "https://huggingface.co/snap-stanford/humanlm-opinion"
HUMANLM_PROJECT = "https://humanlm.stanford.edu"

THUMBNAIL = {
    "number": 7,
    "color": (240, 170, 120),
    "title": "人間を演じるAIで",
    "title2": "架空の読者会",
    "pill": ("続きを読みたい度", "全部4"),
    "metan": "met_s214",
    "zundamon": "zunmon_3022",
    # 押しの強い型（2026-12-11 に全回をこの型へ入れ替えた。上は前の型で作るときに使う）
    "style": "bold",
    "live2d": True,
    "topic": "AIが人間を演じる読者会",
    "hook": ("架空の", "読者会!?"),
    "accent": (200, 60, 0),
    "hero": ("metan", "exp_shy2"),
}


def description(chapters):
    return "\n".join([
        "※ 後半で SF 小説『星を継ぐもの』（J・P・ホーガン）の話が出ます。核心には触れませんが、序盤の設定と、読者の感想が少し出ます。",
        "※ 3 人の読者が最初から最後まで語る「完全版」も作ります。SF が好きで未読の人は、完全版を見ずに、先に本を読んでください。",
        "",
        "『ローカル LLM で遊ぼう』第7弾。人間（ユーザー）の側を演じるモデル HumanLM を、手元の GPU で動かします。",
        "ただ話しても面白くないので、性格の違う 3 人の読者を作って、同じ本を章ごとに読ませる「架空の読者会」をやりました。",
        "動かすまでは Gemini（agy）に、読者会の段取りと章ごとのあらすじは Claude に任せています。",
        "8B のモデルを 4 ビットに量子化して、12GB の GPU（RTX 4070）で動かしています。",
        "",
        "■ 目次",
        *chapters,
        "",
        "■ リンク",
        f"読者会のスクリプト（humanlm-opinion）: {HUMANLM_OPINION}",
        "本の本文とあらすじは入っていません。読ませる本は自分で用意してください。",
        f"HumanLM（snap-stanford/humanlm-opinion）: {HUMANLM}",
        f"HumanLM のプロジェクトページ: {HUMANLM_PROJECT}",
        f"台本と演出のメモ: {REPO}/tree/main/episodes/ep07",
        "",
        "■ 本",
        "ジェイムズ・P・ホーガン『星を継ぐもの』池央耿 訳（創元SF文庫）",
        "制作者が買った紙の本を、自分でスキャンして使いました。動画には本文を出していません。",
        "",
        "■ これまでの回",
        "第1弾：llama-server を立ち上げよう https://youtu.be/3Sk9T1VqNsg",
        "第2弾：音声入力で Hello, Computer? https://youtu.be/k-ploGYRc_Q",
        "第3弾：声で会話するローカル AI https://youtu.be/y-qOTJw_oSw",
        "第4弾：0.8B で爆速ページ翻訳 https://youtu.be/TUADm3MbcKE",
        "第5弾：スキャンした本を検索できる PDF に https://youtu.be/jIOJKEpbWB0",
        "第6弾：Kindle の英語の本を、手元の LLM で訳して読む https://youtu.be/H36xadg0i-M",
        "番外編：めたんとずんだもんの落語『二人癖』 https://youtu.be/UoK0OB19OG0",
        "",
        "■ 制作",
        "台本・読者会の段取り・あらすじ・動画の組み立て: Claude Code（Claude Opus 5.5）",
        "HumanLM を動かすスクリプト: Gemini（agy）",
        "",
        "■ クレジット",
        "音声: VOICEVOX:四国めたん / VOICEVOX:ずんだもん / VOICEVOX:春日部つむぎ / VOICEVOX:離途 / VOICEVOX:九州そら",
        "Live2D モデル: 四国めたん・ずんだもん（坂本アヒル式）東北ずん子・ずんだもんプロジェクト公式ショップ",
        "Live2D モデル: 春日部つむぎ（坂本アヒル式）KASUKABEproject（イラスト 坂本アヒル／モデリング 株式会社Live2D・nizima ACTION!!）",
        "https://kasukabe294.booth.pm/items/8818575",
        "BGM: 魔王魂『アコースティック51』 https://maou.audio/bgm_acoustic51/ （CC BY 4.0）",
        "背景写真: SankalpSasnur『RGB desktop computer setup with keyboard and monitor』（CC0）",
        "https://commons.wikimedia.org/wiki/File:RGB_desktop_computer_setup_with_keyboard_and_monitor.jpg",
        "",
        "#ローカルLLM #HumanLM #星を継ぐもの #ずんだもん #四国めたん #春日部つむぎ #VOICEVOX",
    ])
