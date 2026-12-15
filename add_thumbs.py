"""Put the official Coupang Partners product image on every product card (CC 2026-12-15, user: "상품 이미지가 떠야지").

thumbs.json maps each link.coupang.com short link to {productId, image}; image is the Coupang CDN path the Partners
search returns for that product (rawImage), shown through thumbnail.coupangcdn.com at 230x230. A link with no image
still gets the "쿠팡에서 보기" button. Idempotent: cards that already have a thumbnail are left alone.
New links: add them to thumbs.json when they are made on partners.coupang.com (search result rawImage).
  python add_thumbs.py            (rewrites index.html and korea-up-close/index.html in place)
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).parent
CDN = 'https://thumbnail.coupangcdn.com/thumbnails/remote/230x230ex/'
CSS = ('a.item{display:flex;gap:14px;align-items:center}'
       '.thumb{flex:none;width:92px;height:92px;border-radius:10px;background:#fff;object-fit:contain;border:1px solid #e4ddd3}'
       '.txt{flex:1;min-width:0}'
       '.go{display:inline-block;margin-top:8px;font-size:13px;font-weight:800;color:#fff;background:#e4372a;border-radius:8px;padding:5px 10px}')
CTA = {'index.html': '쿠팡에서 보기 ›', 'korea-up-close/index.html': 'View on Coupang ›'}


def apply(page, thumbs):
    path = HERE / page
    html = path.read_text(encoding='utf-8')
    if '.thumb{' not in html:
        html = html.replace('</style>', CSS + '\n</style>', 1)

    def card(m):
        open_tag, url, body = m.group(1), m.group(2), m.group(3)
        if 'class="txt"' in body:
            return m.group(0)
        info = thumbs.get(url) or {}
        pic = (f'<img class="thumb" src="{CDN}{info["image"]}" alt="" loading="lazy" referrerpolicy="no-referrer">'
               if info.get('image') else '')
        return f'{open_tag}{pic}<div class="txt">{body}<span class="go">{CTA[page]}</span></div></a>'

    html, n = re.subn(r'(<a class="item" href="(https://link\.coupang\.com/a/[A-Za-z0-9]+)"[^>]*>)(.*?)</a>', card, html,
                      flags=re.S)
    path.write_text(html, encoding='utf-8')
    missing = sorted({u for u in re.findall(r'href="(https://link\.coupang\.com/a/[A-Za-z0-9]+)"', html)
                      if not (thumbs.get(u) or {}).get('image')})
    print(f'{page}: {n} cards, no image: {len(missing)} {missing}')


if __name__ == '__main__':
    thumbs = json.loads((HERE / 'thumbs.json').read_text(encoding='utf-8'))
    for page in CTA:
        apply(page, thumbs)
