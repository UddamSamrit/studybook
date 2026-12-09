# -*- coding: utf-8 -*-
"""Shared parts for the plain pages (build_todo.py, build_ielts.py): SEO head tags and the
responsive, animated layout. The book pages get the same from tools/hub_template.html.
"""
import datetime
import html
import io
import json
import os

EASE = 'cubic-bezier(.16,1,.3,1)'


def e(s):
    return html.escape(s or '', quote=True)


HOME_ICON = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" '
             'stroke-linejoin="round" aria-hidden="true"><path d="M3 11l9-7 9 7"/><path d="M5 10v10h14V10"/></svg>')

CRUMBS_CSS = """.crumbs{min-width:0;font-size:.84rem;font-weight:600;line-height:1.3}
.crumbs ol{display:flex;align-items:center;flex-wrap:nowrap;gap:.15rem;list-style:none;margin:0;padding:0;min-width:0}
.crumbs li{display:flex;align-items:center;min-width:0;flex:0 1 auto}
.crumbs li+li::before{content:"";flex:none;width:.42em;height:.42em;margin:0 .5em 0 .3em;border:solid currentColor;
  border-width:2px 2px 0 0;transform:rotate(45deg);opacity:.55}
.crumbs a{display:inline-flex;align-items:center;gap:.35em;min-width:0;max-width:11em;padding:.35rem .15rem;color:inherit;
  opacity:.8;text-decoration:none;border-radius:6px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.crumbs a span{overflow:hidden;text-overflow:ellipsis}
.crumbs a:hover{opacity:1;text-decoration:underline;text-underline-offset:3px}
.crumbs a:focus-visible{outline:2px solid currentColor;outline-offset:2px;opacity:1}
.crumbs svg{flex:none;width:1.1em;height:1.1em}
.crumbs li:first-child{flex:none}
.crumbs li:last-child a{opacity:.95}
@media (max-width:420px){.crumbs a{max-width:7.5em}.crumbs .home-label{display:none}}
@media (min-width:768px){.crumbs a{max-width:18em}}
"""


FOOTER_CSS = """.site-foot{margin-top:2.4rem;border-top:1px solid var(--rule,var(--line,#DDE1E8));padding:1.4rem 0 1.8rem;
  font-size:.82rem;line-height:1.6;color:var(--ink-2,var(--mute,#5A6270))}
.site-foot .in{max-width:1240px;margin:0 auto;padding:0 1rem;display:flex;flex-wrap:wrap;align-items:center;
  justify-content:space-between;gap:.6rem 1.4rem}
.site-foot nav ul{display:flex;flex-wrap:wrap;gap:.2rem 1.1rem;list-style:none;margin:0;padding:0}
.site-foot a{color:inherit;text-decoration:none;font-weight:600;display:inline-block;padding:.3rem 0}
.site-foot a:hover{color:var(--ink,#23262D);text-decoration:underline;text-underline-offset:3px}
.site-foot p{margin:0}
.site-foot ul li{display:block;padding:0;margin:0;border:0;gap:0}
@media (min-width:1024px){.site-foot .in{padding:0 2rem}}
"""


def site_footer(up, cfg, start=2026):
    year = datetime.date.today().year
    years = f'{start}' if year <= start else f'{start}–{year}'
    links = [('Home', up or './'), ('RSS feed', f'{up}feed.xml'), ('Sitemap', f'{up}sitemap.xml'),
             ('samrituddam.com', 'https://samrituddam.com/'), ('GitHub', 'https://github.com/UddamSamrit/studybook')]
    items = ''.join(f'<li><a href="{e(h)}"' + (' rel="noopener"' if h.startswith('http') else '') + f'>{e(t)}</a></li>' for t, h in links)
    return (f'<footer class="site-foot"><div class="in"><p>&copy; {years} Samrit Uddam · {e(cfg.get("title", "Studybook"))}</p>'
            f'<nav aria-label="Site"><ul>{items}</ul></nav></div></footer>')


def book_title(root, rel):
    p = os.path.join(root, rel, 'book.json')
    return json.load(io.open(p, encoding='utf-8')).get('title', rel.rsplit('/', 1)[-1]) if os.path.isfile(p) else rel.rsplit('/', 1)[-1]


def trail(root, rel):
    parts = [x for x in rel.strip('/').split('/') if x]
    return [('Home' if i == 0 else book_title(root, '/'.join(parts[:i])), '/'.join(parts[:i])) for i in range(len(parts))]


def crumbs_html(root, rel):
    items = trail(root, rel)
    if not items:
        return ''
    depth = len([x for x in rel.strip('/').split('/') if x])
    li = []
    for i, (title, _) in enumerate(items):
        href = '../' * (depth - i)
        label = f'{HOME_ICON}<span class="home-label">{e(title)}</span>' if i == 0 else f'<span>{e(title)}</span>'
        aria = ' aria-label="Home"' if i == 0 else ''
        li.append(f'<li><a href="{href}"{aria}>{label}</a></li>')
    return f'<nav class="crumbs" aria-label="Breadcrumb"><ol>{"".join(li)}</ol></nav>'


def crumbs_ld(cfg, root, rel, title):
    site = cfg.get('url', '')
    items = [(cfg.get('title', 'Studybook') if i == 0 else t, site + (r + '/' if r else '')) for i, (t, r) in enumerate(trail(root, rel))]
    items.append((title, site + rel.strip('/') + '/'))
    data = {'@context': 'https://schema.org', '@type': 'BreadcrumbList',
            'itemListElement': [{'@type': 'ListItem', 'position': n + 1, 'name': t, 'item': u} for n, (t, u) in enumerate(items)]}
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False).replace('</', '<\\/') + '</script>'


def pwa_head(up, short='Studybook'):
    return '\n'.join([
        '<meta name="theme-color" content="#1C2A4A" media="(prefers-color-scheme: light)">',
        '<meta name="theme-color" content="#0A0F1D" media="(prefers-color-scheme: dark)">',
        f'<link rel="manifest" href="{up}manifest.webmanifest">',
        f'<link rel="icon" href="{up}public/icons/icon.svg" type="image/svg+xml">',
        f'<link rel="icon" href="{up}public/icons/favicon-32.png" sizes="32x32" type="image/png">',
        f'<link rel="apple-touch-icon" href="{up}public/icons/apple-touch-icon.png">',
        f'<meta name="apple-mobile-web-app-title" content="{e(short)}">',
        '<meta name="mobile-web-app-capable" content="yes">',
        '<meta name="apple-mobile-web-app-capable" content="yes">',
        '<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">'])


def sw_register(up):
    return (f"<script>if('serviceWorker' in navigator)navigator.serviceWorker.register('{up}sw.js',"
            f"{{scope:'{up}'}}).catch(function(){{}});</script>")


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
    delays = ''.join(f'main>section:nth-of-type({n + 1}){{animation-delay:{.08 + min(n, 8) * .06:.2f}s}}\n' for n in range(12))
    desk = ('main{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px;align-items:start}\n'
            '  main>section{margin:0!important}\n  main>.wide,main>p{grid-column:1/-1}\n') if mode == 'grid' else \
           ('main{columns:2;column-gap:18px}\n  main>section{break-inside:avoid;display:inline-block;width:100%}\n'
            '  main>p,main>.wide{column-span:all}\n  main>.wide{display:block;margin-bottom:18px}\n')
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
