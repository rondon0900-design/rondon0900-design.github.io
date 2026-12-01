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
.quick-table thead th{background:#f3f3f3}.quick-table .qt-btn{display:inline-block;background:#bf0000;color:#fff;border-radius:14px;padding:4px 10px;font-size:.8rem;text-decoration:none;white-space:nowrap}
"""


# 2026-12-01 自動24番: 人気上位5ページに「季節の選び方チェック表へ」の案内と「次に読む記事」
# 次に読む記事 = そのテーマのガイド → 近い季節テーマのチェック表 → 関連ガイド（リンク先はすべて実在ページ）
NEXT = {
    "christmas-gift": ("guide-christmas-gift", "osechi-gourmet", "guide-oseibo"),
    "osechi-gourmet": ("guide-osechi-gourmet", "christmas-gift", "guide-nenmatsu-junbi"),
    "denki-mofu": ("guide-denki-mofu", "kashitsuki", "guide-ashimoto-danbou"),
    "kashitsuki": ("guide-kashitsuki", "denki-mofu", "guide-ketsuro"),
    "bousai-set": ("guide-bousai-set", "denki-mofu", "guide-mineral-water"),
    # 2026-12-01 自動27番: 人気5ページにも「次に読む記事」
    "furusato": ("guide-furusato-shimekiri", "guide-furusato", "osechi-gourmet"),
    "mobile-battery": ("guide-mobile-battery", "bousai-set", "guide-rolling-stock"),
    "pillow": ("guide-pillow", "denki-mofu", "guide-ashimoto-danbou"),
    "robot-cleaner": ("guide-robot-cleaner", "guide-oosouji", "kashitsuki"),
    "protein": ("guide-protein", "suitopo", "mineral-water"),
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
    return ('<section class="end-item" id="end-item"><h2>迷ったらこのページの1位</h2>'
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
    return (f'<section class="early-table" id="hayami"><h2>{e(kw)}の比較早見表（{len(items)}候補）</h2>'
            f'<p>予算から選べるように、候補を価格の目安と一緒に1つの表にまとめました。価格は掲載時点の目安で、変わることがあります。'
            f'くわしい説明は<a href="#rank">下の候補一覧</a>にあります。<small>（ボタンは広告リンクです）</small></p>'
            f'<div class="quick-table-wrap"><table class="quick-table qt-early"><thead><tr><th></th><th>商品</th><th>価格の目安</th>{rh}<th>販売ページ</th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div></section>')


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
