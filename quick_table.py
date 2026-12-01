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
.quick-table th,.quick-table td{border:1px solid #e3e3e3;padding:8px;text-align:left;vertical-align:top}
.quick-table thead th{background:#f3f3f3}.quick-table .qt-btn{display:inline-block;background:#bf0000;color:#fff;border-radius:14px;padding:4px 10px;font-size:.8rem;text-decoration:none;white-space:nowrap}
"""


def quick_html(slug: str, kw: str, items: list, live: bool) -> str:
    if slug not in TOP5 or not items:
        return ""
    e = html.escape
    checks = "".join(f'<li><label><input type="checkbox"> {e(c)}</label></li>' for c in CHECKS.get(slug, []))
    rows = []
    for i, it in enumerate(items, 1):
        price = it.get("price")
        p = (f"約{price:,}円（目安）" if it.get("price_is_estimate") else f"{price:,}円") if isinstance(price, int) and price > 0 else "販売ページで確認"
        rev = f"★{e(str(it.get('review')))}（{it['reviews']:,}件）" if it.get("reviews") else "―"
        no = f"第{i}位" if live else f"候補{i}"
        rows.append(f'<tr><th>{no}</th><td>{e(it.get("name", ""))}</td><td>{p}</td><td>{rev}</td><td>{e(it.get("shop") or "")}</td>'
                    f'<td data-pos="table-{i}"><a class="qt-btn" href="{e(it.get("url", ""))}" rel="sponsored noopener" target="_blank">楽天で見る</a></td></tr>')
    return (f'<div class="quick-check"><h2>{e(kw)}の選び方チェック表</h2>'
            f'<p>買う前に、当てはまるものにチェックを入れてみてください（チェックはこの画面の中だけで、どこにも送られません）。</p>'
            f'<ul>{checks}</ul></div>'
            f'<h2>{e(kw)}の比較早見表</h2><p>上のおすすめを1つの表にまとめました。価格・評価は掲載時点のもので、変わることがあります。</p>'
            f'<div class="quick-table-wrap"><table class="quick-table"><thead><tr><th></th><th>商品</th><th>価格</th><th>評価</th><th>取扱</th><th></th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div>')
