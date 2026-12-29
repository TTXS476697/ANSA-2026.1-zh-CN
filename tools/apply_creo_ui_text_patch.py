"""Creo-style UI text patch for ANSA 2026.1 shared libraries (2026-12-29).

Why: the B_FileDialog side panel and the file-type filter are painted from string
literals inside beta-gui.dll / beta-common.dll; they never reach ansa.qm (their
translations already exist there but are not looked up). These are plain display
strings, not translation keys, so we replace them in place with Chinese text that
fits the original zero-padded slots. UTF-16 slots keep their original unit length
(trailing spaces are invisible in the list), so all length prefixes stay valid.

Files touched (base = shared_2026.1.0\\win64):
  beta-gui.dll     sidebar labels: Recent places / Bookmarks / Computer / Places /
                   Network places (UTF-8 ASCII slots) and User Home / Documents /
                   Pictures / Downloads / Desktop (UTF-16LE slots)

NOT touched: the "All Supported Files" filter label in beta-common.dll doubles as
the filter's matching key. Replacing it with Chinese (tested 2026-12-29) made the
filter show "*所有支持文件" and the file list go empty; it was reverted. The filter
label therefore stays English.

The 4 existing startup patches in beta-gui.dll are untouched; its expected
post-patch SHA256 is recorded in creo_ui_text.patch.json.

Usage:
  python apply_creo_ui_text_patch.py --out-dir DIR      # build patched copies only
  python apply_creo_ui_text_patch.py --apply            # require ANSA closed; write DLLs
  python apply_creo_ui_text_patch.py --apply --hot      # try rename+replace with ANSA running
  python apply_creo_ui_text_patch.py --revert           # restore pre-text-patch DLLs
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
SHARED = Path(r"D:\Program Files (x86)\BETA_CAE_Systems\shared_2026.1.0\win64")
BAK = PKG / "backup" / "creo_ui_text_20261229"
MANIFEST = HERE / "creo_ui_text.patch.json"

# base sha256 of the DLLs before this text patch (beta-gui already has the 4 startup bytes)
BASE = {
    "beta-gui.dll": "dbc1c4667671c20a110fbf512dadaf09347a036d25d53112ad2e4ca7fe8a91df",
    "beta-common.dll": None,  # filled at first run
}

# (offset, old bytes, new bytes) ; new must have exactly the same length
PATCHES = {
    "beta-gui.dll": [
        # ---- UTF-8 ASCII slots (sidebar labels) ----
        (0x1474758, b"Bookmarks" + b"\x00" * 7,
         "书签".encode("utf-8") + b"\x00" * 10),
        (0x147a860, b"Computer" + b"\x00" * 4,
         "电脑".encode("utf-8") + b"\x00" * 6),
        (0x147a86c, b"Places" + b"\x00" * 6,
         "位置".encode("utf-8") + b"\x00" * 6),
        (0x147a878, b"Network places" + b"\x00" * 2,
         "网络位置".encode("utf-8") + b"\x00" * 4),
        (0x147a958, b"Recent places" + b"\x00" * 3,
         "最近位置".encode("utf-8") + b"\x00" * 4),
        # ---- UTF-16LE slots (Qt place items), same number of UTF-16 units ----
        (0x37104f0, "User Home".encode("utf-16le"),
         ("用户主目录" + " " * 4).encode("utf-16le")),
        (0x3710520, "Documents".encode("utf-16le"),
         ("文档" + " " * 7).encode("utf-16le")),
        (0x3710550, "Pictures".encode("utf-16le"),
         ("图片" + " " * 6).encode("utf-16le")),
        (0x3710580, "Downloads".encode("utf-16le"),
         ("下载" + " " * 7).encode("utf-16le")),
        (0x37105b0, "Desktop".encode("utf-16le"),
         ("桌面" + " " * 5).encode("utf-16le")),
    ],
}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def load_or_init_manifest():
    if MANIFEST.exists():
        return json.loads(MANIFEST.read_text(encoding="utf-8"))
    m = {"created": "2026-12-29", "files": {}}
    for name in PATCHES:
        p = SHARED / name
        data = p.read_bytes()
        m["files"][name] = {"base_sha256": sha256_bytes(data), "size": len(data), "patches": []}
    MANIFEST.write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    return m


def build(name: str, base_bytes: bytes) -> bytes:
    data = bytearray(base_bytes)
    for off, old, new in PATCHES[name]:
        if len(old) != len(new):
            raise SystemExit(f"{name} @{off:#x}: length mismatch {len(old)} != {len(new)}")
        cur = bytes(data[off:off + len(old)])
        if cur == new:
            continue
        if cur != old:
            raise SystemExit(f"{name} @{off:#x}: unexpected bytes {cur.hex()} (expected {old.hex()})")
        data[off:off + len(old)] = new
    return bytes(data)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--hot", action="store_true", help="try rename+replace although ANSA is running")
    ap.add_argument("--revert", action="store_true")
    ap.add_argument("--from-backup", action="store_true", help="rebuild from backup/<name>.before_text")
    ap.add_argument("--only", help="comma separated file names to process")
    args = ap.parse_args()
    BAK.mkdir(parents=True, exist_ok=True)
    if args.revert:
        ok = True
        for name, item in json.loads(MANIFEST.read_text(encoding="utf-8"))["files"].items():
            src = BAK / (name + ".before_text")
            dst = SHARED / name
            if not src.exists():
                print("missing backup", src)
                ok = False
                continue
            try:
                shutil.copy2(src, dst)
                print("reverted", name, sha256_file(dst))
            except OSError as exc:
                print("revert failed (close ANSA first?):", name, exc)
                ok = False
        return 0 if ok else 1

    manifest = load_or_init_manifest()
    built = {}
    names = [n.strip() for n in args.only.split(",")] if args.only else list(PATCHES)
    for name in names:
        if name not in PATCHES:
            raise SystemExit(f"unknown file {name}")
        p = SHARED / name
        if args.from_backup and (BAK / (name + ".before_text")).exists():
            data = (BAK / (name + ".before_text")).read_bytes()
        else:
            data = p.read_bytes()
        base_info = manifest["files"][name]
        if base_info["base_sha256"] not in (sha256_bytes(data), base_info.get("patched_sha256")):
            print(f"WARNING: {name} is neither the expected base nor the expected patched version.")
        new = build(name, data)
        built[name] = new
        print(f"{name}: base {sha256_bytes(data)[:16]} -> patched {sha256_bytes(new)[:16]} ({len(new)} bytes)")
        if args.out_dir:
            out = Path(args.out_dir)
            out.mkdir(parents=True, exist_ok=True)
            (out / name).write_bytes(new)
        if args.apply:
            bak = BAK / (name + ".before_text")
            if not bak.exists() and sha256_bytes(data) == base_info["base_sha256"]:
                shutil.copy2(p, bak)
            try:
                if args.hot:
                    # rename old file aside (allowed for mapped images on NTFS), then place the new file
                    aside = SHARED / (name + f".creo_old_{int(time.time())}")
                    os.rename(p, aside)
                    shutil.copy2(out / name, p) if args.out_dir else p.write_bytes(new)
                    print(f"{name}: hot-replaced; old file kept at {aside.name}")
                else:
                    p.write_bytes(new)
                    print(f"{name}: written")
            except OSError as exc:
                print(f"{name}: write failed: {exc}")
                if args.hot:
                    # try to restore the original name if the rename happened but copy failed
                    cands = sorted(SHARED.glob(name + ".creo_old_*"))
                    if cands and not p.exists():
                        os.rename(cands[-1], p)
                return 1
    # update manifest after successful build/apply
    if args.apply:
        for name in names:
            info = manifest["files"][name]
            info["patched_sha256"] = sha256_bytes(built[name])
            info["patches"] = [{"offset": hex(off), "old_len": len(old), "new_sha_ok": True} for off, old, new in PATCHES[name]]
            info.pop("base_sha256_backup", None)
        manifest["applied_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
        MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
        print("manifest updated:", MANIFEST)
    return 0


if __name__ == "__main__":
    sys.exit(main())
