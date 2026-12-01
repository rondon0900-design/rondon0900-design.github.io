# -*- coding: utf-8 -*-
"""
free_pages.py  BOOTH8商品の「無料お試し版」ページ（docs/free-<slug>.html）を作る
2026-12-01 今日やること自動11番:
- 無料版のダウンロード（docs/free/<slug>_free.xlsx）と、完全版との違いの比較表、utm付きの購入ボタンを置く
- 商品名・価格・中身は own_products.FREE_TRIALS と 01_templates/build_free_1sheet_8.py（BOOTH公開ページ 2026-12-01 確認）にあることだけ
- build.py の最後と、単体（python free_pages.py）のどちらからでも作れる。単体のときは sitemap.xml も作り直す
"""
import html
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DOCS = ROOT / "docs"
sys.path.insert(0, str(ROOT))

from own_products import DEMO_CSS, FREE_TRIALS, demo_figure  # noqa: E402

CAMPAIGN = "free_page"

# 比較表の中身（無料版, 完全版）。完全版の数字は build_free_1sheet_8.py の "full" と出品文から。
DETAIL = {
    "fukugyo-jikyu": {"sheets": 8, "amount": ("作業ログ20行", "作業ログ500行・経費300行"),
                      "only": ["月次まとめ・案件別の時給", "目標時給を下回る案件に「見直し」表示", "来月予測",
                               "税金の取り置き・生活費への自動振り分け", "確定申告の準備"]},
    "getsusho-mokuhyo": {"sheets": 6, "amount": ("今月の売上20行", "売上記録500行・12か月分"),
                         "only": ["月まとめ（12か月）", "週まとめとペース確認", "販路別の集計",
                                  "今のペースで目標に届くかの自動判定"]},
    "ryoshusho": {"sheets": 6, "amount": ("領収書20行", "領収書500行"),
                  "only": ["科目別まとめ（15科目×12か月）", "月まとめ", "確定申告チェック（8項目）"]},
    "seikyusho": {"sheets": 7, "amount": ("請求書20件", "見積書200件・請求書500件"),
                  "only": ["見積書一覧", "月まとめ", "取引先別の集計", "印刷用の請求書"]},
    "zaiko": {"sheets": 7, "amount": ("20商品（在庫の表のみ）", "100商品・仕入れ500行・売上500行"),
              "only": ["仕入れ・売上の記録", "平均原価の自動計算", "販路ごとの手数料の計算", "月まとめ・商品別の利益"]},
    "jikanwari": {"sheets": 6, "amount": ("週間時間割1枚（30分ごと）", "30分ごと×7日の時間割＋記録"),
                  "only": ["副業時間の目標との差を曜日ごとに表示", "1日の振り返り", "週まとめ"]},
    "sns-toukou": {"sheets": 6, "amount": ("投稿計画20件", "ネタ帳50件・投稿計画60件"),
                   "only": ["ネタ帳", "投稿結果の記録", "月まとめ", "ネタ帳・投稿予定・結果のつながり"]},
    "hikaku-kiji": {"sheets": 7, "amount": ("リンク20行", "記事ネタ40件・商品比較表120商品・リンク150本"),
                    "only": ["記事ネタ帳", "商品比較表", "更新チェック", "月まとめ", "「直す」の自動表示"]},
}

CSS = """
.cmp-table{width:100%;border-collapse:collapse;background:#fff;margin:12px 0 18px;font-size:.92rem}
.cmp-table th,.cmp-table td{border:1px solid #d9dde3;padding:8px 10px;text-align:left;vertical-align:top}
.cmp-table thead th{background:#2f5d8a;color:#fff}
.cmp-table tbody th{background:#f1f4f8;width:24%;font-weight:700}
.cmp-table td.full{background:#fff8e6}
.cmp-table ul{margin:0;padding-left:1.1em}
.free-cta{display:flex;gap:10px;flex-wrap:wrap;margin:14px 0}
.btn.btn-free{background:#2f5d8a}
.table-scroll{overflow-x:auto}
"""


def page_name(slug: str) -> str:
    return f"free-{slug}.html"


def paid_url(item_id: str, slug: str, place: str) -> str:
    return (f"https://minatoku8.booth.pm/items/{item_id}?utm_source=github_pages&utm_medium=web"
            f"&utm_campaign={CAMPAIGN}&utm_content={slug}_{place}")


def render_body(f: dict) -> str:
    from guide_faq import breadcrumb
    d = DETAIL[f["slug"]]
    e = html.escape
    name, price = f["name"], f"{f['price']:,}円"
    xlsx = f"free/{f['slug']}_free.xlsx"
    buy_top = paid_url(f["id"], f["slug"], "top")
    buy_table = paid_url(f["id"], f["slug"], "table")
    buy_bottom = paid_url(f["id"], f["slug"], "bottom")
    only = "".join(f"<li>{e(x)}</li>" for x in d["only"])
    rows = [
        ("価格", "無料（登録不要）", f"{price}（BOOTH・ダウンロード販売）"),
        ("シートの数", "1シート", f"{d['sheets']}シート"),
        ("入れられる量", d["amount"][0], d["amount"][1]),
        ("できること", f["free"], f["full"]),
        ("使えるソフト", "Excel／グーグルスプレッドシート", "Excel／グーグルスプレッドシート"),
    ]
    trs = "".join(f"<tr><th>{e(a)}</th><td>{e(b)}</td><td class=\"full\">{e(c)}</td></tr>" for a, b, c in rows)
    trs += (f'<tr><th>完全版だけの機能</th><td>なし</td><td class="full"><ul>{only}</ul></td></tr>'
            f'<tr><th>入手</th><td><a href="{e(xlsx)}" download>無料版をダウンロード</a></td>'
            f'<td class="full"><a href="{e(buy_table)}" target="_blank" rel="noopener">BOOTHで完全版を見る</a></td></tr>')
    crumbs = breadcrumb([("ホーム", "index.html"), ("自作テンプレート", "templates.html"), (f"{name} 無料版", page_name(f["slug"]))])
    return (
        crumbs + "\n"
        f"<h1>{e(name)}【無料お試し版】</h1>"
        f'<p class="lead">{e(f["free"])}。まずは無料版で使い心地を試して、足りなければ完全版（{price}）に進めます。</p>'
        + demo_figure(f["slug"]) +
        '<div class="free-cta">'
        f'<a class="btn btn-free" href="{e(xlsx)}" download>無料版をダウンロード（Excel・登録不要）</a>'
        f'<a class="btn" href="{e(buy_top)}" target="_blank" rel="noopener">完全版をBOOTHで見る（{price}）</a>'
        "</div>"
        "<h2>無料版と完全版の違い</h2>"
        f'<div class="table-scroll"><table class="cmp-table"><thead><tr><th></th><th>無料お試し版</th><th>完全版（{price}）</th></tr></thead>'
        f"<tbody>{trs}</tbody></table></div>"
        "<h2>こんな人は完全版がおすすめ</h2>"
        f"<p>無料版は「{e(f['free'])}」までです。{e(d['amount'][1])}まで入れたい人、"
        f"{e('・'.join(d['only'][:2]))}も使いたい人は完全版をどうぞ。</p>"
        '<div class="free-cta">'
        f'<a class="btn" href="{e(buy_bottom)}" target="_blank" rel="noopener">完全版をBOOTHで見る（{price}）</a>'
        "</div>"
        "<h2>使い方</h2><ol>"
        + "".join(f'<li id="howto-{i + 1}">{e(s)}</li>' for i, (_, s) in enumerate(HOWTO_STEPS)) +
        "</ol>"
        + free_faq_block(f) +
        '<p><a href="templates.html">ほかの自作テンプレートを見る</a></p>'
        '<p class="note">※当サイト運営者が販売している商品です。価格は記載時点のものです。最新の内容はBOOTHの商品ページでご確認ください。</p>'
        + "\n" + product_ld(f) + "\n" + howto_ld(f"{name} 無料版の使い方", f"{name}の無料お試し版（Excel・1シート）をダウンロードして使い始めるまでの手順です。",
                                                 SITE_URL + page_name(f["slug"]), SITE_URL + f"og/free-{f['slug']}.png", HOWTO_STEPS)
    )


# 2026-12-01 今日やること自動14番: Product・HowTo の構造化データ（JSON-LD）
# 決まり: ページに見えている名前・価格・手順だけを入れる。評価・レビュー数は架空になるので入れない。
SITE_URL = "https://rondon0900-design.github.io/"
BRAND = "minatoku8"
HOWTO_STEPS = [
    ("ダウンロード", "上のボタンから無料版（.xlsx）をダウンロードします。"),
    ("ファイルを開く", "Excelで開くか、グーグルドライブにアップロードしてグーグルスプレッドシートで開きます。"),
    ("入力する", "黄色いセルに入れると、灰色のセルが自動で計算されます。"),
]


def _ld(obj: dict) -> str:
    import json
    s = json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return f'<script type="application/ld+json">{s}</script>'


def _product(f: dict, with_context: bool = True) -> dict:
    url = SITE_URL + page_name(f["slug"])
    instock = "https://schema.org/InStock"
    p = {"@type": "Product", "name": f["name"], "description": f"無料お試し版: {f['free']}。完全版: {f['full']}。",
         "image": SITE_URL + f"og/free-{f['slug']}.png", "url": url, "sku": f"booth-{f['id']}",
         "brand": {"@type": "Brand", "name": BRAND}, "category": "Excelテンプレート",
         "offers": [
             {"@type": "Offer", "name": "無料お試し版（1シート）", "price": "0", "priceCurrency": "JPY",
              "availability": instock, "url": url},
             {"@type": "Offer", "name": f"完全版（{DETAIL[f['slug']]['sheets']}シート）", "price": str(f["price"]),
              "priceCurrency": "JPY", "availability": instock, "url": f"https://minatoku8.booth.pm/items/{f['id']}",
              "seller": {"@type": "Organization", "name": BRAND}},
         ]}
    if with_context:
        p = {"@context": "https://schema.org", **p}
    return p


def product_ld(f: dict) -> str:
    return _ld(_product(f))


def howto_ld(name: str, desc: str, url: str, image: str, steps: list) -> str:
    return _ld({"@context": "https://schema.org", "@type": "HowTo", "name": name, "description": desc, "url": url,
                "image": image, "inLanguage": "ja",
                "tool": [{"@type": "HowToTool", "name": "Excel または グーグルスプレッドシート"}],
                "step": [{"@type": "HowToStep", "position": i + 1, "name": n, "text": t, "url": f"{url}#howto-{i + 1}"}
                         for i, (n, t) in enumerate(steps)]})


def index_free_section(docs: Path) -> str:
    """トップに置く「無料お試し版」の一覧（見える部分）と、Productの一覧・HowToの構造化データ。"""
    e = html.escape
    fs = [f for f in FREE_TRIALS if f["slug"] in DETAIL and (docs / "free" / f"{f['slug']}_free.xlsx").exists()]
    if not fs:
        return ""
    cards = "".join(
        f'<a class="card" href="{page_name(f["slug"])}"><b>{e(f["name"])} 無料版</b>'
        f'<span>{e(f["free"])}。完全版は{f["price"]:,}円。</span></a>' for f in fs)
    top_steps = [(n, t.replace("上のボタンから", "各ページのボタンから")) for n, t in HOWTO_STEPS]
    steps = "".join(f'<li id="howto-{i + 1}">{e(t)}</li>' for i, (_, t) in enumerate(top_steps))
    items = {"@context": "https://schema.org", "@type": "ItemList", "name": "副業シートの無料お試し版（Excel・登録不要）",
             "numberOfItems": len(fs),
             "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": _product(f, False)} for i, f in enumerate(fs)]}
    how = howto_ld("無料Excelテンプレートの使い方", "副業シートの無料お試し版をダウンロードして使い始めるまでの手順です。",
                   SITE_URL, SITE_URL + "og/index.png", top_steps)
    return ("<h2>副業シートの無料お試し版（Excel・登録不要）</h2>"
            f'<div class="cards">{cards}</div>'
            # 2026-12-01 今日やること311行目: トップにItemListが2つあり test_seo が落ちていた（ItemListは1ページ1つ）。
            # トップのItemListはページの一覧の方に任せ、ここでは出さない（items は使わない）
            f"<h3>無料テンプレートの使い方</h3><ol>{steps}</ol>\n" + how)


# 2026-12-01 今日やること自動26番: 無料版ページの「よくある質問」と FAQPage。
# 答えはページの比較表・使い方に見えている文（DETAIL・FREE_TRIALS・HOWTO_STEPS）だけで作る。
def free_faq_items(f: dict) -> list[tuple[str, str]]:
    d = DETAIL[f["slug"]]
    name, price = f["name"], f"{f['price']:,}円"
    return [
        (f"{name}の無料版は本当に無料ですか？",
         f"はい。無料版（Excel・1シート）は登録不要でダウンロードできます。{f['free']}。"),
        ("無料版と完全版の違いは何ですか？",
         f"無料版は1シート・{d['amount'][0]}、完全版（{price}）は{d['sheets']}シート・{d['amount'][1]}です。"
         f"完全版だけの機能: {'、'.join(d['only'])}。"),
        ("どのソフトで使えますか？",
         "無料版・完全版ともにExcelとグーグルスプレッドシートで使えます。" + HOWTO_STEPS[1][1]),
        ("ダウンロードしたあとの使い方は？",
         "".join(t for _, t in HOWTO_STEPS[1:])),
    ]


def free_faq_block(f: dict) -> str:
    e = html.escape
    items = free_faq_items(f)
    vis = '<section class="faq"><h2>よくある質問</h2>' + "".join(
        f"<details open><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in items) + "</section>"
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]}
    return vis + "\n" + _ld(ld) + "\n"


FREE_USE = {
    "ryoshusho": "確定申告に向けた経費の領収書の記録に",
    "seikyusho": "副業の請求書と入金の管理に",
    "zaiko": "物販副業の在庫の管理に",
    "fukugyo-jikyu": "副業の作業時間の記録に",
    "getsusho-mokuhyo": "副業の今月の売上の記録に",
    "hikaku-kiji": "ブログのアフィリエイトリンクの管理に",
    "jikanwari": "本業と副業の1週間の時間割づくりに",
    "sns-toukou": "SNS投稿の計画づくりに",
}


def build_free_pages(render, docs: Path, site_name: str) -> list[str]:
    names = []
    for f in FREE_TRIALS:
        if f["slug"] not in DETAIL or not (docs / "free" / f"{f['slug']}_free.xlsx").exists():
            print(f"[free_pages skip] {f['slug']}")
            continue
        n = page_name(f["slug"])
        # 2026-12-01 自動12番: 「〇〇 エクセル テンプレート 無料」で探す人向けに言い方をそろえる
        use = FREE_USE.get(f["slug"], "副業の管理に")
        render(docs / n, f"{f['name']} 無料テンプレート（Excel・登録不要）｜完全版との違い｜{site_name}",
               f"{f['name']}の無料テンプレート（Excel・1シート）を登録不要でダウンロードできます。{use}使えます。完全版（{f['price']:,}円・{DETAIL[f['slug']]['sheets']}シート）との違いも比較表で説明します。",
               render_body(f))
        names.append(n)
    return names


def ensure_css(docs: Path) -> None:
    css = docs / "style.css"
    t = css.read_text(encoding="utf-8")
    if ".cmp-table{" not in t:
        t += CSS
    if ".demo-gif{" not in t:
        t += "\n" + DEMO_CSS + "\n"
    if ".gif-buy" not in t:  # 12/01 自動42番: ガイドのGIFつき購入ボックス
        t += GIF_BUY_CSS
    css.write_text(t, encoding="utf-8")


GIF_BUY_CSS = (".gif-buy .demo-gif{margin:10px 0}.gif-buy .buy{display:flex;flex-wrap:wrap;gap:12px;align-items:center}"
               ".gif-buy .buy-btn{display:inline-block;background:#e8590c;color:#fff;font-weight:700;padding:10px 18px;"
               "border-radius:8px;text-decoration:none}.gif-buy .buy-btn:hover{background:#c94a06}\n")


def main():
    import build
    names = build_free_pages(build.render, DOCS, build.CFG["site_name"])
    ensure_css(DOCS)
    from seo_audit import audit_all_docs_html, generate_sitemap_and_robots
    audit_all_docs_html()
    r = generate_sitemap_and_robots(DOCS)
    print("作ったページ:", names)
    print("sitemap:", r)


if __name__ == "__main__":
    main()
