5# ============================================================================
# [SEKAI AUTO-EVOLUTION COMMENT] Updated: 2026-11-21 01:28:46
# 役割: セカイ自律運用モジュール
# 進化計画: さらなる自動化・収益化機能の拡張
# ============================================================================
"""楽天アフィリエイト 自動更新サイト生成
- config.json のテーマ（キーワード）ごとに楽天市場商品検索APIで人気商品を取得
- 静的HTMLを docs/ に出力（GitHub Pages でそのまま公開）
- APIキー未設定なら --demo でサンプルデータで生成

実行: python build.py          (本番)
      python build.py --demo   (サンプルデータ)
"""
import json, os, sys, time, html, datetime
from pathlib import Path
import requests
from jinja2 import Template
from dotenv import load_dotenv

ROOT = Path(__file__).parent
load_dotenv(ROOT / ".env")
CFG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
DOCS = ROOT / "docs"
APP_ID = os.getenv("RAKUTEN_APP_ID", "")
ACCESS_KEY = os.getenv("RAKUTEN_ACCESS_KEY", "")
AFF_ID = os.getenv("RAKUTEN_AFFILIATE_ID", "")
VERSIONS = [os.getenv("RAKUTEN_API_VERSION", "20260701"), "20220601"]


def search(keyword, hits=10):
    headers = {"Referer": CFG["site_url"], "Origin": CFG["site_url"].rstrip("/")}
    params = {"applicationId": APP_ID, "accessKey": ACCESS_KEY, "affiliateId": AFF_ID,
              "keyword": keyword, "hits": hits, "sort": "-reviewCount",
              "availability": 1, "imageFlag": 1, "format": "json", "formatVersion": 2}
    last = None
    for v in VERSIONS:
        url = f"https://openapi.rakuten.co.jp/ichibams/api/IchibaItem/Search/{v}"
        r = requests.get(url, params=params, headers=headers, timeout=20)
        if r.status_code == 200:
            data = r.json()
            items = data.get("Items", [])
            return [i.get("Item", i) for i in items]
        last = f"{v}: HTTP {r.status_code} {r.text[:200]}"
        if r.status_code not in (404, 410):
            break
    raise RuntimeError(last)


def normalize(it):
    imgs = it.get("mediumImageUrls") or []
    img = imgs[0] if imgs else ""
    if isinstance(img, dict):
        img = img.get("imageUrl", "")
    return {
        "name": it.get("itemName", "")[:80],
        "price": it.get("itemPrice", 0),
        "url": it.get("affiliateUrl") or it.get("itemUrl", "#"),
        "img": img.replace("?_ex=128x128", "?_ex=300x300"),
        "review": it.get("reviewAverage", 0),
        "reviews": it.get("reviewCount", 0),
        "shop": it.get("shopName", ""),
        "point": it.get("pointRate", 1),
    }


def rakuten_aff_url(url: str, aff_id: str = None) -> str:
    """楽天市場の商品URLを、アフィリエイトID付きの紹介リンク（hb.afl.rakuten.co.jp）に包む。
    IDが未設定・楽天以外のURL・すでに紹介リンクのものはそのまま返す。"""
    from urllib.parse import quote
    aff_id = AFF_ID if aff_id is None else aff_id
    if not aff_id or not url or "rakuten.co.jp" not in url or "hb.afl.rakuten.co.jp" in url:
        return url
    return f"https://hb.afl.rakuten.co.jp/hgc/{aff_id}/?pc={quote(url, safe='')}&m={quote(url, safe='')}"


def demo_items(theme):
    sys.path.insert(0, str(ROOT))
    from real_catalog import get_real_items_for_theme
    items = get_real_items_for_theme(theme)
    for it in items:  # APIキーがなくても、アフィリエイトIDがあれば楽天リンクを紹介リンクにする
        it["url"] = rakuten_aff_url(it.get("url", ""))
    return items


PAGE = Template("""<!doctype html><html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{{ title }}</title><meta name="description" content="{{ desc }}">
<link rel="stylesheet" href="{{ base }}style.css">
<!-- 11/30 LINE#325「全部やって」: 解析タグはBOOTHと同じ測定ID -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-SBSFC85H83"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('js',new Date());gtag('config','G-SBSFC85H83');</script>
<!-- 12/01 自動42番: BOOTHへのリンクのクリックを utm 別に数える（GA4 イベント booth_click） -->
<script>document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href*="booth.pm"]');if(!a)return;try{var u=new URL(a.href),q=u.searchParams;gtag('event','booth_click',{link_url:u.origin+u.pathname,utm_campaign:q.get('utm_campaign')||'',utm_content:q.get('utm_content')||'',page_path:location.pathname,transport_type:'beacon'});}catch(x){}},true);</script>
<script>document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href*="note.com/"]');if(!a)return;try{var u=new URL(a.href),q=u.searchParams,w=a.closest('[data-pos]');gtag('event','note_click',{link_url:u.origin+u.pathname,utm_campaign:q.get('utm_campaign')||'',utm_content:q.get('utm_content')||'',link_pos:w?w.getAttribute('data-pos'):'other',page_path:location.pathname,transport_type:'beacon'});}catch(x){}},true);</script>
<!-- 12/01 自動1番: 楽天・Amazonの広告リンクのクリックをページ別・置き場所別に数える（GA4 イベント aff_click）。楽天のレポートはページ別に分かれないため。12/01 自動42番: 楽天リンクの行き先の utm_campaign / utm_content も送る（rakuten_utm.py） -->
<script>document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href*="rakuten.co.jp/hgc/"],a[href*="amazon.co.jp"],a[href*="amzn.to"]');if(!a)return;try{var s=/rakuten/.test(a.href)?'rakuten':'amazon',w=a.closest('[data-pos]'),d=new URL(a.href).searchParams.get('pc'),g=function(k){try{return d?new URL(d).searchParams.get(k)||'':''}catch(y){return ''}};gtag('event','aff_click',{store:s,link_pos:w?w.getAttribute('data-pos'):'other',link_text:(a.innerText||'').slice(0,40),utm_campaign:g('utm_campaign'),utm_content:g('utm_content'),page_path:location.pathname,transport_type:'beacon'});}catch(x){}},true);</script>
</head><body>
<header><a href="{{ base }}index.html" class="logo">{{ site }}</a></header>
<main>
<p class="pr">【PR・広告表記】Amazonのアソシエイトとして、{{ site }}は適格販売により収入を得ています。また、本ページはプロモーション（アフィリエイト広告）を含みます。価格・在庫は更新時点（{{ updated }}）の情報です。</p>
{{ body }}
</main><footer>
<p>【PR】楽天市場の気になる商品は<a href="https://room.rakuten.co.jp/room_ruababu/items" rel="sponsored noopener" target="_blank">楽天ROOM「るあばぶ」</a>にも集めています。</p>
<p>Amazonのアソシエイトとして、{{ site }}は適格販売により収入を得ています。</p>
<p>© {{ year }} {{ site }}｜<a href="{{ base }}about.html">運営者情報・プライバシーポリシー・免責事項・お問い合わせ</a></p>
</footer>
</body></html>""")

THEME = Template("""<h1>{{ ((t.seo or {}).h1 or "")|replace("5選", "%d選" % items|length) or (t.title ~ (" 人気ランキング" if live else " おすすめ候補") ~ "・比較") }}</h1><p class="lead">{{ t.lead }}</p>
{{ kw_answer }}
{% if summary %}{{ summary }}{% elif guide %}<p class="pr"><a href="guide-{{ t.slug }}.html">選び方のポイントを先に読む → {{ guide.title }}</a></p>{% endif %}
{{ btn3_top }}
{{ early_table }}
<h2 class="rank-h" id="rank">{{ (t.seo or {}).kw or t.title }}のおすすめ{{ items|length }}選を楽天市場・Amazonで比較</h2>
<p class="cta-guide">気になる候補は、下のボタンから販売ページへ進めます。Amazonと楽天市場で、今の価格・送料・ポイントを見くらべてから選べます。</p>
<ol class="rank">{% for it in items %}<li><div class="item-card">
<div class="info"><span class="no">{{ "第%d位" % loop.index if live else "候補%d" % loop.index }}</span><b>{{ it.name }}</b>
{% if it.price_is_estimate %}<span class="price">価格の目安: 約{{ "{:,}".format(it.price) }}円（記載時点・変動あり）</span>{% else %}<span class="price">参考価格: {{ "{:,}".format(it.price) }}円（税込）</span>{% endif %}
<span class="meta">{% if it.reviews %}評価 ★{{ it.review }}（レビュー {{ "{:,}".format(it.reviews) }}件）｜{% endif %}取扱: {{ it.shop }}</span>
<div class="btn-row" data-pos="rank-{{ loop.index }}">
<a class="btn" href="{{ it.url }}" rel="sponsored noopener" target="_blank">楽天市場で今日の価格と還元ポイントを見る<small>広告</small></a>
<a class="btn btn-amz" href="{{ it.amazon_url or it.url }}" rel="sponsored noopener" target="_blank">Amazonで今の価格・在庫を見る<small>広告</small></a>
</div></div></div></li>{% endfor %}</ol>
{{ btn3_mid }}
{{ quick }}
<div class="buy-check"><h2>{{ (t.seo or {}).kw or t.title }}を買う前の4つのチェック</h2><ul><li>サイズ・容量が使う場所や人数に合っているか</li><li>送料をふくめた合計金額</li><li>ポイント還元やクーポンの有無（楽天市場はショップごとに変わります）</li><li>新しいレビューの評価</li></ul></div>
{{ worry_sec }}
{% if related %}<div class="related"><h2>{{ (t.seo or {}).kw or t.title }}とあわせて比べたい</h2><p>このページと一緒に見られることが多い、近いテーマの比較です。買い足しやまとめ買いの前に、こちらも今の価格を見くらべてみてください。</p><ul>{% for r in related %}<li><a href="{{ r.slug }}.html">{{ r.title }}のおすすめ比較を見る</a><span>{{ r.lead }}</span></li>{% endfor %}</ul></div>{% endif %}
{{ picks_html }}
{{ own_tools }}
{% if live %}<p class="note">※楽天市場のレビュー件数の多い順に、商品検索APIで取得した情報を掲載しています（{{ updated }}時点）。</p>{% else %}<p class="note">※編集部が選んだ候補です。順番は優劣を示すものではありません。価格・在庫・レビューは変動するため、リンク先の販売ページで最新情報をご確認ください。</p>{% endif %}
{{ faq_sec }}
{{ end_pick }}""")

INDEX = Template("""<h1>{{ site }}</h1><p class="lead">{{ desc }}</p>
<div class="cards">{% for t in themes %}<a class="card" href="{{ t.slug }}.html"><b>{{ t.title }}</b><span>{{ t.lead }}</span></a>{% endfor %}</div>
<h2>自作テンプレート</h2>
<div class="cards"><a class="card" href="templates.html"><b>家計簿・副業帳簿のExcelテンプレート</b><span>入力するだけで集計が自動。無料版もあります。</span></a><a class="card" href="nenmatsu-tools.html"><b>年末年始の準備チェックリストとExcel記録表まとめ</b><span>ふるさと納税・医療費控除・お年玉・大掃除の記録表と、12月〜3月の手続きの記事を目的別に紹介。</span></a></div>
{{ free_html }}
{% if guides %}<h2>選び方ガイド</h2>
<div class="cards">{% for g in guides %}<a class="card" href="guide-{{ g.slug }}.html"><b>{{ g.title }}</b><span>{{ g.desc }}</span></a>{% endfor %}</div>{% endif %}""")

CSS = """*{box-sizing:border-box}body{margin:0;font-family:system-ui,"Hiragino Sans","Yu Gothic",sans-serif;background:#f6f7f9;color:#222;line-height:1.6}
header{background:#232f3e;padding:12px 16px}.logo{color:#fff;font-weight:700;text-decoration:none}
main{max-width:860px;margin:0 auto;padding:16px}h1{font-size:1.4rem}.lead{color:#555}
.pr{font-size:.82rem;color:#444;background:#fff;border:1px solid #ddd;padding:8px 12px;border-radius:6px}
.rank{list-style:none;padding:0}.rank li{margin:12px 0}.item-card{display:flex;gap:12px;background:#fff;border-radius:10px;padding:14px 16px;color:inherit;box-shadow:0 1px 3px #0001}
.info{display:flex;flex-direction:column;gap:6px;min-width:0;width:100%}.no{color:#e47911;font-weight:700}.info b{font-size:1rem}
.price{font-size:1.1rem;font-weight:700;color:#b12704}.meta{font-size:.82rem;color:#666}
.btn-row{display:flex;gap:10px;flex-wrap:wrap;margin-top:4px}
.btn{background:#bf0000;color:#fff;padding:10px 16px;min-height:44px;border-radius:22px;font-size:.9rem;text-decoration:none;font-weight:700;display:inline-flex;align-items:center;justify-content:center;gap:6px;flex:1 1 220px;text-align:center;line-height:1.3}
.btn::after{content:"\\203A";font-size:1.1rem}.btn small{font-size:.68rem;font-weight:400;opacity:.85;border:1px solid currentColor;border-radius:4px;padding:0 4px;white-space:nowrap;flex-shrink:0}
.btn:hover{filter:brightness(1.08)}.btn:focus-visible{outline:3px solid #1a73e8;outline-offset:2px}
.btn-amz{background:#ff9900;color:#111}
.cta-guide{font-size:.88rem;color:#333;margin:8px 0 0}
.buy-check{background:#fff8e6;border:1px solid #f0d58c;border-radius:10px;padding:12px 16px;margin:16px 0;font-size:.88rem}.buy-check ul{margin:6px 0 0;padding-left:1.2em}
@media(max-width:480px){.item-card{padding:12px}.btn{flex-basis:100%}}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:12px}
.card{background:#fff;padding:16px;border-radius:10px;text-decoration:none;color:inherit;display:flex;flex-direction:column;gap:6px;box-shadow:0 1px 3px #0001}
.card span{font-size:.85rem;color:#666}.note{font-size:.8rem;color:#777}
footer{text-align:center;font-size:.8rem;color:#666;padding:24px 16px;border-top:1px solid #e1e4e8;margin-top:24px}
.related{background:#fff;border:1px solid #e1e4e8;border-radius:10px;padding:12px 16px;margin:16px 0;font-size:.9rem}.related p{margin:4px 0 8px;color:#555;font-size:.85rem}
.related ul{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:8px}.related li{display:flex;flex-direction:column}.related a{font-weight:700;color:#0b57d0}.related span{font-size:.8rem;color:#666}
.buy-check h2,.related h2{font-size:1rem;margin:0 0 4px}h2.rank-h{font-size:1.15rem;margin:18px 0 4px}
.compare-fig{margin:12px 0}.compare-fig img{width:100%;height:auto;border-radius:10px;box-shadow:0 1px 3px #0002}.compare-fig figcaption{font-size:.8rem;color:#666;margin-top:4px}"""


# 2026-12-02 自動107: クリスマス・ロボット掃除機・トイレットペーパーを年末の季節順に入れかえ
# 2026-11-30 今日やること自動65: 比較ページの最後に、近いテーマの比較へのリンク3つ（回遊）
RELATED = {
    "furusato": ["osechi-gourmet", "christmas-gift", "mineral-water"],
    "kashitsuki": ["denki-mofu", "pillow", "robot-cleaner"],
    "denki-mofu": ["kashitsuki", "pillow", "suitopo"],
    "suitopo": ["protein", "mobile-battery", "mineral-water"],
    "protein": ["suitopo", "mineral-water", "pillow"],
    "mineral-water": ["toilet-paper", "bousai-set", "protein"],
    "toilet-paper": ["robot-cleaner", "mineral-water", "bousai-set"],
    "mobile-battery": ["bousai-set", "gaming-chair", "suitopo"],
    "pillow": ["denki-mofu", "kashitsuki", "gaming-chair"],
    "christmas-gift": ["osechi-gourmet", "denki-mofu", "furusato"],
    "bousai-set": ["mineral-water", "mobile-battery", "toilet-paper"],
    "gaming-chair": ["pillow", "mobile-battery", "robot-cleaner"],
    "robot-cleaner": ["toilet-paper", "kashitsuki", "christmas-gift"],
    "osechi-gourmet": ["furusato", "christmas-gift", "mineral-water"],
    # 2026-12-02 自動138: 悩み別2本
    "teiden-danbou": ["bousai-set", "mobile-battery", "mineral-water"],
    "kashitsuki-teire": ["kashitsuki", "ketsuro", "denki-mofu"],
}


def related_for(slug):
    by = {t["slug"]: t for t in CFG["themes"]}
    return [by[s] for s in RELATED.get(slug, []) if s in by and s != slug]


# 2026-11-30 今日やること自動111: 直帰率改善。ページ下部に「近いテーマの比較記事＋そのいちばん上のおすすめ商品」の相互リンク枠
PICKS = Template("""{% if picks %}<div class="related-picks"><h2>あわせて見られているおすすめ商品</h2><p>近いテーマの比較記事から、いちばん上の候補を1つずつ選びました。くわしい比較は各記事でどうぞ。</p><ul>{% for p in picks %}<li><span class="rp-theme"><a href="{{ p.slug }}.html">{{ p.title }}の比較記事を読む</a></span><b>{{ p.item.name }}</b>{% if p.item.price %}<span class="rp-price">{{ "価格の目安: 約" if p.item.price_is_estimate else "参考価格: " }}{{ "{:,}".format(p.item.price) }}円</span>{% endif %}<span class="rp-btns" data-pos="picks">{% if p.item.url and p.item.url != "#" %}<a class="rp-btn" href="{{ p.item.url }}" rel="sponsored noopener" target="_blank">楽天市場で価格を見る<small>広告</small></a>{% endif %}{% if p.item.amazon_url %}<a class="rp-btn rp-amz" href="{{ p.item.amazon_url }}" rel="sponsored noopener" target="_blank">Amazonで見る<small>広告</small></a>{% endif %}</span></li>{% endfor %}</ul></div>{% endif %}""")

PICKS_CSS = """
.related-picks{background:#fff;border:1px solid #e1e4e8;border-radius:10px;padding:12px 16px;margin:16px 0;font-size:.9rem}.related-picks h2{font-size:1rem;margin:0 0 4px}.related-picks p{margin:4px 0 8px;color:#555;font-size:.85rem}
.related-picks ul{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:10px}.related-picks li{display:flex;flex-direction:column;gap:4px;border:1px solid #eee;border-radius:8px;padding:10px}
.rp-theme a{font-size:.8rem;color:#0b57d0;font-weight:700}.rp-price{color:#b12704;font-weight:700;font-size:.9rem}.rp-btns{display:flex;gap:6px;flex-wrap:wrap}
.rp-btn{background:#bf0000;color:#fff;border-radius:16px;padding:6px 12px;font-size:.8rem;font-weight:700;text-decoration:none;flex:1 1 90px;text-align:center}.rp-amz{background:#ff9900;color:#111}.rp-btn small{font-weight:400;margin-left:4px;font-size:.65rem}"""
CSS += PICKS_CSS


def picks_html(slug, items_by_slug):
    """近いテーマ（RELATED）ごとに、そのページのいちばん上の商品を1つ取り出して枠にする。"""
    picks = []
    for r in related_for(slug):
        its = items_by_slug.get(r["slug"]) or []
        if its:
            picks.append({"slug": r["slug"], "title": r["title"], "item": its[0]})
    return PICKS.render(picks=picks)


# 2026-11-30 今日やること自動112: 比較記事14本の下部に、自作テンプレート（BOOTH）と無料版への案内枠。
# サイト内の templates.html へのリンクも置き、Amazon・楽天以外の行き先を用意して流出を減らす。
# 商品名・価格・説明は own_products.PRODUCTS（BOOTHで確認したもの）からだけ取り、テーマと関係が薄い商品は出さない。
FREE_ID = "9179386"  # シンプル家計簿【無料版】
OWN_TOOLS = {
    "furusato": "9209858",        # ふるさと納税 寄附管理表
    "robot-cleaner": "9189423",   # 大掃除チェックリスト
    "christmas-gift": "9209854",  # 家計カレンダー（行事の支出）
    "osechi-gourmet": "9209854",
    "gaming-chair": "9179666",    # 副業かんたん帳簿【無料版】（在宅ワーク向け）
    "kashitsuki": "9209864",      # 固定費見直し（冬の電気代など）
    "denki-mofu": "9209864",
    "kashitsuki-teire": "9209864",
}
OWN_TOOLS_CSS = """
.own-tools{background:#f3f8ff;border:1px solid #c9dcf5;border-radius:10px;padding:12px 16px;margin:16px 0;font-size:.9rem}.own-tools h2{font-size:1rem;margin:0 0 4px}.own-tools p{margin:4px 0 8px;color:#555;font-size:.85rem}
.own-tools ul{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:8px}.own-tools li{display:flex;flex-direction:column}.own-tools a{font-weight:700;color:#0b57d0}.own-tools span{font-size:.8rem;color:#666}"""
CSS += OWN_TOOLS_CSS
from guide_faq import CSS as _FAQ_CSS  # 2026-12-01 自動4番: パンくず・よくある質問
CSS += _FAQ_CSS
from free_pages import CSS as _FREE_CSS  # 2026-12-01 自動11番: 無料版ページの比較表
CSS += _FREE_CSS
from summary_top import CSS as _SUM_CSS, summary_html  # 2026-12-01 自動47番: 冒頭の3行まとめ
CSS += _SUM_CSS
from worry_sheets import CSS as _WORRY_CSS, worry_html, END_CSS as _END_CSS, end_pick_html  # 2026-12-01 自動49番: この悩みにはこのシート
CSS += _WORRY_CSS + _END_CSS  # 2026-12-01 自動52番: 記事末尾の悩み別おすすめ1商品ボタン
from worry_faq import CSS as _WFAQ_CSS, worry_section, faq_section
from quick_table import CSS as _QT_CSS, quick_html, jump_html, next_read_html, early_table_html, end_item_html, fit_html  # 2026-12-01 自動24番: チェック表への案内・次に読む記事  # 2026-12-01 今日やること323行目: 選び方チェック表・比較早見表  # 2026-12-01 自動10番: 悩み語の見出し・内部リンク・FAQ
CSS += _WFAQ_CSS
CSS += _QT_CSS
from promo_box import CSS as _PB_CSS, promo_html  # 2026-12-02 自動6: BOOTH背景パック・XLOOKUP記事への案内枠
CSS += _PB_CSS
from guides import CONCL_CSS as _CONCL_CSS  # 2026-12-01 自動36番: ガイド冒頭の結論
CSS += _CONCL_CSS
from guides import TOP_BOOTH_CSS as _TB_CSS  # 2026-12-02 自動46: 年末年始上位5本の冒頭BOOTHボタン
CSS += _TB_CSS
from guides import TOP_NOTE_CSS as _TN_CSS  # 2026-12-02 自動64: 冒頭のnoteボタン
CSS += _TN_CSS
from guides import TODAY3_CSS as _T3_CSS  # 2026-12-02 自動104: 年末年始上位10本の「今日やる3つ」
CSS += _T3_CSS
from guides import NEXT2_CSS as _N2_CSS  # 2026-12-02 自動109: 年末年始上位10本の末尾「次に読む」
CSS += _N2_CSS
from guides import SEARCH_Q_CSS as _SQ_CSS  # 2026-12-02 自動114: 年末年始上位10本の問いの見出しと導線文
CSS += _SQ_CSS
from guides import CONCL3_CSS as _C3_CSS  # 2026-12-02 自動115: 年末年始3本の冒頭「この記事の結論」
CSS += _C3_CSS
from guides import DEC_TABLE_CSS as _DT_CSS  # 2026-12-02 自動120: 上位3本の「12月中に済ませる手続き」早見表
CSS += _DT_CSS
from guides import EDGE_BTN_CSS as _EB_CSS  # 2026-12-02 自動121: 年末年始上位10本の冒頭・末尾ボタン
CSS += _EB_CSS
from guides import MID2_CSS as _M2_CSS  # 2026-12-02 自動124: 上位3本の本文途中のBOOTH導線
CSS += _M2_CSS
from hub_links import CSS as _HUB_CSS, compare_hub_html  # 2026-12-01 自動11番: 関連ガイド・紹介ページへの内部リンク
CSS += _HUB_CSS
from kw_answer import CSS as _KWA_CSS, answer_html as kw_answer_html  # 2026-12-01 自動22番: 狙い語の質問回答文と関連ページリンク
CSS += _KWA_CSS
from btn3 import CSS as _B3_CSS, btn3_html  # 2026-12-02 自動127: 上位10頁の冒頭・中盤に楽天・BOOTH・noteのボタン
CSS += _B3_CSS
from page_toc import CSS as _TOC_CSS, add_toc  # 2026-12-01 自動29番: 冒頭の1行要約と目次リンク（季節5・人気5）
CSS += _TOC_CSS


def own_tools_html(slug):
    from own_products import PRODUCTS
    by = {p["id"]: p for p in PRODUCTS}
    ids = [i for i in (OWN_TOOLS.get(slug), FREE_ID) if i and i in by]
    ids = list(dict.fromkeys(ids))
    if not ids:
        return ""
    lis = []
    for i in ids:
        p = by[i]
        url = (f"https://minatoku8.booth.pm/items/{i}?utm_source=github_pages&utm_medium=web"
               f"&utm_campaign=compare_{slug}&utm_content={i}")
        price = "無料" if p["price"] == 0 else f"{p['price']:,}円"
        lis.append(f'<li><a href="{html.escape(url)}" target="_blank" rel="noopener">{html.escape(p["name"])}（BOOTH・{price}）</a>'
                   f'<span>{html.escape(p["desc"])}</span></li>')
    return ('<div class="own-tools"><h2>買ったあとの管理に使える表（このサイトの運営者が作ったもの）</h2>'
            '<p>Excel・グーグルスプレッドシートで使えるテンプレートです。無料版はそのままダウンロードできます。</p>'
            '<ul>' + "".join(lis) + '<li><a href="templates.html">自作テンプレートの一覧を見る（無料版あり）</a>'
            '<span>家計簿・副業帳簿・年末の管理表をまとめています。</span></li></ul></div>')


def render(path, title, desc, body, base=""):
    now = datetime.datetime.now()
    path.write_text(PAGE.render(title=title, desc=desc, body=body, base=base, site=CFG["site_name"],
                                updated=now.strftime("%Y/%m/%d %H:%M"), year=now.year), encoding="utf-8")


def main():
    demo = "--demo" in sys.argv or not (APP_ID and ACCESS_KEY)
    if demo:
        print("[demo] APIキー未設定のためサンプルデータで生成します")
    DOCS.mkdir(exist_ok=True)
    (DOCS / "style.css").write_text(CSS, encoding="utf-8")
    (DOCS / ".nojekyll").write_text("", encoding="utf-8")
    ok = 0
    items_by_slug = {}  # 先に全テーマの商品を集める（下部の相互リンク枠で近いテーマの商品を使うため）
    for t in CFG["themes"]:
        try:
            items_by_slug[t["slug"]] = demo_items(t) if demo else [normalize(i) for i in search(t["keyword"])]
            if not demo:
                time.sleep(1.6)  # レート制限対策
        except Exception as e:
            print(f"[skip] {t['slug']}: {e}")
    for t in CFG["themes"]:
        if t["slug"] not in items_by_slug:
            continue
        items = items_by_slug[t["slug"]]
        from guides import GUIDES as _G
        guide = next((g for g in _G if g["slug"] == t["slug"]), None)
        from guide_faq import breadcrumb as _bc  # 2026-12-01 自動4番: パンくず＋BreadcrumbList
        crumbs = _bc([("ホーム", "index.html"), (f"{t['title']}の比較", f"{t['slug']}.html")])
        body = crumbs + "\n" + THEME.render(t=t, items=items, kw_answer=kw_answer_html(t["slug"], _G, {x["slug"] for x in CFG["themes"]}), live=not demo, guide=guide, summary=summary_html(t["slug"], (t.get("seo") or {}).get("kw") or t["title"], _G, top_item=(items[0] if items else None)) + jump_html(t["slug"], (t.get("seo") or {}).get("kw") or t["title"]), related=related_for(t["slug"]), picks_html=picks_html(t["slug"], items_by_slug), own_tools=promo_html(t["slug"]) + own_tools_html(t["slug"]) + worry_html(t["slug"]) + compare_hub_html(t["slug"], (t.get("seo") or {}).get("kw") or t["title"]), end_pick=end_pick_html(t["slug"]) + end_item_html(t["slug"], items) + next_read_html(t["slug"]), quick=fit_html(t["slug"], (t.get("seo") or {}).get("kw") or t["title"]) + quick_html(t["slug"], (t.get("seo") or {}).get("kw") or t["title"], items, not demo), early_table=early_table_html(t["slug"], (t.get("seo") or {}).get("kw") or t["title"], items, not demo), worry_sec=worry_section(t["slug"], (t.get("seo") or {}).get("kw") or t["title"], _G), faq_sec=faq_section(t["slug"], (t.get("seo") or {}).get("kw") or t["title"], _G, not demo), updated=datetime.datetime.now().strftime("%Y/%m/%d"), btn3_top=btn3_html(t["slug"], items, "top"), btn3_mid=btn3_html(t["slug"], items, "mid"))
        body = add_toc(t["slug"], (t.get("seo") or {}).get("kw") or t["title"], body)
        label = "人気ランキング" if not demo else "おすすめ比較"
        seo = t.get("seo") or {}  # 2026-11-30 自動103: 検索向けタイトル・説明文
        render(DOCS / f"{t['slug']}.html", f"{(seo.get('title') or '').replace('5選', f'{len(items)}選') or (t['title'] + ' ' + label)}｜{CFG['site_name']}", seo.get("desc") or t["lead"], body)
        ok += 1
        print(f"[ok] {t['slug']} {len(items)}件")
    sys.path.insert(0, str(ROOT))
    from guides import GUIDES, build_guides
    build_guides(render, DOCS, CFG["themes"], CFG["site_name"])
    from own_products import build_products_page
    build_products_page(render, DOCS, CFG["site_name"])
    from free_pages import build_free_pages
    build_free_pages(render, DOCS, CFG["site_name"])
    __import__("nenmatsu_page").build(render, DOCS, CFG["site_name"])  # 2026-12-02 自動17: 年末年始の表と記事のまとめページ
    __import__("nayami_pages").build(render, DOCS, CFG["site_name"])  # 2026-12-02 自動30: 年末調整・住民税・ふるさと納税の悩み別入口
    __import__("qa_pages").build(render, DOCS, CFG["site_name"])  # 2026-12-02 自動32: 質問型ページ3本（内部リンクは deploy_pages で qa_pages.apply_links）
    from booth_item_pages import build_item_pages  # 2026-12-01 自動25番
    build_item_pages(render, DOCS, CFG["site_name"])
    __import__("booth3_item_pages").build_booth3_pages(render, DOCS, CFG["site_name"])  # 2026-12-02 自動132: BOOTH番号がある商品だけ
    render(DOCS / "index.html", CFG.get("index_title") or CFG["site_name"], CFG["description"],  # 自動12番: 検索向けの題名
           INDEX.render(site=CFG["site_name"], desc=CFG["description"], themes=CFG["themes"], guides=GUIDES,
                        free_html=__import__("free_pages").index_free_section(DOCS)))  # 自動14番: Product・HowTo
    render(DOCS / "about.html", "運営者情報・プライバシーポリシー・免責事項", "暮らしの人気モノ図鑑の運営者情報・プライバシーポリシー・免責事項です。Amazonアソシエイト・楽天アフィリエイトなどの広告の表記と、お問い合わせ先をまとめています。", f"""<h1>運営者情報・プライバシーポリシー・免責事項</h1>
<h2>1. 運営者情報・お問い合わせ</h2>
<p>運営メディア名: {html.escape(CFG['site_name'])}（{html.escape(CFG['owner'])}）<br>
サイトURL: {html.escape(CFG['site_url'])}<br>
お問い合わせ連絡先: rondon0900@gmail.com</p>

<h2>2. アフィリエイトプログラム（広告）に関する表示</h2>
<p>Amazonのアソシエイトとして、{html.escape(CFG['site_name'])}は適格販売により収入を得ています。</p>
<p>また、当サイトは楽天アフィリエイト・プログラムおよびA8.net等のアフィリエイトプログラムに参加しており、商品リンクから購入があった場合に紹介料を受け取ることがあります。</p>

<h2>3. プライバシーポリシー（個人情報の保護・Cookieについて）</h2>
<p>当サイトでは、第三者配信の広告サービスを利用しており、ユーザーの興味に応じた商品やサービスの広告を表示するため、Cookie（クッキー）を使用することがあります。</p>

<h2>4. 免責事項</h2>
<p>掲載している商品の価格・在庫・ポイント還元率・仕様等は更新時点の情報です。ご購入の際は必ずリンク先の各販売店ページ（Amazon.co.jp・楽天市場等）にて最新情報をご確認ください。</p>""")
    print(f"完了: {ok}/{len(CFG['themes'])} テーマ -> {DOCS}")
    try:  # 比較画像（docs/compare/*.png）を作り直して各比較ページに貼る
        from compare_images import main as _compare_main
        _compare_main()
    except Exception as e:
        print(f"[compare_images] {e}")
    try:
        from seo_audit import audit_all_docs_html
        audit_all_docs_html()
    except Exception as e:
        print(f"[seo_audit] {e}")
    # 2026-12-02 自動37: docs を書いたあとに入れる枠（最安チェック・冒頭の案内・買い物チェック表）は build.py から呼ばれておらず、
    # build.py を動かすたびに全ページから消えていた → ここで毎回入れ直す（どれも START の目印で二重に入らない）
    for _mod in ("saiyasu_check", "top_jump", "kaimono_check_cta"):
        try:
            print(f"[{_mod}]", str(__import__(_mod).apply(DOCS))[:120])
        except Exception as e:
            print(f"[{_mod}] {e}")


if __name__ == "__main__":
    main()
