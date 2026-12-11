# 2026-12-11 今日やること5802: Search Console未登録3ページへ人気ページから関連リンクを1か所ずつ
import shutil
D="docs/"; M="<!--inlink-t5802-->"
CSS="<style>.inlink5802{margin:28px 0 20px;padding:14px 16px;border:1px solid #d9dfe6;border-left:5px solid #2f5d50;border-radius:10px;background:#f6f8f5}.inlink5802 .il-k{display:block;font-size:.76rem;font-weight:700;color:#2f5d50;letter-spacing:.04em;margin-bottom:4px}.inlink5802 a{font-weight:700;line-height:1.5}.inlink5802 p{margin:4px 0 0;font-size:.86rem;color:#4f5a55;line-height:1.6}</style>"
def box(href,title,desc,kicker):
    return (M+CSS+f'<aside class="inlink5802" data-pos="inlink-t5802"><span class="il-k">{kicker}</span>'
            f'<a href="{href}">{title} →</a><p>{desc}</p></aside><!--/inlink-t5802-->\n')
JOBS=[("denki-mofu.html","<!--kaimono-cta-->",box("bousai-set.html","防災セット 2人用 おすすめ5選｜非常食・簡易トイレつき","冬の停電に備えて、電気毛布が使えないときの防寒と非常食・簡易トイレをまとめて見直せます。","あわせて見直したい冬の備え")),
      ("furusato.html","<!--kaimono-cta-->",box("fukugyou-kakutei-excel-matome.html","副業の確定申告準備 Excelテンプレまとめ｜帳簿・領収書・時給","副業がある人は、ふるさと納税のワンストップ特例が使えず確定申告が必要です。申告準備の表を3つにまとめました。","ふるさと納税のあとは確定申告の準備")),
      ("index.html",'<span class="tj-h">関連ガイド（先に読むと選びやすい）</span><ul>',M+'<li><a href="excel-kakeibo-template-osusume-hikaku.html">Excel家計簿テンプレート おすすめ比較</a></li>')]
for f,a,ins in JOBS:
    p=D+f; s=open(p,encoding="utf-8").read()
    if M in s: print("skip",f); continue
    assert s.count(a)==1,(f,s.count(a))
    shutil.copy(p,D+"_bak_20261211_t5802_"+f)
    s=s.replace(a,(a+ins) if f=="index.html" else (ins+a),1); open(p,"w",encoding="utf-8",newline="").write(s); print("ok",f)
