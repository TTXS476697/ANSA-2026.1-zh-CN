# -*- coding: utf-8 -*-
"""Read-only reference: measure the Abaqus 2024 zh_CN localization dictionaries on this machine.

Abaqus localization layout (D:\\SIMULIA\\EstProducts\\2024\\win_b64\\SMA\\Configuration):
  locale.txt                  language -> dictionary file mapping (Dict / PyDict / GuiLogDict)
  Xresources/zh_CN/zh_CN_Dict.py         UI dictionary
  Xresources/zh_CN/zh_CN_PyDict.py       script dictionary
  Xresources/zh_CN/zh_CN_GuiLogDict.py   GUI-log dictionary
  environment: ABAQUS_USE_LOCALIZATION=1  enables the localization layer

Run: python analyze_abaqus_dicts.py            (writes abaqus_dict_stats.txt next to this script)
"""
import json
import os
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = Path(r'D:\SIMULIA\EstProducts\2024\win_b64\SMA\Configuration')
XR = BASE / 'Xresources' / 'zh_CN'
HAS_CN = re.compile(r'[\u4e00-\u9fff]')


def load_dict(path: Path):
    ns = {}
    exec(compile(path.read_text(encoding='utf-8', errors='replace'), str(path), 'exec'), ns)
    return ns.get('transDict', {})


def main():
    lines = []
    env = os.environ.get('ABAQUS_USE_LOCALIZATION', '')
    lines.append('ABAQUS_USE_LOCALIZATION=%r' % env)
    lines.append('')
    lines.append('== locale.txt (zh_CN / dictionary mapping) ==')
    loc = (BASE / 'locale.txt').read_text(encoding='utf-8', errors='replace')
    for line in loc.splitlines():
        s = line.strip()
        if s.startswith('zh_CN') and ('= Configuration' in s or '= zh_CN' in s):
            lines.append('  ' + s)
    lines.append('')
    lines.append('== dictionaries ==')
    stats = {}
    for fn, kind in [('zh_CN_Dict.py', 'UI'), ('zh_CN_PyDict.py', 'script'), ('zh_CN_GuiLogDict.py', 'GUI log')]:
        p = XR / fn
        d = load_dict(p)
        changed = sum(1 for k, v in d.items() if k != v)
        cn = sum(1 for k, v in d.items() if HAS_CN.search(str(v)))
        same = len(d) - changed
        stats[fn] = {'kind': kind, 'entries': len(d), 'translated_or_changed': changed,
                     'changed_pct': round(changed / len(d) * 100, 1), 'with_chinese': cn,
                     'kept_as_source': same, 'bytes': p.stat().st_size}
        lines.append('  %-18s %-8s entries=%-6d changed=%-6d (%4.1f%%) with_chinese=%-6d kept_as_source=%-6d bytes=%d' % (
            fn, kind, len(d), changed, changed / len(d) * 100, cn, same, p.stat().st_size))
    lines.append('')
    lines.append('== UI dictionary: examples kept as English ==')
    dui = load_dict(XR / 'zh_CN_Dict.py')
    kept = [k for k, v in dui.items() if k == v and k.strip() and len(k) > 24]
    for k in sorted(kept, key=len)[:8]:
        lines.append('  ' + repr(k[:90]))
    lines.append('')
    lines.append('interpretation: Abaqus zh_CN translates the UI dictionary broadly (%.1f%% changed) but leaves many '
                 'technical/format/keyword strings as English, translates almost nothing in the script dictionary '
                 '(%.1f%%) and nothing in the GUI-log dictionary (%.1f%%).' % (
                     stats['zh_CN_Dict.py']['changed_pct'], stats['zh_CN_PyDict.py']['changed_pct'],
                     stats['zh_CN_GuiLogDict.py']['changed_pct']))
    out = '\n'.join(lines) + '\n'
    (HERE / 'abaqus_dict_stats.txt').write_text(out, encoding='utf-8')
    (HERE / 'abaqus_dict_stats.json').write_text(json.dumps(stats, ensure_ascii=False, indent=1), encoding='utf-8')
    print(out)


if __name__ == '__main__':
    main()
