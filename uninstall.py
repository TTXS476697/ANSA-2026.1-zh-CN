#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ANSA 2026.1 Simplified-Chinese UI — rollback.

Restores shared beta-gui.dll from backup/beta-gui.dll.orig (created by install.py on the
first run), removes the installed locale resources / runtime adapter / hook, and removes
the English shortcut. Close ANSA first.
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import install as I  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description='Rollback ANSA 2026.1 Simplified-Chinese UI')
    ap.add_argument('--ansa-dir')
    ap.add_argument('--dry-run', action='store_true')
    args = ap.parse_args()
    if I.ansa_running():
        print('ERROR: ANSA is running. Close ANSA (ansa_win64.exe) first.')
        return 1
    ansa = I.find_ansa_dir(args.ansa_dir)
    shared = I.find_shared_win64(ansa)
    gui_dll = shared / 'beta-gui.dll'
    locales = ansa / 'config' / 'locales'
    user = I.find_user_ansa()
    print('ANSA:', ansa, '| shared:', shared, '| user:', user)

    # --- DLL -------------------------------------------------------------------
    bak = HERE / 'backup' / 'beta-gui.dll.orig'
    cur = I.sha256(gui_dll)
    if cur == I.ORIG_SHA:
        print('[1] beta-gui.dll already original')
    elif bak.exists() and I.sha256(bak) == I.ORIG_SHA:
        if not args.dry_run:
            shutil.copy2(bak, gui_dll)
        print('[1] beta-gui.dll restored from backup')
    else:
        print('[1] WARNING: no original backup at backup/beta-gui.dll.orig; '
              'restore beta-gui.dll from your ANSA 2026.1 installer/media if needed.')

    # --- locale resources ------------------------------------------------------
    for rel in ['zh-CN/ansa.qm', 'zh-CN/tooltips.json', 'zh-CN/ansa.ts', 'en-US/ansa.qm', 'languages.json']:
        dst = locales / rel
        if not dst.exists():
            continue
        ob = HERE / 'backup' / 'orig_locales' / rel
        repo = HERE / 'native' / 'locales' / rel
        if ob.exists():
            if not args.dry_run:
                shutil.copy2(ob, dst)
            print('[2] restored original', rel)
        elif repo.exists() and I.sha256(dst) == I.sha256(repo):
            if not args.dry_run:
                dst.unlink()
            print('[2] removed', rel)
        else:
            print('[2] preserved (user-modified)', rel)
    zh_dir = locales / 'zh-CN'
    if zh_dir.exists() and not any(zh_dir.iterdir()) and not args.dry_run:
        zh_dir.rmdir()
        print('[2] removed empty zh-CN folder')

    # --- adapter + hook --------------------------------------------------------
    if user is None:
        print('[3] no user profile found; skipped')
    else:
        plugin = user / 'plugins' / 'HanPanel' / 'ribbon_font.py'
        if plugin.exists() and I.sha256(plugin) == I.sha256(HERE / 'native' / 'plugin' / 'ribbon_font.py'):
            if not args.dry_run:
                plugin.unlink()
            print('[3] removed ribbon_font.py')
        elif plugin.exists():
            print('[3] preserved user-modified', plugin)
        hook = user / 'profiles' / 'default' / 'scripts' / 'ANSA_TRANSL.py'
        orig = HERE / 'backup' / 'ANSA_TRANSL.py.original'
        hsrc = HERE / 'native' / 'ANSA_TRANSL.py'
        if hook.exists() and hsrc.exists() and I.sha256(hook) == I.sha256(hsrc) and orig.exists():
            if not args.dry_run:
                shutil.copy2(orig, hook)
            print('[3] restored original ANSA_TRANSL.py')
        else:
            print('[3] hook left as-is (not the installed version)')

    # --- shortcuts -------------------------------------------------------------
    en = Path.home() / 'Desktop' / 'ANSA 2026.1 (English).lnk'
    if en.exists() and not args.dry_run:
        try:
            en.unlink()
            print('[4] removed English shortcut')
        except OSError as exc:
            print('[4] could not remove English shortcut:', exc)
    print('\nRollback done. Reopen ANSA to use the original UI.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
