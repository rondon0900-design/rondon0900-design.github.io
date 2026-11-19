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


def demo_items(theme):
    return [{"name": f"{theme['title']} サンプル商品 {i}", "price": 1980 + i * 500, "url": "#",
             "img": "", "review": round(4.8 - i * 0.1, 2), "reviews": 3000 - i * 200,
             "shop": "サンプルショップ", "point": 1} for i in range(1, 11)]


PAGE = Template("""<!doctype html><html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{{ title }}</title><meta name="description" content="{{ desc }}">
<link rel="stylesheet" href="{{ base }}style.css"></head><body>
<header><a href="{{ base }}index.html" class="logo">{{ site }}</a></header>
<main>
<p class="pr">【PR】本ページは楽天アフィリエイトの広告を含みます。価格・在庫は更新時点（{{ updated }}）の情報です。</p>
{{ body }}
</main><footer>© {{ year }} {{ site }}｜<a href="{{ base }}about.html">運営者情報・免責事項</a></footer>
</body></html>""")

THEME = Template("""<h1>{{ t.title }} 人気ランキング</h1><p class="lead">{{ t.lead }}</p>
<ol class="rank">{% for it in items %}<li><a href="{{ it.url }}" rel="sponsored noopener" target="_blank">
{% if it.img %}<img src="{{ it.img }}" alt="" loading="lazy">{% else %}<div class="noimg"></div>{% endif %}
<div class="info"><span class="no">{{ loop.index }}位</span><b>{{ it.name }}</b>
<span class="price">{{ "{:,}".format(it.price) }}円</span>
<span class="meta">★{{ it.review }}（{{ "{:,}".format(it.reviews) }}件）｜{{ it.shop }}{% if it.point > 1 %}｜ポイント{{ it.point }}倍{% endif %}</span>
<span class="btn">楽天市場で見る</span></div></a></li>{% endfor %}</ol>
<p class="note">レビュー件数の多い順に、毎日自動で更新しています。</p>""")

INDEX = Template("""<h1>{{ site }}</h1><p class="lead">{{ desc }}</p>
<div class="cards">{% for t in themes %}<a class="card" href="{{ t.slug }}.html"><b>{{ t.title }}</b><span>{{ t.lead }}</span></a>{% endfor %}</div>""")

CSS = """*{box-sizing:border-box}body{margin:0;font-family:system-ui,"Hiragino Sans","Yu Gothic",sans-serif;background:#f6f7f9;color:#222;line-height:1.6}
header{background:#bf0000;padding:12px 16px}.logo{color:#fff;font-weight:700;text-decoration:none}
main{max-width:860px;margin:0 auto;padding:16px}h1{font-size:1.4rem}.lead{color:#555}
.pr{font-size:.8rem;color:#666;background:#fff;border:1px solid #ddd;padding:6px 10px;border-radius:6px}
.rank{list-style:none;padding:0}.rank li{margin:12px 0}.rank a{display:flex;gap:12px;background:#fff;border-radius:10px;padding:12px;color:inherit;text-decoration:none;box-shadow:0 1px 3px #0001}
.rank img,.noimg{width:110px;height:110px;object-fit:contain;flex-shrink:0;background:#eee;border-radius:6px}
.info{display:flex;flex-direction:column;gap:4px;min-width:0}.no{color:#bf0000;font-weight:700}.info b{font-size:.95rem}
.price{font-size:1.15rem;font-weight:700;color:#bf0000}.meta{font-size:.8rem;color:#666}
.btn{align-self:flex-start;background:#bf0000;color:#fff;padding:4px 14px;border-radius:20px;font-size:.85rem}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:12px}
.card{background:#fff;padding:16px;border-radius:10px;text-decoration:none;color:inherit;display:flex;flex-direction:column;gap:6px;box-shadow:0 1px 3px #0001}
.card span{font-size:.85rem;color:#666}.note{font-size:.8rem;color:#777}
footer{text-align:center;font-size:.8rem;color:#777;padding:24px 16px}"""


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
    for t in CFG["themes"]:
        try:
            items = demo_items(t) if demo else [normalize(i) for i in search(t["keyword"])]
            if not demo:
                time.sleep(1.6)  # レート制限対策
        except Exception as e:
            print(f"[skip] {t['slug']}: {e}")
            continue
        body = THEME.render(t=t, items=items)
        render(DOCS / f"{t['slug']}.html", f"{t['title']} 人気ランキング｜{CFG['site_name']}", t["lead"], body)
        ok += 1
        print(f"[ok] {t['slug']} {len(items)}件")
    render(DOCS / "index.html", CFG["site_name"], CFG["description"],
           INDEX.render(site=CFG["site_name"], desc=CFG["description"], themes=CFG["themes"]))
    render(DOCS / "about.html", "運営者情報・免責事項", "", f"""<h1>運営者情報・免責事項</h1>
<p>運営: {html.escape(CFG['owner'])}</p>
<p>当サイトは楽天アフィリエイトに参加しており、商品リンクから購入があった場合に紹介料を受け取ることがあります。</p>
<p>掲載している価格・在庫・ポイントは更新時点の情報です。購入前に必ず販売ページでご確認ください。</p>""")
    print(f"完了: {ok}/{len(CFG['themes'])} テーマ -> {DOCS}")


if __name__ == "__main__":
    main()
