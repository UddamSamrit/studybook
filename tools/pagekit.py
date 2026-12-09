# -*- coding: utf-8 -*-
"""Shared parts for the plain pages (build_todo.py, build_ielts.py): SEO head tags and the
responsive, animated layout. The book pages get the same from tools/hub_template.html.
"""
import html
import json

EASE = 'cubic-bezier(.16,1,.3,1)'


def e(s):
    return html.escape(s or '', quote=True)


def seo_head(cfg, rel, title, desc, data=None):
    site = cfg.get('url', '')
    url = site + rel.strip('/') + '/'
    tags = [f'<link rel="canonical" href="{e(url)}">',
            '<meta property="og:type" content="website">',
            f'<meta property="og:site_name" content="{e(cfg.get("title", "Studybook"))}">',
            f'<meta property="og:title" content="{e(title)}">',
            f'<meta property="og:description" content="{e(desc)}">',
            f'<meta property="og:url" content="{e(url)}">',
            f'<meta property="og:image" content="{e(site)}og/home.png">',
            '<meta name="twitter:card" content="summary_large_image">']
    if data:
        data = dict({'@context': 'https://schema.org', 'url': url, 'name': title, 'description': desc}, **data)
        tags.append('<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False).replace('</', '<\\/') + '</script>')
    return '\n'.join(tags)


def layout_css(mode='grid'):
    """mode "grid": sections in two even columns on desktop; "columns": a masonry of two columns."""
    delays = ''.join(f'main>section:nth-of-type({n + 1}){{animation-delay:{.08 + min(n, 8) * .06:.2f}s}}\n' for n in range(12))
    desk = ('main{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px;align-items:start}\n'
            '  main>section{margin:0!important}\n  main>.wide,main>p{grid-column:1/-1}\n') if mode == 'grid' else \
           ('main{columns:2;column-gap:18px}\n  main>section{break-inside:avoid;display:inline-block;width:100%}\n'
            '  main>p{column-span:all}\n')
    return f'''.wrap{{max-width:760px;margin:0 auto;padding-left:16px;padding-right:16px}}
header{{padding-left:0;padding-right:0}}
main{{padding-top:16px;padding-bottom:16px}}
@keyframes rise{{from{{opacity:0;transform:translateY(16px)}}to{{opacity:1;transform:none}}}}
main>section{{animation:rise .6s {EASE} both;transition:box-shadow .2s,transform .2s}}
main>section:hover{{box-shadow:0 10px 26px rgba(22,32,58,.10)}}
{delays}main>section:first-of-type{{animation:none}}
@media (min-width:1024px){{
  .wrap{{max-width:1160px;padding-left:2rem;padding-right:2rem}}
  header{{padding-top:28px;padding-bottom:24px}}
  header h1{{font-size:2.2rem}}
  {desk}}}
@media (min-width:1440px){{.wrap{{max-width:1240px}}}}
@media (prefers-reduced-motion:reduce){{*,*::before,*::after{{animation:none!important;transition:none!important}}}}
'''
