# -*- coding: utf-8 -*-
"""ANSA_TRANSL.py - auto-loaded by ANSA at startup (ANSA 2026.1 / 26.1).

Rewritten 2026-11-07 for ANSA 2026.1.0 (v24 was uninstalled).
Purpose kept identical: one-shot auto-open of a database at GUI startup, so the
result window stays resident (no -execpy, no file argument -> no auto quit).

Mechanism:
  * RUN_ANSA.bat writes the target .ansa path into
        D:\\ANSAMCP\\workspace\\autoopen.txt
  * this hook reads it, calls base.Open(), then deletes the trigger file, so it
    can never fire twice. Without the trigger file a normal launch is untouched.
  * every copy logs its own __file__ so we can tell which location ANSA loaded.
"""

import os
import sys
import time
import traceback

PLUGIN_DIR = r"D:\ANSAMCP\ansa_plugin"
LOG = os.path.join(PLUGIN_DIR, "ansa_transl_autoload.log")
TRIG = r"D:\ANSAMCP\workspace\autoopen.txt"


def _log(msg):
    try:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write("%s %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), msg))
    except Exception:
        pass


_log("HOOK LOADED from %s (py %s)" % (__file__, sys.version.split()[0]))

try:
    # 2026-11-12: ansa64.bat 会先拉起一个 nogui 预处理进程，它读到 trigger 就删，
    # 导致真正的 GUI 主进程读到 "no trigger file"、打开空窗口。只允许 GUI 模式消费。
    _is_gui = False
    try:
        from ansa import guitk as _gtk
        _is_gui = bool(_gtk.BCApplicationIsGuiMode())
    except Exception:
        _is_gui = False
    if not _is_gui:
        _log("nogui launcher: leave trigger untouched")
    if _is_gui and os.path.isfile(TRIG):
        _db = ""
        try:
            with open(TRIG, "r", encoding="utf-8", errors="replace") as _f:
                _db = _f.read().strip().strip('"')
            _log("AUTOOPEN raw=%r" % (_db,))
            _db = _db.replace("/", "\\")
            while "\\\\" in _db:
                _db = _db.replace("\\\\", "\\")
        except Exception:
            pass
        try:
            os.remove(TRIG)
        except Exception:
            pass
        _log("AUTOOPEN requested: %s" % _db)
        if _db and os.path.isfile(_db):
            from ansa import base as _b
            _log("AUTOOPEN rc=%r" % (_b.Open(_db),))
        else:
            _log("AUTOOPEN file not found")
    else:
        _log("no trigger file, normal startup")
except Exception:
    _log("AUTOOPEN FAILED: " + traceback.format_exc())

# --- auto-start of legacy CAE-Agent-Hub ANSA MCP bridge disabled on 2026-12-14 when switching to Huangcsu/ansa-mcp-plugin ---
# backup: D:\ANSAMCP\_backup\old_ansa_mcp_20261214\profile-scripts-ANSA_TRANSL.py


# Ribbon group-label typography (style only; no language handling).
# Aligns the third-level section captions with the first-level tabs via ribbon_font.py.
try:
    import sys as _an_sys
    _an_sys.path.insert(0, r'C:\Users\1\.BETA\version_26.10.000\ANSA\plugins\HanPanel')
    import ribbon_font
except Exception:
    _log(traceback.format_exc())
