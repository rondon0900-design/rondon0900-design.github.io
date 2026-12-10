# -*- coding: utf-8 -*-
"""ガイドから自作商品への案内（2026-11-24 販売改善）。リンク先の商品ID・自作と分かる表記・できないことの明記を確かめる。"""
import re
import guides


def test_furusato_guide_links_own_product():
    g = next(x for x in guides.GUIDES if x["slug"] == "furusato")
    body = guides.render_guide_body(g, "ふるさと納税")
    assert "https://minatoku8.booth.pm/items/9209858" in body
    assert "運営者が作った商品" in body          # 自作の商品だと分かる
    assert "上限額そのものは計算しません" in body  # 備わっていない機能を書かない
    # 本文の案内と末尾の枠で同じ商品を重ねない（12/02 自動97の冒頭ボタン weak_booth は別に数える）
    assert body.count("booth.pm/items/9209858") - body.count("utm_content=weak_booth_9209858") - body.count("utm_content=today3_booth_9209858") - body.count("utm_content=srchq_booth_9209858") - body.count("utm_content=edgebtn_top_booth_9209858") - body.count("utm_content=edgebtn_end_booth_9209858") == 1


def test_oosouji_guide_links_cleaning_checklist():
    g = next(x for x in guides.GUIDES if x["slug"] == "oosouji")
    body = guides.render_guide_body(g, "ロボット掃除機")
    assert "https://minatoku8.booth.pm/items/9189423" in body and "運営者が作った商品" in body
    # 見出しがふるさと納税のまま使い回されていない（12/01 関連ガイドのカード本文に「寄附」が入るようになったので見出しだけ見る）
    import re
    assert not any("寄附" in h for h in re.findall(r"<h[1-4][^>]*>(.*?)</h[1-4]>", body, re.S))
    assert body.count("booth.pm/items/9189423") - body.count("utm_content=weak_booth_9189423") - body.count("utm_content=today3_booth_9189423") - body.count("utm_content=srchq_booth_9189423") - body.count("utm_content=edgebtn_top_booth_9189423") - body.count("utm_content=edgebtn_end_booth_9189423") == 1  # 12/02 自動97の冒頭ボタンは別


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
        # （12/02 自動45で年末年始ガイド上位5本に「無料: 年末年始のお金 3分チェック表」の枠を足した）
        assert all(h in ("関連ガイド", "よくある質問") or "運営者が作った" in h or h.startswith("無料: 年末年始のお金")
                   for h in after), (g["slug"], after)


def test_nenmatsu_top5_top_has_booth_button():
    # 2026-12-02 自動46: 上位5本の冒頭（結論より前）に utm 付きBOOTHボタンが1つ。ほかのガイドには出ない
    for g in guides.GUIDES:
        body = guides.render_guide_body(g, "x")
        if g["slug"] in guides.NENMATSU_TOP5:
            assert body.count('data-pos="top-booth"') == 1
            top = body[:_concl_pos(body)]
            # 2026-12-02 自動73: 冒頭は「この記事向けの1商品」ボタンが1つだけ（BOOTHかnote、utm_content=top_pick1_<ID>）
            assert "この記事向けの1商品" in top and top.count('class="tb-btn') == 1
            assert re.search(r'href="https://(minatoku8\.booth\.pm/items/\d+|note\.com/kamendanshi/n/n\w+)\?', top)
            assert f"utm_campaign=guide_{g['slug']}&amp;utm_content=top_pick1_" in top
        elif g["slug"] in guides.WEAK_LINK_PICKS:  # 2026-12-02 自動97: 弱いガイドの冒頭にも weak_ のutm付きボタン枠が1つ
            assert body.count('data-pos="top-booth"') == 1 and "utm_content=weak_" in body
        else:
            assert 'data-pos="top-booth"' not in body


def test_nenmatsu_top5_end_has_pdf_and_booth():
    # 2026-12-02 自動45: 年末年始ガイド上位5本の末尾（関連ガイドの前）に無料PDFとBOOTHの導線が同じ形で入る
    for slug in guides.NENMATSU_TOP5:
        g = next(x for x in guides.GUIDES if x["slug"] == slug)
        body = guides.render_guide_body(g, "x")
        box = body[body.index('data-pos="check-pdf"'):body.index('<h2 class="rel-h">')]
        assert 'href="files/nenmatsu-3min-check.pdf"' in box
        assert "booth.pm/items/9209858" in box and f"utm_content=guide-{slug}-cta_a" in box
        assert body.count('data-pos="check-pdf"') == 1


def test_nenmatsu_top5_has_paid_note():
    # 2026-12-02 自動50: 上位5本すべてに有料note（年末年始のお金の手続きチェックリスト）の案内が1つ
    import promo_box
    for slug in guides.NENMATSU_TOP5:
        h = promo_box.promo_html(f"guide-{slug}")
        assert h.count("note.com/kamendanshi/n/n2747ec040d7e") == 1, slug
        assert f"utm_content=guide-{slug}" in h


def test_nenmatsu_top10_today3_box():
    # 2026-12-02 自動104: 年末年始ガイド上位10本の冒頭に「今日やる3つ」（3行・本文の見出しへのリンク・BOOTH/noteのutm付きリンク）
    assert len(guides.TODAY3) == 10
    for slug in guides.TODAY3:
        g = next(x for x in guides.GUIDES if x["slug"] == slug)
        body = guides.render_guide_body(g, "x")
        assert body.count('id="today3"') == 1, slug
        box = body[body.index('id="today3"'):]
        box = box[:box.index("</div>")]
        assert box.count("<li>") == 3, slug
        for a in __import__("re").findall(r'href="#(step-\d+)"', box):
            assert f'id="{a}"' in body, (slug, a)
        assert f"utm_campaign=guide_{slug}&amp;utm_content=today3_booth_" in box, slug
        assert f"utm_campaign=guide_{slug}&amp;utm_content=today3_note_" in box, slug
        assert body.index('id="today3"') < _concl_pos(body), slug


def _concl_pos(body):
    # 2026-12-02 自動115: CONCL3 の3本は「先に結論」を出さないので、本文の最初の見出しを境にする
    return body.index('id="conclusion"') if 'id="conclusion"' in body else body.index('<h2 id="step-1"')


def test_concl3_top3():
    # 2026-12-02 自動115: BOOTH・note導線の多い年末年始3本の冒頭（リード文の直後）に「この記事の結論」3行。結論は1つだけ
    assert len(guides.CONCL3) == 3
    for g in guides.GUIDES:
        body = guides.render_guide_body(g, "x")
        if g["slug"] in guides.CONCL3:
            assert body.count('id="concl3"') == 1 and 'id="conclusion"' not in body, g["slug"]
            assert body.index('class="lead"') < body.index('id="concl3"') < body.index('data-pos="top-booth"' if 'data-pos="top-booth"' in body else 'id="today3"')
            box = body[body.index('id="concl3"'):]
            box = box[:box.index("</div>")]
            assert "この記事の結論" in box and box.count("<li>") == 3, g["slug"]
            assert "utm_content=concl3_booth_" in box and "utm_content=concl3_note_" in box, g["slug"]
        else:
            assert 'id="concl3"' not in body


def test_dec_table_top3():
    # 2026-12-02 自動120: 上位3本（CONCL3と同じ）に「12月中に済ませる手続き」早見表＋BOOTH・noteの案内ボタン。ほかのガイドには出さない
    assert set(guides.DEC_TABLE) == set(guides.CONCL3)
    for g in guides.GUIDES:
        body = guides.render_guide_body(g, "x")
        if g["slug"] in guides.DEC_TABLE:
            assert body.count('id="dectbl"') == 1, g["slug"]
            assert body.index('id="today3"') < body.index('id="dectbl"') < body.index('<h2 id="step-1"'), g["slug"]
            box = body[body.index('id="dectbl"'):body.index('<h2 id="step-1"')]
            assert "12月中に済ませる手続き" in box and box.count("<tr>") == len(guides.DEC_TABLE[g["slug"]]) + 1
            assert 'utm_content=dec_booth_' in box and 'utm_content=dec_note_' in box and box.count('<a class="dt-btn') == 2
        else:
            assert 'id="dectbl"' not in body
    assert "/*concl3top*/" in guides.CONCL3_CSS and "/*dectbl*/" in guides.DEC_TABLE_CSS


def test_mid2_booth_top3():
    # 2026-12-02 自動124: 上位3本（CONCL3）の本文途中（step-1 と まとめ の間）にBOOTH導線が1か所。中ほどの枠と商品を重ねない
    assert set(guides.MID2_BOOTH) == set(guides.CONCL3)
    for g in guides.GUIDES:
        body = guides.render_guide_body(g, "x")
        if g["slug"] in guides.MID2_BOOTH:
            bid = guides.MID2_BOOTH[g["slug"]][0]
            assert body.count('data-pos="mid2-booth"') == 1, g["slug"]
            pos = body.index('data-pos="mid2-booth"')
            assert body.index('<h2 id="step-1"') < pos < body.index(f'<h2 id="step-{len(g["sections"])}"'), g["slug"]
            assert f"utm_campaign=guide_{g['slug']}&amp;utm_content=mid2_booth_{bid}" in body
            assert bid != guides.mid_pick_id(g)
        else:
            assert 'data-pos="mid2-booth"' not in body
    assert "/*mid2*/" in guides.MID2_CSS


def test_nenmatsu_top10_edge_buttons():
    # 2026-12-02 自動121: 上位10本の末尾にBOOTH・noteボタン、冒頭の弱い3本にもボタン
    for slug in guides.TODAY3:
        g = next(x for x in guides.GUIDES if x["slug"] == slug)
        body = guides.render_guide_body(g, "x")
        end = body[body.index('id="edgebtn-end"'):]
        assert f"utm_campaign=guide_{slug}&amp;utm_content=edgebtn_end_booth_" in end, slug
        assert f"utm_campaign=guide_{slug}&amp;utm_content=edgebtn_end_note_" in end, slug
        assert body.index('id="next2"') < body.index('id="edgebtn-end"') < body.index("よくある質問"), slug
        if slug in guides.EDGE_BTN_TOP:
            assert body.index('id="edgebtn-top"') < body.index('<h2 id="step-1"'), slug
        else:
            assert 'id="edgebtn-top"' not in body, slug
