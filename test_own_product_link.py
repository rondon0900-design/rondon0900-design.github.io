# -*- coding: utf-8 -*-
"""ガイドから自作商品への案内（2026-11-24 販売改善）。リンク先の商品ID・自作と分かる表記・できないことの明記を確かめる。"""
import guides


def test_furusato_guide_links_own_product():
    g = next(x for x in guides.GUIDES if x["slug"] == "furusato")
    body = guides.render_guide_body(g, "ふるさと納税")
    assert "https://minatoku8.booth.pm/items/9209858" in body
    assert "運営者が作った商品" in body          # 自作の商品だと分かる
    assert "上限額そのものは計算しません" in body  # 備わっていない機能を書かない
    assert body.count("booth.pm/items/9209858") == 1  # 本文の案内と末尾の枠で同じ商品を重ねない


def test_oosouji_guide_links_cleaning_checklist():
    g = next(x for x in guides.GUIDES if x["slug"] == "oosouji")
    body = guides.render_guide_body(g, "ロボット掃除機")
    assert "https://minatoku8.booth.pm/items/9189423" in body and "運営者が作った商品" in body
    # 見出しがふるさと納税のまま使い回されていない（12/01 関連ガイドのカード本文に「寄附」が入るようになったので見出しだけ見る）
    import re
    assert not any("寄附" in h for h in re.findall(r"<h[1-4][^>]*>(.*?)</h[1-4]>", body, re.S))
    assert body.count("booth.pm/items/9189423") == 1


def test_every_guide_ends_with_own_tools_box():
    # 2026-12-01: 全ガイドの末尾に utm 付きのBOOTH案内枠と一覧リンクがある
    for g in guides.GUIDES:
        body = guides.render_guide_body(g, "x")
        import re
        # 12/01 ガイドの最後に HowTo の構造化データ（<script>）がつくようになったので、それを除いて見る
        tail = re.sub(r"(\s*<script[^>]*>.*?</script>\s*)+$", "", body[body.rindex('<div class="own-tools">'):], flags=re.S)
        assert f"utm_campaign=guide_{g['slug']}" in tail
        assert 'href="templates.html"' in tail
        # 12/01 ガイドの最後に「よくある質問」と構造化データが足されたので、案内枠のあとに見出しつきの本文が続かないことだけ見る
        # （12/01 今日やること308行目で「関連ガイド」も足された）
        after = re.findall(r"<h2[^>]*>(.*?)</h2>", tail)[1:]
        assert all(h in ("関連ガイド", "よくある質問") or "運営者が作った" in h for h in after), (g["slug"], after)
