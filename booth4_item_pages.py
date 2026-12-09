# -*- coding: utf-8 -*-
"""booth4_item_pages.py  閲覧が多いBOOTH3商品（副業の収支シート・領収書整理・収支帳簿）の悩み別紹介ページ（docs/item-<slug>.html）
2026-12-10 今日やること3433番。中身・価格は 2026-12-10 に booth.pm/ja/items/<id>.json で確かめた説明文にあることだけ。
python booth4_item_pages.py   で docs に3ページを作り、sitemap.xml に追記する（build.py 全体は動かさない）"""
import html, json, re, shutil, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent
DOCS = ROOT / "docs"
TMP = ROOT.parent / "tmp" / "b4"
SITE = "https://rondon0900-design.github.io/"
SOFT = "Excel（Microsoft 365 / 2019以降）、Googleスプレッドシート。マクロなし"
G = ["kakutei-shinkoku-fukugyou", "fukugyou-20man-hayamihyou", "fukugyou-kakutei-calendar"]
ITEMS = [
 {"slug": "fukugyou-jikyu-shuushi", "id": "9234108", "price": 980, "name": "副業の収支シート（時給・利益・税金の取り置き）",
  "pain": "副業の時給が、実際いくらなのか分からない",
  "seo_title": "副業の時給はいくら？売上・経費・作業時間から自動で出すExcelシート",
  "seo_desc": "副業の売上はあるのに、かけた時間に見合うのか分からない人へ。売上・経費・作業時間を入れると実質時給と利益が自動で出るExcelの収支シート（BOOTH 980円）。",
  "lead": "売上はあるのに、かけた時間に見合っているのか分からない。そんな悩みには、売上・経費・作業時間を入れて「実質時給」を出すのが近道です。"
          "たとえば売上30,000円・経費5,000円・作業20時間の月なら、実質時給は1,250円。続ける案件と見直す案件を、数字で選べます。",
  "why": ["売上の金額だけを見ていると、作業に何時間かかったかが抜けて、割に合わない案件に気づけません。",
          "実質時給は「（売上－経費）÷作業時間」で見ると比べやすくなります。案件ごとに出すと、減らす案件を決めやすくなります。",
          "会社の年末調整では副業の所得は精算されません。税金の分を使ってしまわないよう、毎月分けておく目安も要ります。"],
  "who": ["売上はあるのに、かけた時間に見合っているのか分からない人", "いくつかの案件のうち、どれを減らすか決めたい人", "税金の分まで使ってしまわないよう、毎月分けておきたい人"],
  "can": ["作業ログ（日付・案件・作業時間・売上）を入れるだけで、月ごとの売上・経費・利益・作業時間・実質時給を自動集計",
          "案件ごとの時給（売上÷作業時間）を出し、目標の時給を下回る案件に「見直し」、上回る案件に「割に合う」を表示",
          "利益を「税金の取り置き・生活費・再投資」に、決めた割合で自動で振り分け",
          "家の固定費を副業の利益でどれだけまかなえたかを月ごとに表示",
          "予定の案件と時間から、来月の売上の見込みを計算",
          "確定申告の準備まとめ（1年の所得、20万円の目安、科目別の経費、チェックリスト）"],
  "steps": [("設定する", "「設定」に目標の時給と、利益を分ける割合を入れます。"), ("案件を登録する", "「案件別」に案件の名前を入れます（20件まで）。"),
            ("毎日入れる", "作業した日に「作業ログ」へ、経費が出たら「経費」へ1行ずつ入れます。あとの集計は自動です。")],
  "contents": "xlsxファイル1点（ZIP圧縮）。8シート：使い方／設定／作業ログ（500行）／経費（300行）／月次まとめ／案件別（20件）／来月予測／確定申告の準備。1つのファイルで1年分です",
  "caution": "作業時間は手で入れます（時間を計る機能はありません）。税金の取り置きと申告の目安は参考です。申告の要否や税額は、税務署・税理士にご確認ください。",
  "faq": [("実質時給はどう計算されますか？", "案件ごとの売上を作業時間で割った時給を出し、目標の時給と比べて「見直し」「割に合う」を表示します。"),
          ("無料で試せますか？", "ブラウザだけで使える無料版（副業の時給計算シート）があり、BOOTHの商品ページから開けます。登録は要らず、開いたら「ファイル」→「コピーを作成」で使えます。"),
          ("来年も使えますか？", "1つのファイルで1年分（1月〜12月）です。次の年は、入力前のファイルをコピーして使えます。")]},
 {"slug": "ryoshusho-seiri-excel", "id": "9258921", "price": 680, "name": "領収書整理 エクセルテンプレート",
  "pain": "レシート・領収書がたまって、確定申告の前に探し回る",
  "seo_title": "領収書・レシートの整理をExcelで｜科目別・月別に自動集計して保管番号もつく",
  "seo_desc": "副業のレシートが箱や財布にたまったままの人へ。1枚1行で入れるだけで科目別・月別の経費が自動集計され、保管番号もつくExcelテンプレート（BOOTH 680円）。",
  "lead": "確定申告の時期になってから、レシートの山を前に探し回らないためのシートです。"
          "領収書・レシートを1枚＝1行で入れるだけで、科目別・月別の経費が自動でまとまり、書類ごとに保管番号がつきます。",
  "why": ["レシートを箱や財布に入れたままだと、申告前に科目ごとの集計を急いですることになります。",
          "紙の領収書に保管番号を書いておけば、あとで1枚ずつ探せます。メールで届いた領収書と紙が混ざっても、保管場所で分けられます。",
          "家と共用の支払い（スマホ代・家賃など）は、事業の割合を決めて記録しておくと、経費にする額を迷わず出せます。"],
  "who": ["副業の領収書やレシートを、とりあえず箱や財布に入れたままの人", "確定申告の前に、どの科目にいくら使ったかを急いで集計している人",
          "スマホ代や家賃など、家と共用の支払いをどう分けて記録するか迷う人", "メールで届いた領収書と紙のレシートが混ざって、どこにあるか分からなくなる人"],
  "can": ["領収書記録（500行）：日付・支払先・内容・科目・支払い方法・金額・書類の種類・保管場所を1行ずつ入れる。科目などはリストから選ぶ",
          "事業の割合：家と共用のものは「50%」のように入れると、経費にする額を自動計算（空欄なら100%）",
          "保管番号：月ごとの通し番号（例 03-005）が自動でつく",
          "入れ忘れチェック：日付・金額・科目・書類・保管場所が抜けている行に「科目なし」「書類なし」などと色つきで表示",
          "科目別まとめ：15科目×12か月の経費にする額と、年間の合計・件数・割合",
          "月まとめ：月ごとの件数・支払った金額・経費にする額と、「整理済み」「あと○件」の表示",
          "確定申告チェック：直す行の数を自動で数え、申告前に確かめること8項目を「済／まだ」で管理"],
  "steps": [("設定する", "「設定」で科目などを確かめます。"), ("1枚1行で入れる", "領収書を受け取った日に、「領収書記録」へ1行入れます。"),
            ("番号を書く", "出てきた保管番号を紙の領収書に書いて、保管場所にしまいます。")],
  "contents": "xlsxファイル1点（ZIP圧縮）。6シート：使い方／設定／領収書記録（500行）／科目別まとめ／月まとめ／確定申告チェック",
  "caution": "税額や申告の要否を判定するものではありません。最終的な確認は税務署か税理士にお願いします。",
  "faq": [("紙とメールの領収書が混ざっても使えますか？", "書類の種類と保管場所を1行ごとに入れるので、どこにあるかを探せます。"),
          ("共用の支払いはどう記録しますか？", "「50%」のように事業の割合を入れると、経費にする額を自動で計算します。空欄なら100%です。"),
          ("何件まで入れられますか？", "領収書記録に500行まで入力できます。")]},
 {"slug": "fukugyou-choubo-excel", "id": "9258948", "price": 680, "name": "収支帳簿 エクセルテンプレート",
  "pain": "副業の帳簿のつけ方・家事按分が分からない",
  "seo_title": "副業の帳簿をExcelでつける｜勘定科目別の集計と家事按分を自動計算",
  "seo_desc": "副業・フリーランスの帳簿のつけ方に迷う人へ。売上と経費を1行ずつ入れると月ごとの利益と勘定科目別の年間合計、家事按分も自動で出るExcel帳簿（BOOTH 680円）。",
  "lead": "副業・フリーランスの帳簿を、エクセルで。売上と経費を1行ずつ入れるだけで、月ごとの利益と、確定申告書に写す勘定科目別の年間合計が自動で出ます。"
          "自宅の家賃や通信費も、設定した按分率で事業の分だけ自動で計算します。",
  "why": ["帳簿は、売上と経費を日々1行ずつ記録しておけば、申告前の作業がほとんど要らなくなります。",
          "自宅の家賃や通信費は、事業で使った分だけを経費にする「家事按分」が要ります。科目ごとに按分率を決めておくと毎回迷いません。",
          "勘定科目ごとの年間合計があれば、確定申告書へそのまま転記できます。"],
  "who": ["会社員の副業、個人事業主1年目の人", "せどり・ライター・デザイナーなど、取引先からの入金をまとめて管理したい人", "確定申告の時期に、領収書と通帳をひっくり返したくない人"],
  "can": ["売上台帳：売上金額から手数料を引いた入金額を自動計算、入金日と入金状況も記録",
          "経費台帳：勘定科目を選ぶと按分率が自動で入り、経費に計上する額を自動計算",
          "設定：勘定科目ごとの家事按分率（%）を自分で決められる",
          "月次集計：月ごとの売上・経費・利益・累計利益と、確定申告の目安",
          "科目別集計：勘定科目ごとの年間合計（確定申告書への転記用）"],
  "steps": [("按分率を決める", "「設定」で勘定科目ごとの家事按分率を決めます。"), ("1行ずつ入れる", "売上は「売上」へ、経費は「経費」へ、500行まで1行ずつ入れます。"),
            ("年間合計を写す", "「科目別集計」の年間合計を確定申告書へ写します。")],
  "contents": "xlsxファイル1点（ZIP圧縮）。6シート：使い方／設定／売上（500行）／経費（500行）／月次集計／科目別集計",
  "caution": "税額や申告の要否を判定するものではありません。最終的な確認は税務署か税理士にお願いします。",
  "faq": [("家事按分の率は変えられますか？", "「設定」で勘定科目ごとの按分率（%）を自分で決められます。"),
          ("売上の手数料はどう扱いますか？", "売上台帳で、売上金額から手数料を引いた入金額を自動で計算します。"),
          ("何行まで入力できますか？", "売上・経費それぞれ500行までです。")]},
]
e = html.escape
def url(i, c): return f"https://minatoku8.booth.pm/items/{i}?utm_source=github_pages&utm_medium=web&utm_campaign=item_page&utm_content={c}"
def ld(o): return '<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + "</script>"
def body(it):
    from guide_faq import breadcrumb
    pn = f"item-{it['slug']}.html"; price = f"{it['price']:,}円"
    btn = lambda p: f'<a class="btn" href="{e(url(it["id"], it["slug"] + "_" + p))}" target="_blank" rel="noopener">BOOTHで購入ページを見る（{price}）</a>'
    others = "".join(f'<li><a href="item-{o["slug"]}.html">{e(o["name"])}（{o["price"]:,}円）</a>（悩み：{e(o["pain"])}）</li>' for o in ITEMS if o is not it)
    faq = [(q, a) for q, a in it["faq"]]
    return (breadcrumb([("ホーム", "index.html"), ("自作テンプレート", "templates.html"), (it["name"], pn)]) + "\n"
        f"<h1>{e(it['pain'])}：{e(it['name'])}【Excel・Googleスプレッドシート】</h1>"
        '<div class="item-hero">'
        f'<img src="img/booth/{it["slug"]}.png" alt="{e(it["name"])}の商品画像" width="600" height="600" loading="lazy">'
        f'<div class="item-buy"><p class="lead">{e(it["lead"])}</p><p class="price-big">{price}（BOOTH・ダウンロード販売）</p>{btn("top")}</div></div>'
        "<h2>こんなお悩みはありませんか</h2><ul>" + "".join(f"<li>{e(x)}</li>" for x in it["who"]) + "</ul>"
        "<h2>悩みの原因と、整えておくこと</h2><ul>" + "".join(f"<li>{e(x)}</li>" for x in it["why"]) + "</ul>"
        "<h2>このシートでできること</h2><ul>" + "".join(f"<li>{e(x)}</li>" for x in it["can"]) + "</ul>"
        "<h2>使い方</h2><ol>" + "".join(f"<li><b>{e(n)}</b>：{e(t)}</li>" for n, t in it["steps"]) + "</ol>"
        "<h2>お届けするもの・使えるソフト</h2><ul>"
        f"<li>内容: {e(it['contents'])}</li><li>使えるソフト: {e(SOFT)}</li>"
        "<li>ダウンロード商品のため、購入後の返品・交換はできません。データの再配布・再販売はできません。</li></ul>"
        f'<p class="note">※{e(it["caution"])}</p>'
        '<section class="faq" id="faq"><h2>購入前のよくある質問</h2>' + "".join(f"<details open><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in faq) + "</section>\n"
        + ld({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]})
        + f'<div class="free-cta">{btn("bottom")}</div>'
        + __import__("hub_links").item_hub_html({"guides": G, "compare": ("kaikei-soft.html", "クラウド会計ソフト3社の比較")})
        + "<h2>ほかの副業向けの表</h2><ul>" + others + '<li><a href="templates.html">自作テンプレートの一覧（無料版あり）</a></li></ul>'
        '<p class="note">※当サイト運営者が販売している商品です。価格は2026年12月10日にBOOTHの商品ページで確認したものです。最新の内容はBOOTHの商品ページでご確認ください。</p>\n'
        + ld({"@context": "https://schema.org", "@type": "Product", "name": it["name"], "description": it["lead"], "image": SITE + f"img/booth/{it['slug']}.png",
              "url": SITE + pn, "sku": f"booth-{it['id']}", "brand": {"@type": "Brand", "name": "minatoku8"}, "category": "Excelテンプレート",
              "offers": {"@type": "Offer", "price": str(it["price"]), "priceCurrency": "JPY", "availability": "https://schema.org/InStock",
                         "url": f"https://minatoku8.booth.pm/items/{it['id']}", "seller": {"@type": "Organization", "name": "minatoku8"}}}))
def main():
    sys.path.insert(0, str(ROOT))
    import build
    from PIL import Image
    from booth_item_pages import ensure_css
    ensure_css(DOCS)
    sm = DOCS / "sitemap.xml"; t = sm.read_text(encoding="utf-8")
    (DOCS / "img" / "booth").mkdir(parents=True, exist_ok=True)
    for it in ITEMS:
        dst = DOCS / "img" / "booth" / f"{it['slug']}.png"
        if not dst.exists():
            im = Image.open(TMP / f"{it['id']}.jpg").convert("RGB"); im.thumbnail((600, 600)); im.save(dst, optimize=True)
        pn = f"item-{it['slug']}.html"
        build.render(DOCS / pn, f"{it['seo_title']}｜{build.CFG['site_name']}", it["seo_desc"], body(it))
        loc = SITE + pn
        if loc not in t:
            t = t.replace("</urlset>", f"  <url><loc>{loc}</loc><lastmod>2026-12-10</lastmod><changefreq>weekly</changefreq><priority>0.8</priority></url>\n</urlset>")
        print(pn)
    sm.write_text(t, encoding="utf-8")
if __name__ == "__main__":
    main()
