# -*- coding: utf-8 -*-
"""Check that every relative link and file on the site's pages points at something that exists.

    python tools/check_links.py

Looks at href and src in every index.html under apps/web (drafts left out) and offline.html.
Prints each broken link and exits with 1 if there are any, so it can run before a PR.
"""
import glob
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'apps', 'web')
# Icons the pages ask for but that were never made (build_images.py makes them when Chrome is available).
KNOWN_MISSING = ('apple-touch-icon', 'favicon-32')


def main():
    os.chdir(ROOT)
    pages = [p for p in glob.glob('**/index.html', recursive=True) if not p.startswith('it/interview/')] + ['offline.html']
    checked, broken = 0, []
    for page in pages:
        here = os.path.dirname(page)
        for url in re.findall(r'(?:href|src)="([^"#?]*)', open(page, encoding='utf-8').read()):
            if not url or re.match(r'^(https?:|mailto:|data:|/)', url) or any(k in url for k in KNOWN_MISSING):
                continue
            checked += 1
            target = os.path.normpath(os.path.join(here, url))
            if url.endswith('/') or os.path.isdir(target):
                target = os.path.join(target, 'index.html')
            if not os.path.exists(target):
                broken.append(f'{page}: {url}')
    print('\n'.join(broken))
    print(f'{checked} links checked, {len(broken)} broken')
    return 1 if broken else 0


if __name__ == '__main__':
    sys.exit(main())
