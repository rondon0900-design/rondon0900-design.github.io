"""2026-12-01 今日やること自動47番: 比較ページ14本の冒頭に「結論と買う理由」の3行まとめ。
検索から来た人が、最初の画面で「何を選べばいいか」「なぜ買うか」「次にどこを読むか」がわかるようにする。
- 3行は 結論 / 買う理由 / 迷ったら。商品の順位や数字の断定はしない（掲載は編集部の候補で、順番は優劣ではないため）
- 下に、ページ内の候補一覧（#rank）・選び方ガイド・近いテーマのガイドへのリンクを置く
"""
import html

SUMMARY = {
    "furusato": (
        "年内の控除に入れたいなら、届く時期を選べる冷凍の海産物・肉など、日持ちする定番から選ぶのが安心です。",
        "12月31日までに決済まで済ませた寄附が、その年の控除の対象になります。返礼品は届くのが年明けでも問題ありません。",
        "自分の控除の上限額を先に確かめ、その範囲で「家族が食べきれる量」かどうかで決めると失敗しにくいです。",
        ["furusato-shimekiri", "nenmatsu-junbi"],
    ),
    "kashitsuki": (
        "お手入れの手間を減らしたいならスチーム式、電気代と加湿力のバランスならハイブリッド式が選びやすいです。",
        "冬の室内は乾きやすく、のどや肌の乾燥対策に湿度40〜60%を保つ道具として役立ちます。",
        "部屋の広さ（畳数）に合う加湿量か、タンクの給水のしやすさを先に確かめてください。",
        ["ketsuro", "denki-dai"],
    ),
    "denki-mofu": (
        "寝るとき用なら敷き毛布、座って使うなら掛け敷き兼用やひざ掛けタイプが選びやすいです。",
        "部屋全体を温める暖房より消費電力が小さく、体の近くを温めるので冬の電気代を抑えやすいです。",
        "毎日使うなら、丸洗いできるか・ダニ対策モードがあるかで選ぶと長く清潔に使えます。",
        ["denki-dai", "ashimoto-danbou"],
    ),
    "suitopo": (
        "持ち歩くならふた付きで横にしても漏れにくいボトル、デスクで使うならタンブラーが向いています。",
        "真空断熱のステンレス製は、温かい飲み物も冷たい飲み物も長く温度を保てて、毎日の飲み物代の節約にもなります。",
        "容量（350〜500ml）と、パッキンが外して洗いやすいかを先に確かめてください。",
        ["kisei-mochimono"],
    ),
    "protein": (
        "はじめてなら飲みやすい味のホエイプロテイン1kgから試し、続けられたら大袋に切りかえるのがむだが少ないです。",
        "食事だけでは足りないたんぱく質を手軽に足せて、運動後や朝食の置きかえに使えます。",
        "価格は1食あたり（1kgの値段÷食数）で比べ、味の好みはレビューで確かめてください。",
        [],
    ),
    "mineral-water": (
        "飲む量が多い家庭は2Lの箱買い、持ち歩き用は500ml前後の箱を、置き場所に合わせて選ぶのが基本です。",
        "重い水を玄関まで届けてもらえ、ふだん飲みながら備蓄（ローリングストック）にもなります。",
        "硬度（軟水・硬水）と、1本あたりの価格・送料込みの合計で比べてください。",
        ["rolling-stock", "bousai-set"],
    ),
    "toilet-paper": (
        "置き場所が少ないなら長巻き（2〜5倍巻き）、肌ざわり重視ならダブルのやわらかいタイプが向いています。",
        "かさばる日用品を玄関まで届けてもらえ、買い忘れや持ち帰りの手間がなくなります。",
        "1mあたりの価格と、収納できる個数を先に確かめると、まとめ買いで損をしにくいです。",
        ["rolling-stock"],
    ),
    "mobile-battery": (
        "スマホ1〜2回分の充電なら、10000mAh・PSEマーク付きのモデルがもっとも選びやすい定番です。",
        "外出先や帰省・旅行での電池切れ、停電時の連絡手段の確保に役立ちます。",
        "スマホに合う出力（20W以上の急速充電など）と、飛行機に持ちこめる容量かを確かめてください。",
        ["kisei-mochimono", "bousai-set"],
    ),
    "pillow": (
        "仰向けが多いなら低め、横向きが多いなら肩の高さに合うやや高めの枕を選ぶのが基本です。",
        "合わない枕は首や肩の負担になりやすく、高さを合わせるだけで寝心地が変わることがあります。",
        "高さ調整ができるか・洗えるかを確かめると、買ったあとに合わなかったときも調整しやすいです。",
        [],
    ),
    "christmas-gift": (
        # 2026-12-01 自動25番: 上の回答文と同じ文だったので、ページ内の5候補を予算で振り分ける結論に変更（価格は早見表と同じ目安）
        "予算3,000〜4,000円台ならお菓子（候補1・2）かハンドクリーム（候補3）、もう少し特別にするなら入浴剤ギフト（候補4）、奮発するならドライヤー（候補5）から選ぶと迷いにくいです。",
        "ネットならラッピング・のし対応や、相手の家へ直接届ける配送を選べて、忙しい年末でも準備できます。",
        "予算と、12月24日までに届くか（配送日の指定）を先に確かめてください。",
        ["oseibo", "nenmatsu-junbi"],
    ),
    "bousai-set": (
        "まず家族の人数分がそろうセットを1つ用意し、足りない水・食料・トイレを買い足すのが近道です。",
        "必要なものを一度にそろえられ、何を備えればいいか迷う時間がなくなります。",
        "中身の一覧と、非常食・水の賞味期限（何年もつか）を確かめてから選んでください。",
        ["rolling-stock", "mineral-water"],
    ),
    "gaming-chair": (
        "長時間のPC作業なら、座面の高さ・背もたれ・ひじ掛けが調節できるチェアを選ぶのが基本です。",
        "姿勢を支える椅子は、在宅ワークの腰や肩の負担を減らす、毎日使う道具への投資になります。",
        "通気性重視ならメッシュ、包まれる座り心地ならゲーミングタイプ。机の高さと置き場所も確かめてください。",
        ["ashimoto-danbou"],
    ),
    "robot-cleaner": (
        "ゴミ捨ての手間まで減らしたいなら、自動ゴミ収集ステーション付きのモデルが選びやすいです。",
        "床掃除を留守中や寝ている間に任せられ、毎日の家事の時間を減らせます。",
        "段差・家具の脚の間の高さ、水拭きが必要か、部屋の広さに合うかを先に確かめてください。",
        ["oosouji"],
    ),
    "osechi-gourmet": (
        "年末年始用なら、届く日を指定できる冷凍おせち・カニ・いくらなど、保存しやすいものから選ぶのが安心です。",
        "人気の品は年末が近づくと受付が締め切られるので、早めの注文で希望の日に受け取れます。",
        "人数に合う量か、解凍のしかたと冷凍庫に入るかを確かめてください。",
        ["nenmatsu-junbi", "furusato"],
    ),
    # 2026-12-02 自動138: 悩み別2本
    "teiden-danbou": (
        "集合住宅なら湯たんぽ・アルミブランケット・寝袋を人数分、部屋も温めたいならカセットガスストーブを足すのが始めやすい組み合わせです。",
        "停電すると、エアコンだけでなく電源の要るファンヒーターや電気毛布も止まります。電源のいらない物が1つあるだけで夜の過ごし方が変わります。",
        "火を使う物は換気できる部屋があるか、燃料（ガスボンベ・灯油）を安全に置けるかを先に確かめてください。",
        ["bousai-set", "rolling-stock"],
    ),
    "kashitsuki-teire": (
        "フィルター洗いをなくしたいならスチーム式。デスクなら1.3L前後、寝室なら3L前後のタンクが目安です。",
        "お手入れが続かないと、ぬめりやにおいの元になります。洗う部品が少ないものほど、毎日使い続けやすくなります。",
        "給水口に手が入るか、上から水を足せるか、販売ページの写真で洗う部品の数を確かめてください。",
        ["kashitsuki", "ketsuro"],
    ),
}

CSS = """
.top-summary{background:#fff;border:2px solid #e47911;border-radius:10px;padding:12px 16px;margin:12px 0 16px}
.top-summary h2{font-size:1.05rem;margin:0 0 6px}
.top-summary ul{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:6px}
.top-summary li{font-size:.92rem;line-height:1.6}.top-summary li b{color:#b12704;margin-right:4px}
.top-nav{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0 0;padding:0;list-style:none}
.top-nav a{display:inline-block;background:#f3f8ff;border:1px solid #c9dcf5;border-radius:16px;padding:4px 12px;font-size:.82rem;color:#0b57d0;text-decoration:none;font-weight:700}"""


CSS += """
.top-pick{margin:12px 0 0;padding:10px 12px;background:#fff8f0;border:1px dashed #e47911;border-radius:8px}
.top-pick p{margin:0 0 6px;font-size:.85rem;color:#333}.top-pick p b{color:#222}"""


def top_pick_html(item):
    """2026-12-01 自動1番: 楽天クリック0のため、最初の画面に候補1の販売ページボタンを置く（順位の断定はしない）。"""
    if not item or not item.get("url") or "hb.afl.rakuten" not in item.get("url", ""):
        return ""
    e = html.escape
    amz = item.get("amazon_url")
    btns = f'<a class="btn" href="{e(item["url"])}" rel="sponsored noopener" target="_blank">楽天市場で今日の価格と還元ポイントを見る<small>広告</small></a>'
    if amz:
        btns += f'<a class="btn btn-amz" href="{e(amz)}" rel="sponsored noopener" target="_blank">Amazonで今の価格・在庫を見る<small>広告</small></a>'
    return (f'<div class="top-pick"><p>まず1つ見るなら（候補1）: <b>{e(item.get("name", ""))}</b></p>'
            f'<div class="btn-row" data-pos="top">{btns}</div></div>')


def summary_html(slug, title, guides, top_item=None):
    """比較ページ冒頭の3行まとめ＋迷わないための内部リンク。データがないテーマは空文字。"""
    s = SUMMARY.get(slug)
    if not s:
        return ""
    by = {g["slug"]: g for g in guides}
    e = html.escape
    lines = [("結論", s[0]), ("買う理由", s[1]), ("迷ったら", s[2])]
    lis = "".join(f"<li><b>{k}:</b>{e(v)}</li>" for k, v in lines)
    nav = ['<li><a href="#rank">候補の一覧へ進む</a></li>']
    if slug in by:
        nav.append(f'<li><a href="guide-{e(slug)}.html">{e(title)}の選び方ガイド</a></li>')
    for g in s[3]:
        if g in by:
            nav.append(f'<li><a href="guide-{e(g)}.html">{e(by[g]["title"].split("｜")[0])}</a></li>')
        elif g != slug:  # ガイドではなく比較ページへの案内
            nav.append(f'<li><a href="{e(g)}.html">関連する比較を見る</a></li>')
    return (f'<div class="top-summary"><h2>{e(title)}の結論と買う理由（3行まとめ）</h2><ul>{lis}</ul>'
            f'{top_pick_html(top_item)}<ul class="top-nav">{"".join(nav)}</ul></div>')
