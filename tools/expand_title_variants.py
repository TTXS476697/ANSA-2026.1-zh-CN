"""Complete case/line-wrap variant coverage for short ribbon-title phrases in ansa.ts.

ANSA wraps ribbon captions with '\\n' (and may change case) before looking them up in
the catalog, so a base phrase alone can miss. Earlier rounds added variants for a subset
of phrases; this script regenerates them for every short multi-word title phrase that
already has a Chinese translation, without overwriting existing translations.

Scope filter: 4..55 chars, no HTML/ punctuation that signals a sentence or tooltip,
at most 8 words. Backup: ../backup/variant_fill_20261229/ (first run only).
Idempotent. Usage: python expand_title_variants.py [--deploy]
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
sys.path.insert(0, str(HERE))
from apply_help_titles import gen_variants  # noqa: E402

PKG = HERE.parent
ZH = PKG / "native" / "locales" / "zh-CN"
TS = ZH / "ansa.ts"
QM = ZH / "ansa.qm"
LRELEASE = Path(r"C:\Users\1\Documents\Codex\2026-12-28\new-chat-3\work\qt5_applications\Qt\bin\lrelease.exe")
ANSA_ZH = Path(r"D:\Program Files (x86)\BETA_CAE_Systems\ansa_2026.1.0\config\locales\zh-CN")
BAK = PKG / "backup" / "variant_fill_20261229"
CTX = ("all", "", "B_Translator")
HAS_CN = re.compile(r"[\u4e00-\u9fff]")


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s.replace("\n", " ")).strip()


def eligible(b: str) -> bool:
    if not (4 <= len(b) <= 55):
        return False
    if any(ch in b for ch in "<>;&{}|"):
        return False
    if b.count(" ") > 7:
        return False
    if b.endswith(".") and len(b.split()) > 3:
        return False
    if b[0].islower() and len(b.split()) > 4:
        return False
    return True


def main() -> int:
    deploy = "--deploy" in sys.argv
    BAK.mkdir(parents=True, exist_ok=True)
    if not (BAK / "ansa.ts").exists():
        shutil.copy2(TS, BAK / "ansa.ts")
        shutil.copy2(QM, BAK / "ansa.qm")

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
        # collect base phrases with Chinese translations from this context
        bases = {}
        for s, m in existing.items():
            tr_el = m.find("translation")
            t = (tr_el.text or "") if tr_el is not None else ""
            if not t or not HAS_CN.search(t):
                continue
            b = norm(s)
            if " " not in b or not eligible(b):
                continue
            bases.setdefault(b.casefold(), (b, t))
        added = 0
        for b, tr in bases.values():
            for v in gen_variants(b):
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
                added += 1
        print(cname or "(empty)", "bases:", len(bases), "variants processed:", added)
    ET.indent(root)
    tmp = ZH / "ansa.ts.tmp"
    tree.write(tmp, encoding="utf-8", xml_declaration=True)
    shutil.move(str(tmp), str(TS))
    subprocess.run([str(LRELEASE), str(TS), "-qm", str(QM)], check=True)
    out = {
        "generated": time.strftime("%Y-%m-%d %H:%M:%S"),
        "changes": len(changes),
        "added": sum(1 for c in changes if c["action"] == "add"),
        "updated": sum(1 for c in changes if c["action"] == "update"),
        "conflicts": len(conflicts),
        "conflict_samples": conflicts[:30],
        "qm_bytes": QM.stat().st_size,
    }
    (HERE / "variant_fill_applied.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("changes:", out["changes"], "added:", out["added"], "conflicts:", out["conflicts"], "qm:", out["qm_bytes"])
    for c in conflicts[:10]:
        print("  CONFLICT", c["context"], repr(c["source"]), repr(c["old"]), "!=", repr(c["new"]))
    if deploy:
        ANSA_ZH.mkdir(parents=True, exist_ok=True)
        shutil.copy2(QM, ANSA_ZH / "ansa.qm")
        print("deployed ansa.qm ->", ANSA_ZH)
    return 0


if __name__ == "__main__":
    sys.exit(main())
