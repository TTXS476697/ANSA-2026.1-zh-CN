# -*- coding: utf-8 -*-
"""Extract GUI command titles and menu paths from ANSA built-in Sphinx help.

Output: help_commands.json with one record per menuselection entry:
  {"path": "Midsurface > Create > Multi Face Pairs", "title": "Multi Face Pairs",
   "h1": "Multi Face Pairs", "page": "user_manual/mesh/midsurface/multi_face_pairs.html",
   "level1": "Midsurface"}
"""
import html
import json
import os
import re
import sys
from collections import Counter

DOCS = r'D:\Program Files (x86)\BETA_CAE_Systems\ansa_2026.1.0\docs'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'help_commands.json')
SKIP_DIRS = {'_static', '_sphinx_design_static', '_images', 'release_notes', 'installation_manual'}

MENU_RE = re.compile(r'<span class="menuselection">(.*?)</span>', re.S)
H1_RE = re.compile(r'<h1[^>]*>(.*?)</h1>', re.S)
TAG_RE = re.compile(r'<[^>]+>')
SEP = '\u2023'  # ‣


def clean(s):
    s = re.sub(r'<a class="headerlink".*?</a>', '', s, flags=re.S)
    s = TAG_RE.sub('', s)
    s = html.unescape(s)
    return re.sub(r'\s+', ' ', s).strip()


def main():
    recs = []
    seen = set()
    pages = 0
    for dp, dn, fn in os.walk(DOCS):
        rel = os.path.relpath(dp, DOCS).replace('\\', '/')
        parts = rel.split('/')
        if any(p in SKIP_DIRS for p in parts):
            continue
        for f in fn:
            if not f.endswith('.html'):
                continue
            p = os.path.join(dp, f)
            try:
                h = open(p, encoding='utf-8').read()
            except Exception:
                continue
            menus = MENU_RE.findall(h)
            if not menus:
                continue
            pages += 1
            h1m = H1_RE.search(h)
            h1 = clean(h1m.group(1)) if h1m else ''
            relp = os.path.relpath(p, DOCS).replace('\\', '/')
            for raw in menus:
                txt = clean(raw)
                segs = [s.strip() for s in txt.split(SEP) if s.strip()]
                if not segs:
                    continue
                path = ' > '.join(segs)
                title = segs[-1]
                key = (path, relp)
                if key in seen:
                    continue
                seen.add(key)
                recs.append({
                    'path': path,
                    'title': title,
                    'h1': h1,
                    'page': relp,
                    'level1': segs[0],
                    'depth': len(segs),
                })
    json.dump(recs, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('pages with menuselection:', pages, 'records:', len(recs))
    titles = Counter(r['title'] for r in recs)
    print('distinct titles:', len(titles))
    lv = Counter(r['level1'] for r in recs)
    print('top level1:', lv.most_common(25))
    print('depth dist:', Counter(r['depth'] for r in recs))
    for r in recs[:15]:
        print('  ', r['path'], '|', r['page'])


if __name__ == '__main__':
    main()
