# -*- coding: utf-8 -*-
"""quick_table.py  選び方チェック表と比較早見表（2026-12-01 今日やること323行目・自動19）
いま季節で見られやすい上位5ページ（クリスマス・おせち・電気毛布・加湿器・防災）に、
- 選び方のチェック表（買う前に自分で確かめること。商品の性能はうたわない）
- 比較早見表（ランキングに載せた商品の名前・価格・評価・取扱だけを1つの表に。ページにない数字は足さない）
を足す。build.py の THEME から呼ぶ。
"""
import html

TOP5 = ("christmas-gift", "osechi-gourmet", "denki-mofu", "kashitsuki", "bousai-set")

CHECKS = {
    "christmas-gift": ["渡す相手の年代と、ふだん使っているもの（好み・肌に合うか）", "クリスマス当日までに届くか（配送日の指定ができるか）",
                       "ギフト包装・のし・メッセージカードが付けられるか", "予算は送料をふくめた合計で見る", "食べ物なら日持ちとアレルギー表示"],
    "osechi-gourmet": ["何人で食べるか（量・段数・内容量）", "届く日と受け取れる日（年末は日付指定が埋まりやすい）",
                       "冷凍か冷蔵か、冷凍庫に入る大きさか", "解凍にかかる時間と解凍のしかた", "申し込みの締め切り日"],
    "denki-mofu": ["掛けるか敷くか、ひざ掛けか（使う場所）", "丸洗いできるか（コントローラーを外せるか）",
                   "切りタイマー・温度調節があるか", "サイズが布団・ソファに合うか", "コードの長さとコンセントの位置"],
    "kashitsuki": ["部屋の広さ（畳数）に合う加湿量か", "方式（スチーム・気化・ハイブリッド）と電気代",
                   "タンクの給水・お手入れのしやすさ", "運転音（寝室で使うなら静かさ）", "置き場所と結露しにくい位置"],
    "bousai-set": ["家族の人数と何日分を備えるか", "水・非常食・簡易トイレ・明かりがそろっているか",
                   "非常食の賞味期限と入れ替えの時期", "持ち出す重さ（リュックで背負えるか）", "家族それぞれに必要なもの（薬・メガネ・子どもの用品）"],
}

CSS = """
.quick-check{border:1px solid #d8e2f0;border-radius:10px;padding:12px 14px;margin:16px 0;background:#f7faff}
.quick-check ul{list-style:none;margin:0;padding:0}.quick-check li{padding:6px 0;border-bottom:1px dashed #dde5f0}
.quick-check li:last-child{border-bottom:none}.quick-check label{display:flex;gap:8px;align-items:flex-start;cursor:pointer}
.quick-table-wrap{overflow-x:auto;margin:16px 0}.quick-table{border-collapse:collapse;width:100%;min-width:560px;font-size:.9rem}
.season-jump{background:#fffbe6;border:1px solid #f0dc8c;border-radius:10px;padding:10px 14px;margin:12px 0;font-size:.9rem}.season-jump a{font-weight:700;color:#0b57d0}
.next-read{background:#fff;border:1px solid #e1e4e8;border-radius:10px;padding:12px 16px;margin:16px 0;font-size:.9rem}.next-read h2{font-size:1rem;margin:0 0 4px}.next-read p{margin:4px 0 8px;color:#555;font-size:.85rem}
.next-read ol{margin:0;padding-left:1.4em}.next-read li{padding:4px 0}.next-read a{font-weight:700;color:#0b57d0}.next-read span{display:block;font-size:.8rem;color:#666}
.quick-table th,.quick-table td{border:1px solid #e3e3e3;padding:8px;text-align:left;vertical-align:top}
.early-table{margin:12px 0 16px}.early-table h2{font-size:1.05rem;margin:0 0 4px}.early-table p{font-size:.85rem;color:#444;margin:0 0 6px}
.qt-early{min-width:0}.qt-early td[data-pos] a{margin:2px 0}.quick-table .qt-amz{background:#ff9900;color:#111}
.pick3{background:#fff;border:1px solid #f0c9a0;border-radius:10px;padding:12px 16px;margin:12px 0}.pick3 h2{font-size:1.05rem;margin:0 0 6px}
.pick3 ol{margin:0;padding-left:1.4em}.pick3 li{padding:4px 0;font-size:.9rem;line-height:1.6}.pick3 li b{display:block;color:#b12704}.pick3 li span{color:#333}
.pick3-go{margin:8px 0 0;font-size:.88rem}.pick3-go a{font-weight:700;color:#0b57d0}
.pick3-more{font-size:.8rem;color:#0b57d0;white-space:nowrap}.pick3-links{margin:6px 0 0;font-size:.82rem;display:flex;flex-wrap:wrap;gap:4px 14px}.pick3-links a{color:#0b57d0}
.qt-early .qt-btn{padding:8px 12px;font-size:.85rem;min-height:20px}
.quick-table thead th{background:#f3f3f3}.quick-table .qt-btn{display:inline-block;background:#bf0000;color:#fff;border-radius:14px;padding:4px 10px;font-size:.8rem;text-decoration:none;white-space:nowrap}
"""


# 2026-12-01 自動24番: 人気上位5ページに「季節の選び方チェック表へ」の案内と「次に読む記事」
# 次に読む記事 = そのテーマのガイド → 近い季節テーマのチェック表 → 関連ガイド（リンク先はすべて実在ページ）
NEXT = {
    "christmas-gift": ("guide-christmas-gift", "osechi-gourmet", "guide-oseibo"),
    "osechi-gourmet": ("guide-osechi-gourmet", "christmas-gift", "guide-nenmatsu-junbi"),
    "denki-mofu": ("guide-denki-mofu", "ashimoto-heater", "kashitsuki"),  # 12/02 自動136: 新しい足元ヒーターへ
    "kashitsuki": ("guide-kashitsuki", "kashitsuki-teire", "ketsuro"),  # 12/02 自動136: 新しい結露対策へ
    "bousai-set": ("guide-bousai-set", "teiden-danbou", "guide-mineral-water"),
    # 2026-12-01 自動27番: 人気5ページにも「次に読む記事」
    "furusato": ("guide-furusato-shimekiri", "guide-furusato", "osechi-gourmet"),
    "mobile-battery": ("guide-mobile-battery", "bousai-set", "guide-rolling-stock"),
    "pillow": ("guide-pillow", "denki-mofu", "guide-ashimoto-danbou"),
    "robot-cleaner": ("guide-robot-cleaner", "guide-oosouji", "kashitsuki"),
    "protein": ("guide-protein", "suitopo", "mineral-water"),
    # 2026-12-02 自動136: 「次に読む」が無かった比較ページ6本（新しい結露・足元ヒーターを含む）
    "gaming-chair": ("guide-gaming-chair", "ashimoto-heater", "pillow"),
    "mineral-water": ("guide-mineral-water", "bousai-set", "protein"),
    "suitopo": ("guide-suitopo", "protein", "mineral-water"),
    "toilet-paper": ("guide-toilet-paper", "bousai-set", "mineral-water"),
    "ketsuro": ("guide-ketsuro", "kashitsuki", "denki-mofu"),
    "ashimoto-heater": ("guide-ashimoto-danbou", "denki-mofu", "gaming-chair"),
    # 2026-12-02 自動138: 悩み別2本
    "teiden-danbou": ("guide-bousai-set", "mobile-battery", "guide-rolling-stock"),
    "kashitsuki-teire": ("guide-kashitsuki", "ketsuro", "guide-denki-dai"),
}


def end_item_html(slug: str, items: list) -> str:
    """2026-12-01 自動27番: ページの最後に、このページの1位の商品へのリンクをもう一度置く（季節5・人気5ページ）"""
    if slug not in NEXT or not items:
        return ""
    it = items[0]
    e = html.escape
    url = it.get("url") or ""
    amz = it.get("amazon_url") or ""
    if not url and not amz:
        return ""
    btns = ""
    if url:
        btns += f'<a class="btn" href="{e(url)}" rel="sponsored noopener" target="_blank">楽天市場で見る<small>広告</small></a>'
    if amz:
        btns += f'<a class="btn btn-amz" href="{e(amz)}" rel="sponsored noopener" target="_blank">Amazonで見る<small>広告</small></a>'
    return ('<section class="end-item" id="end-item"><h2>' + ("迷ったら、まず手に取りやすい価格の候補1から" if slug in ("teiden-danbou", "kashitsuki-teire") else "迷ったらこのページの1位") + '</h2>'
            f'<p>{e(str(it.get("name") or it.get("title") or ""))[:80]}</p>'
            f'<div class="btn-row" data-pos="end-item">{btns}</div></section>')


def jump_html(slug: str, kw: str) -> str:
    """冒頭近くに置く、ページ内の季節の選び方チェック表への案内。"""
    if slug not in TOP5:
        return ""
    e = html.escape
    return (f'<p class="season-jump">この冬に買う前に: <a href="#season-check">{e(kw)}の季節の選び方チェック表へ進む</a>'
            f'（5項目・当てはまるものにチェックするだけ）</p>')


def next_read_html(slug: str) -> str:
    """ページの最後に置く「次に読む記事」。"""
    if slug not in NEXT:
        return ""
    import json
    from pathlib import Path
    from guides import GUIDES
    e = html.escape
    gby = {f'guide-{g["slug"]}': g for g in GUIDES}
    themes = {t["slug"]: t for t in json.loads((Path(__file__).resolve().parent / "config.json").read_text(encoding="utf-8"))["themes"]}
    lis = []
    for s in NEXT[slug]:
        if s in gby:
            g = gby[s]
            d = g.get("desc") or ""
            lis.append(f'<li><a href="{s}.html">{e(g["title"].split("｜")[0])}</a><span>{e(d[:60] + ("…" if len(d) > 60 else ""))}</span></li>')
        elif s in themes and s not in TOP5:  # チェック表のないページは比較ページそのものへ
            kw = (themes[s].get("seo") or {}).get("kw") or themes[s]["title"]
            lis.append(f'<li><a href="{s}.html">{e(kw)}のおすすめ比較</a>'
                       f'<span>あわせて準備することが多いテーマです。楽天市場・Amazonの候補を比べています。</span></li>')
        elif s in themes:
            kw = (themes[s].get("seo") or {}).get("kw") or themes[s]["title"]
            lis.append(f'<li><a href="{s}.html#season-check">{e(kw)}の季節の選び方チェック表</a>'
                       f'<span>同じ時期に準備することが多いテーマです。買う前に確かめる5項目をまとめています。</span></li>')
    if not lis:
        return ""
    return ('<section class="next-read" id="next-read"><h2>次に読む記事</h2>'
            '<p>このページを読んだあとに、順番に読むと準備がそろう記事です。</p>'
            f'<ol>{"".join(lis)}</ol></section>')


# 2026-12-01 自動25番: 比較早見表を冒頭まとめのすぐ下（候補の詳しい説明より前）に出すページ。
# 閲覧データがまだ0件のため、12月にいちばん見られやすい christmas-gift から始める。
TABLE_FIRST = ("christmas-gift",)
# 2026-12-01 自動40番: 人気5ページ（NEXT の自動27番の5つ）にも、冒頭に「選び方3つ」＋比較早見表を出す
POP5 = ("furusato", "mobile-battery", "pillow", "robot-cleaner", "protein")
TABLE_FIRST = TABLE_FIRST + POP5
# 2026-12-02 自動7番: クリック0の上位3ページの残り2つも、早見表と直下の最安ボタンを冒頭へ（以前は約25,000字目）
TABLE_FIRST = TABLE_FIRST + ("osechi-gourmet", "denki-mofu")
# 2026-12-02 自動138: 悩み別2本も早見表を冒頭へ
TABLE_FIRST = TABLE_FIRST + ("teiden-danbou", "kashitsuki-teire")

# 選び方3つ（買う前に自分で確かめること。商品の性能の断定や順位はつけない。候補の特徴は商品名にあることだけ）
POINTS3 = {
    # 2026-12-02 自動4番: 3つめの値は、その項目をくわしく書いたガイドの見出しへの内部リンク
    "furusato": [
        ("控除の上限額の中で選ぶ", "年収や家族構成で上限が変わります。各ふるさと納税サイトのシミュレーションで先に確かめると、自己負担2,000円をこえる失敗を防げます。", "guide-furusato.html#step-1"),
        ("年内の控除なら12月31日までに決済", "その年の控除に入るのは、12月31日までに決済まで済ませた寄附です。返礼品が届くのは年明けでもかまいません。", "guide-furusato-shimekiri.html"),
        ("冷凍庫の空きと届く時期", "表の5候補は海産物・肉・ハンバーグ・果物です。冷凍品は冷凍庫に入るか、果物は届く季節（配送月）を確かめてください。", "guide-furusato.html#step-2"),
    ],
    "mobile-battery": [
        ("容量はスマホ1〜2回分の10000mAhが目安", "表の5候補はどれも10000mAhです。持ち歩く重さと、何回充電したいかで決めます。", "guide-mobile-battery.html#step-1"),
        ("出力（W数）とケーブル", "スマホの急速充電に合うW数か、ケーブル内蔵・MagSafe対応など使い方に合う形かを商品名と販売ページで見くらべてください。", "guide-mobile-battery.html#step-2"),
        ("PSEマークと持ち歩きのルール", "国内で売れるモバイルバッテリーにはPSEマークが必要です。飛行機では預け荷物に入れられないので、機内持ちこみで使う前提で選びます。", "guide-mobile-battery.html#step-3"),
    ],
    "pillow": [
        ("寝る姿勢で高さを決める", "仰向けが多いなら低め、横向きが多いなら肩の高さに合うやや高めが基本です。", "guide-pillow.html#step-1"),
        ("高さを調整できるか", "合わなかったときに直せるよう、高さ調整シートなどで変えられるかを確かめます（候補3は商品名に高さ調整シート付とあります）。", "guide-pillow.html#step-2"),
        ("洗えるか・素材", "毎日使うものなので、丸洗いできるか、低反発・高反発など好みの素材かで選びます（候補1は商品名に丸洗い可能とあります）。", "guide-pillow.html#step-3"),
    ],
    "robot-cleaner": [
        ("ゴミ捨ての手間を減らすか", "自動ゴミ収集ステーション付きなら、本体のゴミを毎回捨てる手間が減ります。", "guide-robot-cleaner.html#step-2"),
        ("水拭きが要るか", "フローリングの皮脂汚れも任せたいなら、吸引と水拭きの両方ができるモデルを選びます。", "guide-robot-cleaner.html#step-2"),
        ("家具の下の高さと段差", "ソファやベッドの下にもぐれる高さか、部屋の段差を越えられるかを販売ページの寸法で確かめてください。", "guide-robot-cleaner.html#step-1"),
    ],
    "protein": [
        ("1食あたりの値段で比べる", "袋の値段だけでなく、値段÷食数で比べると大袋とのちがいがわかります。", "guide-protein.html#step-3"),
        ("はじめては1kgで味を試す", "続けられる味かどうかが一番大事です。合えば大袋（3kgなど）に切りかえるとむだが少なくなります。", "guide-protein.html#step-2"),
        ("目的に合う種類か", "運動後の補給ならホエイ、食事の置きかえも考えるならオールインワンなど、目的に合う種類を選びます。", "guide-protein.html#step-1"),
    ],
    # 2026-12-02 自動4番: 季節の5ページにも「選び方3つ」（商品の性能の断定・順位・架空の数字は書かない）
    "christmas-gift": [
        ("先に予算を決める", "家族・恋人・友人・職場など相手との関係で、出せる金額の上限を先に決めると候補をしぼれます。", "guide-christmas-gift.html#step-1"),
        ("消えものか、形に残るものか", "相手の好みがわからないときは、お菓子や入浴剤など使ってなくなるものが外れにくいです。", "guide-christmas-gift.html#step-2"),
        ("12月24日までに届くか", "配送日の指定ができるか、ラッピングやのしに対応しているか、相手の家へ直接送れるかを販売ページで確かめてください。", "guide-christmas-gift.html#step-3"),
    ],
    "osechi-gourmet": [
        ("人数に合う量か", "何人で、何回に分けて食べるかを先に決めます。カニは殻つきか、むき身（ポーション）かで食べやすさが変わります。", "guide-osechi-gourmet.html#step-1"),
        ("冷凍か冷蔵か・冷凍庫の空き", "冷凍品は届いてから解凍の時間がかかります。冷凍庫に入る大きさかも先に見ておきます。", "guide-osechi-gourmet.html#step-2"),
        ("届く日と申し込みの締め切り", "年末は配送日の指定と受付の締め切りが早めに来ます。販売ページの受付期限と届く日を確かめてから申しこんでください。", "guide-osechi-gourmet.html#step-3"),
    ],
    "denki-mofu": [
        ("敷く・掛ける・ひざ掛けを決める", "寝るときに下に敷くのか、上に掛けるのか、デスクで使うのかで合う形と大きさが変わります。", "guide-denki-mofu.html#step-1"),
        ("丸洗いできるか", "肌に直接ふれるものなので、コントローラーを外して丸洗いできるかを確かめると清潔に使えます。", "guide-denki-mofu.html#step-2"),
        ("温度調節とタイマー", "低温やけどや切り忘れを防ぐため、温度を細かく変えられるか、切タイマーがあるかを販売ページで見てください。", "guide-denki-mofu.html#step-3"),
    ],
    "kashitsuki": [
        ("お手入れを続けられる方式か", "スチーム式・気化式・超音波式・ハイブリッド式で、お手入れの手間がちがいます。続けられる方式を選びます。", "guide-kashitsuki.html#step-2"),
        ("電気代と置き場所", "ヒーターを使う方式は電気代が上がりやすく、吹き出し口が熱くなるものもあります。置く場所と合わせて考えます。", "guide-kashitsuki.html#step-3"),
        ("部屋の広さに合う加湿量か", "販売ページの「適用床面積（木造・プレハブ洋室）」を見て、使う部屋の広さに合うものを選んでください。", "guide-kashitsuki.html#step-4"),
    ],
    "bousai-set": [
        ("家族の人数分がそろうか", "1人用・2人用などセットの人数を、家族の人数に合わせます。足りない分は買い足します。", "guide-bousai-set.html#step-1"),
        ("水・食料・トイレの中身", "最低3日分の水と食料、簡易トイレが入っているかを中身の一覧で確かめます。足りないものは別に用意します。", "guide-bousai-set.html#step-2"),
        ("持ち出しやすさと置き場所", "背負える重さか、玄関など持ち出しやすい場所に置けるかを考えます。保存期限も販売ページで見ておきます。", "guide-bousai-set.html#step-3"),
    ],
}


def pick3_html(slug: str, kw: str, go: str = "#hayami") -> str:
    """選び方3つの要約ボックス。各項目に、くわしく書いたガイドの見出しへの内部リンクをつける。"""
    pts = POINTS3.get(slug)
    if not pts:
        return ""
    e = html.escape
    lis = "".join(
        f'<li><b>{e(a)}</b><span>{e(b)}</span>'
        + (f' <a class="pick3-more" href="{e(u)}">くわしく</a>' if u else "") + "</li>"
        for a, b, *rest in pts for u in [(rest[0] if rest else "")])
    go_txt = "下の早見表で楽天の価格を見る" if go == "#hayami" else "下の候補一覧で楽天の価格を見る"
    guide = f"guide-{slug}.html"
    return (f'<div class="pick3" id="erabikata3"><h2>{e(kw)}の選び方3つ</h2><ol>{lis}</ol>'
            f'<p class="pick3-go"><a href="{go}">3つを決めたら、{go_txt}</a></p>'
            f'<p class="pick3-links"><a href="{guide}">{e(kw)}の選び方ガイド（全部読む）</a>'
            f'<a href="#season-check">選び方チェック表で確かめる</a><a href="#faq">よくある質問</a></p></div>')


def early_table_html(slug: str, kw: str, items: list, live: bool) -> str:
    """冒頭すぐ下の比較早見表。楽天・Amazon両方のボタンを各行に置き、評価が1つもないときは評価の列を出さない。"""
    if slug not in TABLE_FIRST or not items:
        return ""
    e = html.escape
    has_rev = any(it.get("reviews") for it in items)
    rows = []
    for i, it in enumerate(items, 1):
        price = it.get("price")
        p = (f"約{price:,}円（目安）" if it.get("price_is_estimate") else f"{price:,}円") if isinstance(price, int) and price > 0 else "販売ページで確認"
        rev = (f'<td>★{e(str(it.get("review")))}（{it["reviews"]:,}件）</td>' if it.get("reviews") else "<td>―</td>") if has_rev else ""
        no = f"第{i}位" if live else f"候補{i}"
        amz = it.get("amazon_url")
        btn = f'<a class="qt-btn" href="{e(it.get("url", ""))}" rel="sponsored noopener" target="_blank">楽天で見る</a>'
        if amz:
            btn += f' <a class="qt-btn qt-amz" href="{e(amz)}" rel="sponsored noopener" target="_blank">Amazonで見る</a>'
        rows.append(f'<tr><th>{no}</th><td>{e(it.get("name", ""))}</td><td>{p}</td>{rev}'
                    f'<td data-pos="table-{i}">{btn}</td></tr>')
    rh = "<th>評価</th>" if has_rev else ""
    p3 = pick3_html(slug, kw, "#hayami")  # 2026-12-01 自動40番: 表の前に「選び方3つ」（12/02 自動4番: 内部リンクつき）
    return (p3 + f'<section class="early-table" id="hayami"><h2>{e(kw)}の比較早見表（{len(items)}候補）</h2>'
            f'<p>予算から選べるように、候補を価格の目安と一緒に1つの表にまとめました。価格は掲載時点の目安で、変わることがあります。'
            f'くわしい説明は<a href="#rank">下の候補一覧</a>にあります。<small>（ボタンは広告リンクです）</small></p>'
            f'<div class="quick-table-wrap"><table class="quick-table qt-early"><thead><tr><th></th><th>商品</th><th>価格の目安</th>{rh}<th>販売ページ</th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div></section>')


# 2026-12-01 自動49番: 上位10ページに「合う人・合わない人」の判定ボックス（商品の性能はうたわず、使い方で分ける）
FIT = {
    "christmas-gift": (["相手の好みがはっきりしない（消えもののお菓子・コスメが無難）", "当日までに届けたい（配送日指定を使う）"],
                       ["相手が欲しい物を決めている（本人に聞くほうが確実）", "家電は相手の家の置き場所が分からないとき"]),
    "osechi-gourmet": (["年末に料理の時間を減らしたい", "冷凍庫に段重・カニが入る空きがある"],
                       ["冷凍庫がいっぱい（冷蔵おせちか小さめを選ぶ）", "年末に家を空ける（受け取り日が合わない）"]),
    "denki-mofu": (["部屋全体より体だけ温めたい", "寝る前・在宅の足元だけ寒い"],
                   ["低温やけどが心配で一晩中つけたい（タイマー必須）", "部屋全体を暖めたい（エアコン等が向く）"]),
    "kashitsuki": (["朝のどの乾燥・肌の乾燥が気になる", "毎日タンクの水を入れ替えられる"],
                   ["お手入れの時間がまったく取れない", "窓の結露がすでに多い部屋"]),
    "bousai-set": (["何をそろえればいいか分からない（まとめて備えたい）", "家族の人数分を一度に用意したい"],
                   ["すでに水・食料・トイレを備えている（足りない物だけ買う）", "持病の薬など個別の物が中心（自分で用意が必要）"]),
    "furusato": (["年内に寄付して控除を受けたい", "肉・魚・果物など普段も使う物を選びたい"],
                 ["控除の上限額をまだ確かめていない（先にシミュレーション）", "冷凍庫に空きがない（届く時期と量を確認）"]),
    "mobile-battery": (["外でスマホの電池が1日もたない", "かばんを軽くしたい（10000mAh前後）"],
                       ["ノートPCも充電したい（出力W数の大きい物が要る）", "飛行機に多く持ち込みたい（容量の上限を確認）"]),
    "pillow": (["朝起きると首や肩が重い", "今の枕が高すぎる・低すぎると感じる"],
               ["痛みやしびれが続いている（先に病院へ）", "寝返りが多く素材の好みが強い（店で試すと安心）"]),
    "robot-cleaner": (["床に物が少なく毎日掃除する時間がない", "ペットの毛やほこりが気になる"],
                      ["床に物やコードが多い（片づけが先）", "段差やラグが多い部屋（越えられる高さを確認）"]),
    "protein": (["食事だけでたんぱく質が足りないと感じる", "運動のあとに手軽にとりたい"],
                ["腎臓などで食事の指導を受けている（医師に相談）", "牛乳でお腹がゆるくなる（ソイなど別の種類）"]),
    # 2026-12-02 自動138: 悩み別2本
    "teiden-danbou": (["オール電化で、停電すると暖房がなくなる", "防災セットはあるが、寒さへの備えがない"],
                      ["換気できない部屋で火を使うつもり（湯たんぽ・寝袋を選ぶ）", "石油ストーブ禁止の集合住宅（管理規約を先に確認）"]),
    "kashitsuki-teire": (["フィルター洗いが続かず、加湿器をしまいこんでいる", "ぬめり・においが気になって使うのをやめた"],
                         ["電気代をいちばん小さくしたい（気化式が向く）", "小さい子ども・ペットが吹き出し口に触れそう（置き場所を先に確認）"]),
}


def fit_html(slug: str, kw: str) -> str:
    if slug not in FIT:
        return ""
    e = html.escape
    ok, ng = FIT[slug]
    li = lambda xs: "".join(f"<li>{e(x)}</li>" for x in xs)
    return (f'<section class="fit-box" id="fit"><h2>{e(kw)}が合う人・合わない人</h2><div class="fit-cols">'
            f'<div class="fit-ok"><b>合う人</b><ul>{li(ok)}</ul></div>'
            f'<div class="fit-ng"><b>合わない・先に確かめたい人</b><ul>{li(ng)}</ul></div></div></section>')


CSS += """
.fit-box{margin:16px 0}.fit-box h2{font-size:1.05rem;margin:0 0 6px}.fit-cols{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.fit-ok,.fit-ng{border-radius:10px;padding:10px 12px;font-size:.9rem}.fit-ok{background:#effaf3;border:1px solid #b9e4c8}
.fit-ng{background:#fff5f2;border:1px solid #f3c9bd}.fit-box ul{margin:6px 0 0;padding-left:1.2em}.fit-box li{padding:2px 0}
@media(max-width:600px){.fit-cols{grid-template-columns:1fr}}
"""


def quick_html(slug: str, kw: str, items: list, live: bool) -> str:
    if slug not in TOP5 or not items:
        return ""
    e = html.escape
    checks = "".join(f'<li><label><input type="checkbox"> {e(c)}</label></li>' for c in CHECKS.get(slug, []))
    if slug in TABLE_FIRST:  # 早見表は冒頭へ移したので、ここはチェック表だけ
        return (f'<div class="quick-check" id="season-check"><h2>{e(kw)}の選び方チェック表</h2>'
                f'<p>買う前に、当てはまるものにチェックを入れてみてください（チェックはこの画面の中だけで、どこにも送られません）。</p>'
                f'<ul>{checks}</ul></div>')
    rows = []
    for i, it in enumerate(items, 1):
        price = it.get("price")
        p = (f"約{price:,}円（目安）" if it.get("price_is_estimate") else f"{price:,}円") if isinstance(price, int) and price > 0 else "販売ページで確認"
        rev = f"★{e(str(it.get('review')))}（{it['reviews']:,}件）" if it.get("reviews") else "―"
        no = f"第{i}位" if live else f"候補{i}"
        rows.append(f'<tr><th>{no}</th><td>{e(it.get("name", ""))}</td><td>{p}</td><td>{rev}</td><td>{e(it.get("shop") or "")}</td>'
                    f'<td data-pos="table-{i}"><a class="qt-btn" href="{e(it.get("url", ""))}" rel="sponsored noopener" target="_blank">楽天で見る</a></td></tr>')
    return (f'<div class="quick-check" id="season-check"><h2>{e(kw)}の選び方チェック表</h2>'
            f'<p>買う前に、当てはまるものにチェックを入れてみてください（チェックはこの画面の中だけで、どこにも送られません）。</p>'
            f'<ul>{checks}</ul></div>'
            f'<h2>{e(kw)}の比較早見表</h2><p>上のおすすめを1つの表にまとめました。価格・評価は掲載時点のもので、変わることがあります。</p>'
            f'<div class="quick-table-wrap"><table class="quick-table"><thead><tr><th></th><th>商品</th><th>価格</th><th>評価</th><th>取扱</th><th></th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div>')
