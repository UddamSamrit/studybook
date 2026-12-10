# -*- coding: utf-8 -*-
"""Rebuild every homepage from the books and units on disk.

    python tools/build_stations.py

The site is a shelf of books. A book is a folder with a book.json (title, title_km, description,
order). Inside a book, a sub-folder with a book.json is a section (a book inside the book) and a
sub-folder with a unit.json is a unit, and one with a page.json is a plain page (like the to-do list,
made by build_todo.py). Books can nest as deep as needed:

    index.html                              the top-level books
    english/index.html                      English: Reading, Listening, Speaking, Writing
    english/skills/speaking/index.html      the Speaking units
    english/skills/speaking/<unit>/index.html  a unit page (render_unit.py)

Units that sit directly under the site root (no book) are listed on the root page too.
A book.json with "draft": true is left out (with everything inside it) until you remove the flag.
A book.json with "locked": true gets its own pages, but no public page lists it: the Worker
(apps/worker/index.js) asks for a login before it serves them.
Each unit.json may carry "station_en" (one short line for the list); otherwise its description
is used. The newest unit of a book gets the NEW tag (shown until opened). Every page is made from
tools/hub_template.html, so all homepages share one design.
"""
import html
import io
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from romanize import romanize  # noqa: E402
import pagekit  # noqa: E402
import sitecfg  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'apps', 'web')
TEMPLATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hub_template.html')
CFG = sitecfg.load()


def e(s):
    return html.escape(s or '', quote=True)


def t(s):
    if not re.search('[가-힣]', s or ''):
        return e(s)
    return f'<span class="t-ko">{e(s)}</span><span class="t-ro" lang="ko-Latn">{e(romanize(s))}</span>'


def jload(p):
    return json.load(io.open(p, encoding='utf-8'))


def scan(rel):
    """The book at folder `rel` ('' = site root): its sections (books) and units, in order."""
    here = os.path.join(ROOT, rel)
    book = jload(os.path.join(here, 'book.json')) if rel else {'title': CFG.get('title', 'Studybook')}
    book['id'], book['books'], book['units'], book['locked_books'] = rel, [], [], []
    for name in sorted(os.listdir(here)):
        sub = os.path.join(rel, name) if rel else name
        if os.path.isfile(os.path.join(ROOT, sub, 'book.json')):
            meta = jload(os.path.join(ROOT, sub, 'book.json'))
            if meta.get('draft'):  # "draft": true keeps a book off the site
                continue
            (book['locked_books'] if meta.get('locked') else book['books']).append(scan(sub))
        elif os.path.isfile(os.path.join(ROOT, sub, 'page.json')):  # a plain page, e.g. a to-do list (build_todo.py)
            pg = jload(os.path.join(ROOT, sub, 'page.json'))
            pg.update(id=sub, books=[], units=[], page=True)
            book['books'].append(pg)
        elif os.path.isfile(os.path.join(ROOT, sub, 'unit.json')):
            book['units'].append(jload(os.path.join(ROOT, sub, 'unit.json')))
    book['books'].sort(key=lambda b: (b.get('order', 0), b['id']))
    book['units'].sort(key=lambda u: (u.get('published', ''), u.get('order', 0), u.get('slug', '')))
    return book


def counts(u):
    qs = sum(len(b['items']) for b in u['qa'] if b.get('kind') != 'surv')
    return len(u['cards']), qs, sum(len(g['items']) for g in u['vocab'])


def all_units(b):
    return b['units'] + [u for s in b['books'] for u in all_units(s)]


def stop(i, key, href, title, sub, line, meta, lang, new=False):
    tag = '<span class="tag new" hidden>NEW</span>' if new else ''
    return (f'    <li class="stop" data-unit="{e(key)}" data-en="{e(sub)}" style="--i:{i}">\n'
            f'      <a class="station" href="{e(href)}">\n'
            f'        <span class="st-top"><span class="badge">{i + 1:02d}</span>{tag}</span>\n'
            f'        <p class="st-ko" lang="{e(lang)}"><span class="mk">{t(title)}</span><span class="only-en">{e(sub)}</span></p>\n'
            f'        <p class="st-en">{t(line)}</p>\n'
            f'        <p class="st-meta">{meta}</p>\n'
            f'      </a>\n'
            f'    </li>\n')


def plural(n, word):
    return f'<span><b>{n}</b> {word}{"s" if n != 1 else ""}</span>'


def all_pages(b):
    return [s for s in b['books'] if s.get('page')] + [p for s in b['books'] if not s.get('page') for p in all_pages(s)]


def book_stop(i, b, href):
    if b.get('page'):
        return stop(i, b['id'], href, b['title'], b.get('title_km', ''), b.get('description', ''), f'<span>{e(b.get("meta", ""))}</span>', CFG.get('lang', 'en'))
    us, pages = all_units(b), all_pages(b)
    sections = [s for s in b['books'] if not s.get('page')]
    meta = plural(len(sections), 'section') if sections else ''
    if us:
        meta += plural(len(us), 'unit') + plural(sum(counts(u)[0] for u in us), 'card') + plural(sum(counts(u)[2] for u in us), 'word')
    if pages and not us and len(pages) == 1:
        meta += f'<span><b>{e(pages[0]["title"])}</b></span><span>{e(pages[0].get("meta", ""))}</span>'
    elif pages:
        meta += plural(len(pages), 'page')
    if not us and not pages:
        meta += '<span>Coming soon</span>'
    return stop(i, b['id'], href, b['title'], b.get('title_km', ''), b.get('description', ''), meta, CFG.get('lang', 'en'))


def unit_stop(i, u, href, new):
    cards, qs, words = counts(u)
    qlabel = u.get('qa_tab', {}).get('en', 'questions')
    qlabel = 'questions' if qlabel in ('Q&A', 'Interview') else qlabel
    meta = f'<span><b>{cards}</b> cards</span><span><b>{qs}</b> {e(qlabel)}</span><span><b>{words}</b> words</span>'
    return stop(i, u['slug'], href, u['title_ko'], u['title_en'], u.get('station_en') or u.get('description', ''),
                meta, sitecfg.lang_of(u)['code'], new)


def seo(s, b, rel, crumbs):
    site = CFG.get('url', '')
    url = site + (rel + '/' if rel else '')
    name = CFG.get('title', 'Studybook')
    title = f'{b["title"]} · {name}' if rel else name
    desc = b.get('description') or CFG.get('description', '')
    if rel and b.get('title_km') and b['title_km'] != b['title']:
        desc = f'{desc} ({b["title_km"]})'
    for prop, val in (('og:title', title), ('og:description', desc), ('og:url', url)):
        s = re.sub(rf'<meta property="{prop}" content="[^"]*">', lambda m: f'<meta property="{prop}" content="{e(val)}">', s, count=1)
    s = re.sub(r'<meta name="description" content="[^"]*">', lambda m: f'<meta name="description" content="{e(desc)}">', s, count=1)
    s = re.sub(r'<link rel="canonical" href="[^"]*">', lambda m: f'<link rel="canonical" href="{e(url)}">', s, count=1)
    s = re.sub(r'<meta property="og:image" content="[^"]*">', lambda m: f'<meta property="og:image" content="{e(site)}og/home.png">', s, count=1)
    if rel:
        items = [{'@type': 'ListItem', 'position': n + 1, 'name': t_, 'item': u_} for n, (t_, u_) in enumerate(crumbs + [(b['title'], url)])]
        data = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': items}
    else:
        data = {'@context': 'https://schema.org', '@type': 'WebSite', 'name': name, 'url': url, 'description': desc,
                'inLanguage': ['en', 'km'], 'author': {'@type': 'Person', 'name': 'Samrit Uddam', 'url': 'https://samrituddam.com/'}}
    ld = json.dumps(data, ensure_ascii=False).replace('</', '<\\/')
    return s.replace('</head>', f'<script type="application/ld+json">{ld}</script>\n</head>', 1)


def page(b, parent_title, crumbs=None):
    rel = b['id']
    depth = rel.count('/') + 1 if rel else 0
    up = '../' * depth
    child = lambda key: key[len(rel) + 1:] if rel else key  # a key relative to this page
    stops = [book_stop(i, s, child(s['id']) + '/') for i, s in enumerate(b['books'])]
    n0 = len(stops)
    stops += [unit_stop(n0 + i, u, child(u['slug']) + '/', bool(rel) and i == len(b['units']) - 1) for i, u in enumerate(b['units'])]
    first = (b['books'][0]['id'], b['books'][0]['title'], b['books'][0].get('title_km', '')) if b['books'] else \
        (b['units'][0]['slug'], b['units'][0]['title_ko'], b['units'][0]['title_en']) if b['units'] else None

    s = io.open(TEMPLATE, encoding='utf-8').read()
    if depth:  # this page sits inside a book folder: point its own links back at the site root
        s = re.sub(r'((?:href|src)=")(?!https?:|#|mailto:|data:|/|\.\./)', lambda m: m.group(1) + up, s)
        s = s.replace("register('sw.js')", f"register('{up}sw.js', {{scope: '{up}'}})")
        s = s.replace('<h1>', pagekit.crumbs_html(ROOT, rel) + '\n      <h1>', 1)
        s = re.sub(r'<title>.*?</title>', lambda m: f'<title>{e(b["title"])} · {e(CFG.get("title", ""))}</title>', s, count=1)
        s = re.sub(r'<h1>.*?</h1>', lambda m: f'<h1>{e(b["title"])}</h1>', s, count=1)
    head = ('All books', 'Tap a book to see what is inside') if not depth else \
        (f'{b["title"]} · {len(b["books"])} section{"s" if len(b["books"]) != 1 else ""}', 'Tap a section') if b['books'] and not b['units'] else \
        (f'{b["title"]} · {len(b["units"])} unit{"s" if len(b["units"]) != 1 else ""}', 'Tap a station to study')
    s = re.sub(r'<div class="line-h"><h2>.*?</h2><span>.*?</span></div>',
               lambda m: f'<div class="line-h"><h2>{e(head[0])}</h2><span>{e(head[1])}</span></div>', s, count=1)
    s = s.replace('<body>', f'<body data-path="{e(rel)}">', 1)
    crumbs = crumbs if crumbs is not None else []
    us = all_units(b)
    figures = [(len([x for x in b['books'] if not x.get('page')]) or None, 'books' if not rel else 'sections'), (len(us), 'units'),
               (sum(counts(u)[0] for u in us), 'picture cards'), (sum(counts(u)[2] for u in us), 'words')]
    tiles = ''.join(f'<div style="--i:{n}"><b>{v}</b><span>{lab}</span></div>' for n, (v, lab) in enumerate((v, l) for v, l in figures if v))
    summary = ' · '.join(f'{v} {lab[:-1] if v == 1 else lab}' for v, lab in figures if v) or 'Coming soon'
    s = s.replace('<p class="summary">Study books with pictures, audio and words</p>', f'<p class="summary">{e(summary)}</p>', 1)
    s = s.replace('<div class="stats" id="stats"></div>', f'<div class="stats" id="stats">{tiles}</div>', 1)
    s = seo(s, b, rel, crumbs)
    s, n = re.subn(r'(<ol class="line" id="line">\n).*?(    <li class="stop next">)', lambda m: m.group(1) + ''.join(stops) + m.group(2), s, flags=re.S)
    assert n == 1, 'station list not found in hub_template.html'
    if not b['units'] and not b['books']:
        s = re.sub(r'(<p class="st-en">)Ask your AI for the next unit\.(</p>)', r'\1Coming soon: ask your AI for the first unit.\2', s)
    if first:  # "Start here" points at the first station until the learner opens a unit
        s = re.sub(r'(<a class="go" id="nowGo" href=")[^"]*', lambda m: m.group(1) + e(child(first[0]) + '/'), s, count=1)
        s = re.sub(r'<p class="title" id="nowTitle">.*?</p>',
                   lambda m: f'<p class="title" id="nowTitle">{t(first[1])}<span class="sub">{e(first[2])}</span></p>', s, count=1)
    else:
        s = s.replace('<section class="now" aria-label="Continue studying">', '<section class="now" aria-label="Continue studying" hidden>', 1)
        s = re.sub(r'(<a class="go" id="nowGo" href=")[^"]*', lambda m: m.group(1) + '../', s, count=1)
        s = re.sub(r'<p class="title" id="nowTitle">.*?</p>', '<p class="title" id="nowTitle"></p>', s, count=1, flags=re.S)
    # "You are here" works at every level: a unit inside a book lights up that book, and Continue opens the unit
    s = s.replace("if(s.dataset.unit===last)here=s;", "if(s.dataset.unit===last||(last&&last.indexOf(s.dataset.unit+'/')===0))here=s;")
    s = s.replace("var pos=get('sb:pos:'+here.dataset.unit,null);", "var pos=get('sb:pos:'+last,null);")
    s = s.replace("document.getElementById('nowGo').href=here.querySelector('a.station').getAttribute('href');",
                  "var P=document.body.dataset.path||'';document.getElementById('nowGo').href=(P?last.slice(P.length+1):last)+'/';")
    s = s.replace('</main>\n', '</main>\n' + pagekit.site_footer(up, CFG) + '\n', 1)
    io.open(os.path.join(ROOT, rel, 'index.html'), 'w', encoding='utf-8', newline='\n').write(s)
    print(f'{(rel + "/") if rel else ""}index.html: {len(b["books"])} sections, {len(b["units"])} units')
    for sb in b['books'] + b['locked_books']:
        if sb.get('page'):
            continue
        page(sb, b['title'] if depth else 'All books', crumbs + [(b['title'] if rel else CFG.get('title', 'Studybook'), CFG.get('url', '') + (rel + '/' if rel else ''))])


def main():
    page(scan(''), '')


if __name__ == '__main__':
    main()
