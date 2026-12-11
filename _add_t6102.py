import re,shutil
pages=['guide-furusato-shimekiri','guide-nenmatsu-chousei','guide-nenmatsu-iryouhi-keisan','guide-nenmatsu-junbi','guide-nenmatsu-nenshi-kakutei-checklist','guide-nenmatsu-okane-tetsuzuki']
items=[('9209858','ふるさと納税 管理表2026（300円）','寄附先と金額を入れると、ワンストップ特例の5自治体判定と申請書の1月10日締切までの残り日数が出ます。'),
('9258921','領収書・レシート整理シート（680円）','レシートを1枚1行で入れるだけで、科目別・月別の経費が自動で集計されます。'),
('9234108','副業の時給が見える収支シート（980円）','売上・経費・作業時間を入れると、副業の実質時給・利益・税金の取り置き額が出ます。')]
css='<style>.t6102{border:1px solid #d9cfb8;border-top:4px solid #1f4e5f;background:#f7fafb;border-radius:10px;padding:16px 18px;margin:32px 0 24px}.t6102 .t6102-pr{display:inline-block;font-size:.72rem;font-weight:700;color:#1f4e5f;border:1px solid #1f4e5f;border-radius:4px;padding:0 6px;margin-right:6px}.t6102 h2{font-size:1.05rem;margin:8px 0 6px;border:0;padding:0}.t6102 ol{margin:0;padding:0;list-style:none;counter-reset:t}.t6102 li{counter-increment:t;padding:10px 0 10px 2.2em;border-top:1px dashed #cfdde2;position:relative;line-height:1.7}.t6102 li:before{content:counter(t);position:absolute;left:0;top:10px;width:1.6em;height:1.6em;border-radius:50%;background:#1f4e5f;color:#fff;font-size:.8rem;text-align:center;line-height:1.6em}.t6102 a{font-weight:700;color:#1f4e5f}.t6102 li span{display:block;font-size:.92rem;color:#444}</style>'
for p in pages:
    f=f'docs/{p}.html'; s=open(f,encoding='utf-8').read()
    if 'booth-trio-t6102' in s: print('skip',p); continue
    camp='booth_'+p.replace('-','_')
    lis=''.join(f'<li><a href="https://minatoku8.booth.pm/items/{i}?utm_source=github_pages&amp;utm_medium=web&amp;utm_campaign={camp}&amp;utm_content=t6102_trio_{i}" target="_blank" rel="noopener sponsored">{t}</a><span>{d}</span></li>' for i,t,d in items)
    box=f'<!--booth-trio-t6102-->{css}<section class="t6102" data-pos="booth-trio" aria-label="年末年始によく見られている記録シート"><span class="t6102-pr">PR</span><small>このサイトの運営者が作った商品です（BOOTH）</small><h2>年末年始の手続きで、よく見られている記録シート</h2><ol>{lis}</ol></section><!--/booth-trio-t6102-->\n'
    shutil.copy(f,f'docs/_bak_20261211_t6102_{p}.html')
    assert s.count('</main>')==1
    s=s.replace('</main>',box+'</main>'); open(f,'w',encoding='utf-8').write(s); print('added',p)
