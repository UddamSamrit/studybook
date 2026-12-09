# -*- coding: utf-8 -*-
"""Write sitemap.xml and robots.txt for search engines, from the pages on disk.

    python tools/build_sitemap.py

Every index.html under apps/web is listed, except drafts ("draft": true in a book.json above it)
and folders named in apps/web/.assetsignore, which are never published.
"""
import io
import json
import os
import sys
from xml.sax.saxutils import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sitecfg  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'apps', 'web')
CFG = sitecfg.load()
SITE = CFG['url']


def ignored():
    p = os.path.join(ROOT, '.assetsignore')
    lines = io.open(p, encoding='utf-8').read().split('\n') if os.path.isfile(p) else []
    return tuple(x.strip().rstrip('/') + '/' for x in lines if x.strip() and not x.startswith('#'))


def draft(rel):
    d = os.path.join(ROOT, rel)
    while len(d) >= len(ROOT):
        b = os.path.join(d, 'book.json')
        if os.path.isfile(b) and json.load(io.open(b, encoding='utf-8')).get('draft'):
            return True
        if d == ROOT:
            break
        d = os.path.dirname(d)
    return False


def lastmod(rel):
    u = os.path.join(ROOT, rel, 'unit.json')
    return json.load(io.open(u, encoding='utf-8')).get('published', '') if os.path.isfile(u) else ''


def main():
    skip = ignored()
    pages = []
    for here, dirs, files in os.walk(ROOT):
        rel = os.path.relpath(here, ROOT).replace(os.sep, '/')
        rel = '' if rel == '.' else rel
        dirs.sort()
        if 'index.html' not in files or (rel + '/').startswith(skip) or draft(rel):
            continue
        pages.append(rel)
    rows = []
    for rel in sorted(pages, key=lambda r: (r.count('/'), r)):
        mod = lastmod(rel)
        prio = '1.0' if not rel else '0.8' if rel.count('/') < 2 else '0.6'
        rows.append(f'  <url><loc>{escape(SITE + (rel + "/" if rel else ""))}</loc>'
                    + (f'<lastmod>{mod}</lastmod>' if mod else '') + f'<priority>{prio}</priority></url>')
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + '\n'.join(rows) + '\n</urlset>\n'
    io.open(os.path.join(ROOT, 'sitemap.xml'), 'w', encoding='utf-8', newline='\n').write(xml)
    robots = f'User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n'
    io.open(os.path.join(ROOT, 'robots.txt'), 'w', encoding='utf-8', newline='\n').write(robots)
    print(f'sitemap.xml: {len(rows)} pages, robots.txt')


if __name__ == '__main__':
    main()
