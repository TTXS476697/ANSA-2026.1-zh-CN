# -*- coding: utf-8 -*-
"""Compare help command titles with the *base* phrases in ansa.ts (newline/case folded).

Reads help_commands.json (from extract_help_titles.py), writes missing_titles.json.
Usage: python compare_titles2.py
"""
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
PKG = HERE.parent.parent  # i18n/
TS = PKG / 'native' / 'locales' / 'zh-CN' / 'ansa.ts'
HAS = re.compile(r'[\u4e00-\u9fff]')
WS = re.compile(r'\s+')


def fold(s):
    return WS.sub(' ', s).strip().casefold()


def main():
    root = ET.parse(TS).getroot()
    base = {}
    for c in root.findall('context'):
        if c.findtext('name') != 'all':
            continue
        for m in c.findall('message'):
            s = m.findtext('source') or ''
            t = (m.find('translation').text or '') if m.find('translation') is not None else ''
            base.setdefault(fold(s), set()).add(t)
    recs = json.load(open(HERE / 'help_commands.json', encoding='utf-8'))
    titles = {}
    for r in recs:
        titles.setdefault(r['title'], r['path'])
    print('distinct titles:', len(titles))
    hit, miss = 0, 0
    missing = []
    conflict = []
    for t, p in sorted(titles.items(), key=lambda kv: kv[0].casefold()):
        vals = base.get(fold(t))
        if vals:
            zh = [v for v in vals if HAS.search(v)]
            if zh:
                hit += 1
                if len(set(zh)) > 1:
                    conflict.append((t, sorted(set(zh))))
            else:
                miss += 1
                missing.append((t, p))
        else:
            miss += 1
            missing.append((t, p))
    print('titles hit:', hit, 'missing:', miss)
    json.dump([{'title': t, 'path': p} for t, p in missing],
              open(HERE / 'missing_titles.json', 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print('--- conflicting translations ---', len(conflict))
    for t, zs in conflict[:20]:
        print('  ', repr(t), zs)


if __name__ == '__main__':
    main()
