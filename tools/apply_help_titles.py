"""Add help-index command titles (with case + line-wrap variants) to ansa.ts and rebuild ansa.qm.

Source: ANSA 2026.1 built-in Sphinx help (menuselection spans) -> 983 distinct page titles;
424 had no Chinese base phrase in ansa.ts. help_titles_zh.json holds the new translations
and the deliberate keep-English list. Variants are required because ANSA wraps ribbon
captions with '\\n' before looking them up in the catalog; a bare base phrase does not hit.

Idempotent: existing Chinese translations are never overwritten (conflicts are reported).
Backup: ../backup/help_titles_20261229/{ansa.ts,ansa.qm,tooltips.json} (first run only).

Usage: python apply_help_titles.py [--deploy] [--audit-dir DIR]
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
ZH = PKG / "native" / "locales" / "zh-CN"
TS = ZH / "ansa.ts"
QM = ZH / "ansa.qm"
SRC = HERE / "help_titles_zh.json"
LRELEASE = Path(r"C:\Users\1\Documents\Codex\2026-12-28\new-chat-3\work\qt5_applications\Qt\bin\lrelease.exe")
ANSA_ZH = Path(r"D:\Program Files (x86)\BETA_CAE_Systems\ansa_2026.1.0\config\locales\zh-CN")
BAK = PKG / "backup" / "help_titles_20261229"
CTX = ("all", "", "B_Translator")
HAS_CN = re.compile(r"[\u4e00-\u9fff]")
WS = re.compile(r"\s+")
SLASH_OPTS = ("/", " / ", "/\n", "\n/", " /\n", "\n/ ")
SLASH_OPTS_MULTI = ("/", " / ", "/\n", "\n/")


def fold(s: str) -> str:
    return WS.sub(" ", s).strip().casefold()


def case_variants(s: str):
    out = []

    def add(x):
        if x and x not in out:
            out.append(x)

    add(s)
    add(s.lower())
    add(s.upper())
    words = s.split(" ")
    add(" ".join(w[:1].upper() + w[1:].lower() if w else w for w in words))  # Title Case
    add(s[:1].upper() + s[1:].lower())  # Sentence case
    add(" ".join([words[0][:1].upper() + words[0][1:].lower()] + [w.lower() for w in words[1:]]))
    # keep acronyms intact: capitalize word initials without touching the rest
    cap = lambda w: w[:1].upper() + w[1:] if w else w
    add(" ".join(cap(w) for w in words))  # "in META Viewer" -> "In META Viewer"
    add(" ".join([cap(words[0])] + words[1:]))  # only first word capitalized
    # ANSA headline style: capitalize content words, keep short function words lower
    # ("THIN CROSS SECTION TO SOLID" -> "Thin Cross Section to Solid")
    small = {"to", "and", "of", "for", "in", "on", "at", "with", "by", "from", "the", "a", "an", "or", "vs"}
    low_words = [w.lower() for w in words]
    add(" ".join((w[:1].upper() + w[1:]) if (i == 0 or w not in small) else w
                 for i, w in enumerate(low_words)))
    return out


def slash_variants(c: str):
    if "/" not in c:
        return [c]
    parts = c.split("/")
    n = len(parts) - 1
    if n == 1:
        return [parts[0] + o + parts[1] for o in SLASH_OPTS]
    # many slashes: keep uniform shape to avoid combinatorial blow-up
    return [o.join(parts) for o in SLASH_OPTS_MULTI]


def wrap_variants(s: str):
    """All ways to turn a subset of spaces into '\\n' (bounded for long captions)."""
    idx = [i for i, ch in enumerate(s) if ch == " "]
    k = len(idx)
    if k == 0:
        return {s}
    if k <= 5:
        masks = range(1 << k)
    elif k == 6:
        masks = range(1 << k)
    else:
        masks = {0, (1 << k) - 1}
        for i in range(k):
            masks.add(1 << i)
        for i in range(k):
            for j in range(i + 1, k):
                masks.add((1 << i) | (1 << j))
        # balanced two/three-line splits
        for cut in range(1, k):
            masks.add((1 << cut) - 1)
    out = set()
    for mask in masks:
        chars = list(s)
        for bit, pos in enumerate(idx):
            if mask >> bit & 1:
                chars[pos] = "\n"
        out.add("".join(chars))
    # ANSA can also wrap at a slash itself; add those that are not already covered
    return out


def gen_variants(base: str):
    res = []
    seen = set()
    for c in case_variants(base):
        for sf in slash_variants(c):
            for v in wrap_variants(sf):
                if v not in seen:
                    seen.add(v)
                    res.append(v)
    return res


def audit_coverage(titles, kept, audit_dir: Path | None):
    """Check that every help title in missing_titles.json is either translated or kept."""
    src = None
    for fn in ("missing_titles_before_fill.json", "missing_titles.json"):
        if audit_dir and (audit_dir / fn).is_file():
            src = audit_dir / fn
            break
    if src is None:
        return {}
    missing = json.loads(src.read_text(encoding="utf-8"))
    trans = {fold(k) for k in titles}
    keep = {fold(k) for v in kept.values() for k in v}
    unaccounted = []
    for r in missing:
        f = fold(r["title"])
        if f not in trans and f not in keep:
            # a properly translated variant may already cover it
            unaccounted.append(r["title"])
    return {"missing_titles": len(missing), "unaccounted": unaccounted}


def main() -> int:
    deploy = "--deploy" in sys.argv
    audit_dir = None
    if "--audit-dir" in sys.argv:
        audit_dir = Path(sys.argv[sys.argv.index("--audit-dir") + 1])

    data = json.loads(SRC.read_text(encoding="utf-8"))
    titles = data["titles"]
    kept = data.get("kept_english", {})
    audit = audit_coverage(titles, kept, audit_dir)

    BAK.mkdir(parents=True, exist_ok=True)
    if not (BAK / "ansa.ts").exists():
        shutil.copy2(TS, BAK / "ansa.ts")
        shutil.copy2(QM, BAK / "ansa.qm")
        shutil.copy2(ZH / "tooltips.json", BAK / "tooltips.json")

    tree = ET.parse(TS)
    root = tree.getroot()
    changes = []
    conflicts = []
    for ctx in root.findall("context"):
        cname = ctx.findtext("name") or ""
        if cname not in CTX:
            continue
        existing = {}
        for m in ctx.findall("message"):
            existing[m.findtext("source") or ""] = m
        for src, tr in titles.items():
            for v in gen_variants(src):
                m = existing.get(v)
                if m is not None:
                    tr_el = m.find("translation")
                    old = (tr_el.text or "") if tr_el is not None else ""
                    if HAS_CN.search(old):
                        if old != tr:
                            conflicts.append({"context": cname, "source": v, "old": old, "new": tr})
                        continue
                    if tr_el is None:
                        tr_el = ET.SubElement(m, "translation")
                    tr_el.text = tr
                    changes.append({"context": cname, "source": v, "old": old, "new": tr, "action": "update"})
                else:
                    msg = ET.SubElement(ctx, "message")
                    ET.SubElement(msg, "source").text = v
                    ET.SubElement(msg, "translation").text = tr
                    changes.append({"context": cname, "source": v, "old": "", "new": tr, "action": "add"})
                    existing[v] = msg
    ET.indent(root)
    tmp = ZH / "ansa.ts.tmp"
    tree.write(tmp, encoding="utf-8", xml_declaration=True)
    shutil.move(str(tmp), str(TS))
    subprocess.run([str(LRELEASE), str(TS), "-qm", str(QM)], check=True)
    out = {
        "generated": time.strftime("%Y-%m-%d %H:%M:%S"),
        "titles": len(titles),
        "changes": len(changes),
        "added": sum(1 for c in changes if c["action"] == "add"),
        "updated": sum(1 for c in changes if c["action"] == "update"),
        "conflicts": conflicts,
        "audit": audit,
        "qm_bytes": QM.stat().st_size,
        "samples": [c for c in changes if c["context"] == "all"][:80],
    }
    (HERE / "help_titles_applied.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("titles:", len(titles), "variants added:", out["added"], "updated:", out["updated"], "conflicts:", len(conflicts))
    print("qm:", QM.stat().st_size, "bytes")
    if audit:
        print("help titles audit: missing", audit.get("missing_titles"), "unaccounted", len(audit.get("unaccounted", [])))
        for t in audit.get("unaccounted", [])[:40]:
            print("   UNACCOUNTED", repr(t))
    for c in conflicts[:15]:
        print("  CONFLICT", repr(c["source"]), repr(c["old"]), "!=", repr(c["new"]))
    if deploy:
        ANSA_ZH.mkdir(parents=True, exist_ok=True)
        shutil.copy2(QM, ANSA_ZH / "ansa.qm")
        print("deployed ansa.qm ->", ANSA_ZH)
    return 0


if __name__ == "__main__":
    sys.exit(main())
