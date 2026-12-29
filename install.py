#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ANSA 2026.1 Simplified-Chinese UI — installer (Windows, generic).

What it does (close ANSA first):
  1. Auto-detects the ANSA 2026.1.0 install and the shared libs (beta-gui.dll).
     Override with --ansa-dir PATH or the ANSA_HOME environment variable.
  2. (default) Applies the 4 byte patches to shared_2026.1.0/win64/beta-gui.dll so that
     ANSA's own B_TranslatorHandler installs the zh-CN catalog during application
     construction, and the file-dialog sidebar text patch. The original DLL is backed up
     once to backup/beta-gui.dll.orig (git-ignored).  Unknown DLL builds are refused.
  3. Copies the locale resources into <ANSA>/config/locales/ (languages.json, zh-CN, en-US).
  4. Installs native/plugin/ribbon_font.py into the user profile and the ANSA_TRANSL.py hook
     (font/title/dialog runtime adapter, loaded only through the hook).
  5. Creates/refreshes the desktop shortcuts (default = Chinese, plus an English shortcut
     that passes --language en-US).

Usage:
  python install.py
  python install.py --ansa-dir "D:\\Program Files (x86)\\BETA_CAE_Systems\\ansa_2026.1.0"
  python install.py --no-dll        # resources/hook only (Chinese UI will NOT auto-load)
  python install.py --dry-run       # show what would be done
  python install.py --force         # overwrite modified hook / shortcut
Rollback: python uninstall.py
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIG_SHA = '648de18f703a004dc58ab072b8a47ae2fc6b5e18b9529c3aa2ea8ed9bfde8a67'
PATCHED4_SHA = 'dbc1c4667671c20a110fbf512dadaf09347a036d25d53112ad2e4ca7fe8a91df'
FULL_SHA = '0362b18f8bdbd6ee4ae3e9e4639707ba9fd7cb1a7e6402e0cc6cf6227a5ea91e'
CANDIDATE_ROOTS = [
    Path(r'D:\Program Files (x86)\BETA_CAE_Systems'),
    Path(r'C:\Program Files\BETA_CAE_Systems'),
    Path(r'C:\Program Files (x86)\BETA_CAE_Systems'),
    Path(r'D:\Program Files\BETA_CAE_Systems'),
]
RESOURCE_FILES = ['languages.json', 'zh-CN/ansa.qm', 'zh-CN/tooltips.json', 'en-US/ansa.qm']


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def ansa_running() -> bool:
    try:
        out = subprocess.check_output(['tasklist', '/FI', 'IMAGENAME eq ansa_win64.exe'],
                                      stderr=subprocess.DEVNULL).decode('mbcs', 'ignore')
        return 'ansa_win64.exe' in out.lower()
    except Exception:
        raise RuntimeError('Cannot verify ANSA process state')


def find_ansa_dir(arg=None) -> Path:
    cands = []
    if arg:
        cands = [Path(arg)]
    elif os.environ.get('ANSA_HOME'):
        cands = [Path(os.environ['ANSA_HOME'])]
    else:
        for root in CANDIDATE_ROOTS:
            for name in ('ansa_2026.1.0', 'ansa_2026.1', 'ansa_2026.0'):
                cands.append(root / name)
    for d in cands:
        if (d / 'ansa64.bat').is_file():
            return d
    raise SystemExit('ANSA 2026.1 install not found. Pass --ansa-dir "X:\\...\\ansa_2026.1.0" '
                     '(folder that contains ansa64.bat). Tried: ' + ', '.join(str(c) for c in cands))


def find_shared_win64(ansa_dir: Path) -> Path:
    cands = []
    if os.environ.get('ANSA_SHARED_WIN64'):
        cands.append(Path(os.environ['ANSA_SHARED_WIN64']))
    cands += [ansa_dir.parent / 'shared_2026.1.0' / 'win64',
              ansa_dir.parent.parent / 'shared_2026.1.0' / 'win64']
    cands += [root / 'shared_2026.1.0' / 'win64' for root in CANDIDATE_ROOTS]
    for c in cands:
        if (c / 'beta-gui.dll').is_file():
            return c
    raise SystemExit('shared_2026.1.0\\win64\\beta-gui.dll not found. '
                     'Set ANSA_SHARED_WIN64 to the folder that contains beta-gui.dll.')


def find_user_ansa():
    if os.environ.get('USER_ANSA_DIR'):
        d = Path(os.environ['USER_ANSA_DIR'])
        return d if d.is_dir() else None
    cands = [p for p in Path.home().glob('.BETA/version_*/ANSA') if p.is_dir()]
    cands.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    return cands[0] if cands else None


def make_lnk(path: Path, target: Path, arguments: str = '', workdir: str = '') -> None:
    ps = ("$s=(New-Object -ComObject WScript.Shell).CreateShortcut('%s'); "
          "$s.TargetPath='%s'; $s.Arguments='%s'; $s.WorkingDirectory='%s'; $s.Save()" % (
              str(path), str(target), arguments, workdir or str(target.parent)))
    subprocess.run(['powershell', '-NoProfile', '-Command', ps], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main() -> int:
    ap = argparse.ArgumentParser(description='Install ANSA 2026.1 Simplified-Chinese UI')
    ap.add_argument('--ansa-dir', help='ANSA install folder (contains ansa64.bat)')
    ap.add_argument('--no-dll', action='store_true', help='do not patch shared beta-gui.dll (Chinese UI will not auto-load)')
    ap.add_argument('--no-shortcut', action='store_true', help='do not create desktop shortcuts')
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--force', action='store_true', help='overwrite modified hook/shortcuts')
    args = ap.parse_args()

    if ansa_running():
        print('ERROR: ANSA is running. Close ANSA (ansa_win64.exe) first.')
        return 1
    ansa = find_ansa_dir(args.ansa_dir)
    shared = find_shared_win64(ansa)
    gui_dll = shared / 'beta-gui.dll'
    locales = ansa / 'config' / 'locales'
    user = find_user_ansa()
    hook = (user / 'profiles' / 'default' / 'scripts' / 'ANSA_TRANSL.py') if user else None
    plugin_dir = (user / 'plugins' / 'HanPanel') if user else None
    print('ANSA       :', ansa)
    print('shared libs:', shared)
    print('user profile:', user)

    # --- 1. shared DLL patches -------------------------------------------------
    if args.no_dll:
        print('[1] DLL patch skipped (--no-dll); zh-CN will NOT auto-load.')
    else:
        cur = sha256(gui_dll)
        if cur not in (ORIG_SHA, PATCHED4_SHA, FULL_SHA):
            print('ERROR: unknown beta-gui.dll build (sha256 %s). Refusing to patch.' % cur)
            print('      This package was made for ANSA 2026.1.0 (Windows x64) with the tested DLL hash.')
            return 1
        bak = HERE / 'backup' / 'beta-gui.dll.orig'
        if args.dry_run:
            print('[1] would patch beta-gui.dll (current %s...)' % cur[:12])
        else:
            if not bak.exists() and cur == ORIG_SHA:
                shutil.copy2(gui_dll, bak)
                print('[1] backed up original DLL ->', bak)
            manifest = json.loads((HERE / 'backup' / 'beta-gui.patch.json').read_text(encoding='utf-8'))
            data = bytearray(gui_dll.read_bytes())
            for p in manifest['patches']:
                off = int(p['offset'], 16)
                old = bytes.fromhex(p['original'])
                new = bytes.fromhex(p['patched'])
                now = bytes(data[off:off + len(old)])
                if now == new:
                    continue
                if now != old:
                    print('ERROR: unexpected bytes at %s (%s). DLL build differs from the tested one; no changes made.' % (p['offset'], now.hex()))
                    return 1
                data[off:off + len(old)] = new
            # sidebar text patch (beta-gui.dll only; beta-common is intentionally untouched)
            spec = importlib.util.spec_from_file_location('creo_ui_text', HERE / 'tools' / 'apply_creo_ui_text_patch.py')
            ui = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(ui)
            data = ui.build('beta-gui.dll', bytes(data))
            new_hash = sha256_bytes(data)
            if new_hash != cur:
                with open(gui_dll, 'wb') as f:
                    f.write(data)
                print('[1] beta-gui.dll patched ->', new_hash)
            else:
                print('[1] beta-gui.dll already patched:', new_hash)

    # --- 2. locale resources ---------------------------------------------------
    for rel in RESOURCE_FILES:
        src = HERE / 'native' / 'locales' / rel
        dst = locales / rel
        if args.dry_run:
            print('[2] would copy', rel, '->', dst)
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        if not dst.exists() or sha256(src) != sha256(dst):
            if dst.exists():
                ob = HERE / 'backup' / 'orig_locales' / rel
                if not ob.exists():
                    ob.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(dst, ob)
            shutil.copy2(src, dst)
        print('[2] locale resource:', rel, 'OK')

    # --- 3. runtime adapter + hook --------------------------------------------
    if user is None:
        print('[3] WARNING: no ANSA user profile (~/.BETA/version_*/ANSA) found. '
              'Start ANSA once, then re-run install.py to install ribbon_font.py / ANSA_TRANSL.py.')
    else:
        plugin = plugin_dir / 'ribbon_font.py'
        hook_src = HERE / 'native' / 'ANSA_TRANSL.py'
        if args.dry_run:
            print('[3] would install ribbon_font.py ->', plugin, '; hook ->', hook)
        else:
            plugin_dir.mkdir(parents=True, exist_ok=True)
            shutil.copy2(HERE / 'native' / 'plugin' / 'ribbon_font.py', plugin)
            print('[3] ribbon_font.py ->', plugin)
            orig_hook = HERE / 'backup' / 'ANSA_TRANSL.py.original'
            if hook.exists() and sha256(hook) not in (sha256(hook_src), sha256(orig_hook)) and not args.force:
                print('[3] hook is user-modified; preserving it (use --force to replace):', hook)
            else:
                hook.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(hook_src, hook)
                print('[3] ANSA_TRANSL.py hook installed')

    # --- 4. shortcuts ----------------------------------------------------------
    if args.no_shortcut:
        print('[4] shortcuts skipped')
    elif not args.dry_run:
        desktop = Path.home() / 'Desktop'
        desktop.mkdir(parents=True, exist_ok=True)
        lnk = desktop / 'ANSA 2026.1.lnk'
        make_lnk(lnk, ansa / 'ansa64.bat')
        print('[4] shortcut:', lnk)
        en = desktop / 'ANSA 2026.1 (English).lnk'
        make_lnk(en, ansa / 'ansa64.bat', '--language en-US')
        print('[4] English shortcut:', en)
    print('\nDone. Launch ANSA from the desktop shortcut (default = zh-CN).')
    print('English UI: ansa64.bat --language en-US')
    print('Optional: Settings (Ctrl+I) -> GUI settings -> Sizing and Scaling -> Ribbon = Large')
    print('Check: python verify.py     Rollback: python uninstall.py')
    return 0


if __name__ == '__main__':
    sys.exit(main())
