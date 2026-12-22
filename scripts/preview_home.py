import re,base64
from pathlib import Path
R=Path('.');O=Path.home()/'Desktop/ditto!/output/landing-simple-1223';M={'webp':'image/webp','svg':'image/svg+xml','woff2':'font/woff2','png':'image/png'}
uri=lambda p:f"data:{M[p.split('.')[-1]]};base64,"+base64.b64encode((R/p.lstrip('/')).read_bytes()).decode()
css=re.sub(r'url\((/assets/[^)]+)\)',lambda m:f"url({uri(m[1])})",(R/'assets/home/home.css').read_text())
# 메뉴 그림은 누를 때 바뀌므로 파일 이름 대신 그림 자체를 넣는다
js=(R/'assets/home/home.js').read_text().replace("$('source', pic).srcset = a.dataset.img.replace('.webp', '-narrow.webp');","$('source', pic).srcset = a.dataset.nar;")
for src,n in (('index.html','미리보기_한국어.html'),('en/index.html','미리보기_영어.html')):
    s=(R/src).read_text()
    s=re.sub(r'<script async src="https://www.google[\s\S]*?</script><script>[\s\S]*?</script>','',s); s=re.sub(r'<script src="/assets/web-count.js"[^>]*></script>|<link rel="preload"[^>]*>|<link rel="(?:icon|apple-touch-icon)"[^>]*>','',s)
    s=re.sub(r'<link rel="stylesheet"[^>]*>',lambda m:f'<style>{css}</style>',s); s=re.sub(r'<script src="/assets/home/([a-z0-9-]+\.js)[^>]*></script>','',s).replace('</body>','<script>'+(R/'assets/home/heart-mesh.js').read_text()+(R/'assets/home/heart3d.js').read_text()+js+'</script></body>')
    s=re.sub(r'data-img="(/assets/[^"?]+)[^"]*"',lambda m:f'data-img="{uri(m[1])}" data-nar="{uri(m[1].replace(".webp","-narrow.webp"))}"',s)
    s=re.sub(r'(src|srcset)="(/assets/[^"?]+)(?:\?[^"]*)?"',lambda m:f'{m[1]}="{uri(m[2])}"',s); s=re.sub(r'href="/(?!/)',r'href="https://ditto.place/',s)
    (O/n).write_text(s); print(n,len(s)//1024,'KB')
