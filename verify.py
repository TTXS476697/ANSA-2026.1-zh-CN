#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Static check of the installed ANSA 2026.1 Simplified-Chinese UI (read-only)."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import install as I  # noqa: E402


def lnk_info(path: Path):
    if not path.exists():
        return None
    try:
        out = subprocess.check_output(
            ['powershell', '-NoProfile', '-Command',
             f"$s=(New-Object -ComObject WScript.Shell).CreateShortcut('{path}'); $s.TargetPath + '|' + $s.Arguments"],
            stderr=subprocess.DEVNULL).decode('utf-8', 'ignore').strip()
        t, _, a = out.partition('|')
        return t, a
    except Exception:
        return None


def main() -> int:
    ok = True
    try:
        ansa = I.find_ansa_dir()
        shared = I.find_shared_win64(ansa)
    except SystemExit as exc:
        print('ERROR:', exc)
        return 1
    gui = shared / 'beta-gui.dll'
    cur = I.sha256(gui)
    print('== shared library ==')
    st = 'original (NOT patched)' if cur == I.ORIG_SHA else ('patched (4 + sidebar text)' if cur == I.FULL_SHA else ('4 patches only' if cur == I.PATCHED4_SHA else 'UNKNOWN (!)'))
    print('  beta-gui.dll  %s  %s' % (cur[:16] + '...', st))
    if cur not in (I.ORIG_SHA, I.PATCHED4_SHA, I.FULL_SHA):
        ok = False
    print('== locale resources ==')
    for rel in I.RESOURCE_FILES:
        src = HERE / 'native' / 'locales' / rel
        dst = ansa / 'config' / 'locales' / rel
        good = dst.exists() and I.sha256(dst) == I.sha256(src)
        print('  %-26s %s' % (rel, 'OK' if good else 'MISSING/DIFF (!)'))
        ok = ok and good
    print('== runtime adapter ==')
    user = I.find_user_ansa()
    if user is None:
        print('  user profile not found (!)')
        ok = False
    else:
        plugin = user / 'plugins' / 'HanPanel' / 'ribbon_font.py'
        good = plugin.exists() and I.sha256(plugin) == I.sha256(HERE / 'native' / 'plugin' / 'ribbon_font.py')
        print('  ribbon_font.py             ', 'OK' if good else 'MISSING/DIFF (!)')
        ok = ok and good
        hook = user / 'profiles' / 'default' / 'scripts' / 'ANSA_TRANSL.py'
        has = hook.exists() and 'import ribbon_font' in hook.read_text(encoding='utf-8', errors='replace')
        print('  ANSA_TRANSL.py loads adapter', 'OK' if has else 'NO (!)')
        ok = ok and has
    print('== shortcuts ==')
    d = Path.home() / 'Desktop'
    info = lnk_info(d / 'ANSA 2026.1.lnk')
    good = bool(info) and info[0].casefold() == str(ansa / 'ansa64.bat').casefold()
    print('  ANSA 2026.1.lnk            ', 'OK' if good else 'MISSING/DIFF (!)')
    ok = ok and good
    info = lnk_info(d / 'ANSA 2026.1 (English).lnk')
    good = bool(info) and info[0].casefold() == str(ansa / 'ansa64.bat').casefold() and '--language en-US' in info[1]
    print('  ANSA 2026.1 (English).lnk  ', 'OK' if good else 'MISSING/DIFF (optional)')
    print('\nRESULT:', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
