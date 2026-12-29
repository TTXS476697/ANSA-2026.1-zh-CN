"""Creo-style localization polish for ANSA 2026.1 zh-CN (2026-12-29).

Borrowed from PTC Creo 10 official Simplified-Chinese resources
(Common Files\\text\\chinese_cn):
  * menu mnemonics stay available as "中文(&X)" instead of a bare translation
  * dialog-opening ellipses ("...") are kept
  * labels keep their trailing full-width colon
  * brand / standard names stay verbatim (Fidelity Flow, Visual Studio Code, FMVSS 201U)
  * one term per concept, matching the main ANSA catalog (contact=接触, assembly=装配,
    CONS=拓扑边, Map=映射, Volume=体, Surface=曲面, Edge=边, Skin=蒙皮 ...)

The script edits only the package files:
  native/locales/zh-CN/ansa.ts       -> rebuilt into ansa.qm with lrelease
  native/locales/zh-CN/tooltips.json
and writes tools/creo_revisions_zh.json + tools/creo_revisions_report.md.

Usage:  python apply_creo_style.py [--deploy]
        --deploy also copies ansa.qm + tooltips.json into the ANSA install tree.
A byte copy of the pre-change files is in backup/creo_style_20261229/.
"""
from __future__ import annotations

import copy
import json
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
ZH = PKG / "native" / "locales" / "zh-CN"
TS = ZH / "ansa.ts"
TT = ZH / "tooltips.json"
BAK = PKG / "backup" / "creo_style_20261229"
LRELEASE = Path(r"C:\Users\1\Documents\Codex\2026-12-28\new-chat-3\work\qt5_applications\Qt\bin\lrelease.exe")
ANSA_ZH = Path(r"D:\Program Files (x86)\BETA_CAE_Systems\ansa_2026.1.0\config\locales\zh-CN")
EN_TT = Path(r"D:\Program Files (x86)\BETA_CAE_Systems\ansa_2026.1.0\config\locales\en-US\tooltips.json")
CTX = ("all", "", "B_Translator")

# ---------------------------------------------------------------- ansa.ts rules
# Creo style: keep the original Alt mnemonic as a parenthesised suffix.
MNEMONIC = {
    "&Close": "关闭(&C)",
    "&Move": "移动(&M)",
    "&Restore": "还原(&R)",
    "&Size": "尺寸(&S)",
    "Ma&ximize": "最大化(&X)",
    "Mi&nimize": "最小化(&N)",
    "&Open": "打开(&O)",
    "&Open...": "打开(&O)...",
    "&Recent places": "最近位置(&R)",
    "&Recent Places": "最近位置(&R)",
    "&Bookmarks": "书签(&B)",
    "&Places": "位置(&P)",
}

# Dialog-opening ellipses that were dropped by the earlier batch translation.
ELLIPSIS = {
    "Import Results...": "导入结果...",
    "Import\nResults...": "导入结果...",
    "Other ...": "其他...",
    "Other\n...": "其他...",
    "Search for Functions, Filters and more...": "搜索功能、过滤器等...",
    "Search\nfor Functions, Filters and more...": "搜索功能、过滤器等...",
    "Search for\nFunctions, Filters and more...": "搜索功能、过滤器等...",
    "Search for Functions,\nFilters and more...": "搜索功能、过滤器等...",
    "Search for Functions, Filters\nand more...": "搜索功能、过滤器等...",
    "Search for Functions, Filters and\nmore...": "搜索功能、过滤器等...",
    "Open...": "打开...",
    "Open ...": "打开...",
    "&Open...": "打开(&O)...",
    "Drop files here to open...": "将文件拖到此处打开...",
}
# "Remove Duplicat..." is a width-truncated button label, not an ellipsis action.
ELLIPSIS_WHITELIST = {"Remove Duplicat..."}

# Replaced the product/standard name with a concatenated spelling: restore verbatim.
BRAND_EXACT = {
    "Visual Studio Code": "Visual Studio Code",
    "FMVSS 201U": "FMVSS 201U",
    "FMVSS 226": "FMVSS 226",
}

# Main catalog already uses 曲面 for surface; align the remaining "表面" entries.
MAIN_TERMS = {
    "表面位移": "曲面位移",
    "表面域": "曲面域",
    "表面场": "曲面场",
    "表面路径": "曲面路径",
}

# ------------------------------------------------------------- tooltips rules
# Ordered plain replacements on descriptions (after that, whole-sentence overrides).
TOOLTIP_RULES = [
    ("项目热点", "投影热点"),
    ("联系人", "接触"),
    ("通讯录", "接触"),
    ("程序集", "装配"),
    ("集合点", "装配点"),
    ("缺点", "拓扑边"),
    ("地图", "映射"),
    ("边缘", "边"),
    ("表面", "曲面"),
    ("盒曲面", "盒体曲面"),
    ("皮肤", "蒙皮"),
    ("免费", "自由"),
    ("括号", "支架"),
    ("发布", "释放"),
    ("补丁", "补片"),
    ("解决方案", "求解"),
    ("体积单元", "单元"),
    ("体积实体", "体"),
    ("卷实体", "体"),
    ("所选卷", "所选体"),
    ("删除卷", "删除体"),
    ("体积定义", "体的定义"),
    ("主体积", "主体"),
    ("体积边界", "体边界"),
    ("从体积中", "从体中"),
    ("定义的体积", "已定义的体"),
    ("选定的体积", "所选体"),
    ("检测体积实体", "检测体"),
    ("体积对于", "体对于"),
    # second review pass (2026-12-29): remaining machine-translation slips
    ("荷载", "载荷"),
    ("工况积分", "载荷工况点"),
    ("下部结构", "子结构"),
    ("液量", "流体体积"),
    ("三元组", "三角形"),
    ("联系表", "接触表"),
    ("联系接口", "接触接口"),
    ("机构交互", "接触交互"),
    ("防水", "水密"),
    ("集中质量元", "集中质量单元"),
]


def load_overrides() -> dict:
    data = json.loads((HERE / "creo_terms_zh.json").read_text(encoding="utf-8"))
    return data["overrides"]


def fix_ts(tree: ET.ElementTree, rev: list) -> Counter:
    stats = Counter()
    for ctx in tree.getroot().findall("context"):
        cname = ctx.findtext("name") or ""
        if cname not in CTX:
            continue
        for m in ctx.findall("message"):
            src = m.findtext("source") or ""
            tr_el = m.find("translation")
            if tr_el is None:
                continue
            old = tr_el.text or ""
            new = old
            rules = []
            # 1. mnemonic style
            if src in MNEMONIC and old != MNEMONIC[src] and "(&" not in old:
                new = MNEMONIC[src]
                rules.append("mnemonic")
            # 2. ellipsis
            if src in ELLIPSIS and src not in ELLIPSIS_WHITELIST:
                if not (old.strip().endswith("...") or old.strip().endswith("…")):
                    cand = ELLIPSIS[src]
                    if new != old and "(&" in new:
                        cand = new
                    new = cand
                    rules.append("ellipsis")
            # 3. brand / standard names
            if src in BRAND_EXACT and new != BRAND_EXACT[src]:
                new = BRAND_EXACT[src]
                rules.append("brand")
            if re.search(r"fidelity\s*flow", src, re.I) and "flow" in new.lower():
                fixed = new
                if fixed.startswith("FidelityFlow"):
                    rest = fixed[len("FidelityFlow"):].strip()
                    fixed = "Fidelity Flow" + (" " + rest if rest else "")
                elif fixed.startswith("Flow"):
                    rest = fixed[len("Flow"):].strip()
                    fixed = "Fidelity Flow" + (" " + rest if rest else "")
                if fixed != new:
                    new = fixed
                    rules.append("brand")
            # 4. main-catalog term alignment
            for a, b in MAIN_TERMS.items():
                if a in new:
                    new = new.replace(a, b)
                    rules.append("term:" + a)
            # 5. trailing colon of labels
            if src.rstrip().endswith(":") and not new.rstrip().endswith((":", "：")):
                new = new.rstrip() + "："
                rules.append("colon")
            if new != old:
                tr_el.text = new
                rev.append({"context": cname, "source": src, "old": old, "new": new, "rules": sorted(set(rules))})
                for r in set(rules):
                    stats[r.split(":")[0]] += 1
    return stats


def fix_tooltips(tt: dict, overrides: dict, rev: list) -> Counter:
    stats = Counter()
    at = tt["ActionsTooltips"]
    missing = [k for k in overrides if k not in at]
    if missing:
        raise SystemExit(f"override keys missing from tooltips.json: {missing}")
    for key, item in at.items():
        old = item["description"]
        new = old.replace("\u200b", "")
        if new != old:
            stats["zero-width"] += 1
        for a, b in TOOLTIP_RULES:
            if a in new:
                new = new.replace(a, b)
                stats["rule"] += 1
        new = re.sub(r"\bMorph\b", "变形", new)
        if key in overrides:
            new = overrides[key]
            stats["override"] += 1
        if new != old:
            item["description"] = new
            rev.append({"key": key, "old": old, "new": new})
            stats["changed"] += 1
    return stats


def main() -> int:
    deploy = "--deploy" in sys.argv
    if not (BAK / "ansa.ts").exists():
        raise SystemExit(f"pre-change backup missing: {BAK}")
    overrides = load_overrides()

    # --- ansa.ts -------------------------------------------------------------
    tree = ET.parse(TS)
    rev_ts: list = []
    stats_ts = fix_ts(tree, rev_ts)
    ET.indent(tree.getroot())
    tmp_ts = ZH / "ansa.ts.tmp"
    tree.write(tmp_ts, encoding="utf-8", xml_declaration=True)
    shutil.move(str(tmp_ts), str(TS))
    subprocess.run([str(LRELEASE), str(TS), "-qm", str(ZH / "ansa.qm")], check=True)

    # --- tooltips.json -------------------------------------------------------
    tt = json.loads(TT.read_text(encoding="utf-8"))
    rev_tt: list = []
    stats_tt = fix_tooltips(tt, overrides, rev_tt)
    TT.write_text(json.dumps(tt, ensure_ascii=False, indent=1), encoding="utf-8")

    out = {
        "generated": "2026-12-29",
        "reference": "PTC Creo 10.0 official zh-CN resources (Common Files/text/chinese_cn)",
        "ansa_ts": {"changed_messages": len(rev_ts), "rules": dict(stats_ts), "changes": rev_ts},
        "tooltips": {"changed_descriptions": len(rev_tt), "stats": dict(stats_tt), "changes": rev_tt},
    }
    (HERE / "creo_revisions_zh.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")

    # --- human-readable report ----------------------------------------------
    lines = [
        "# Creo 风格优化修订记录（2026-12-29）",
        "",
        f"- ansa.ts：{len(rev_ts)} 条消息改动；规则计数 {dict(stats_ts)}",
        f"- tooltips.json：{len(rev_tt)} 条描述改动；统计 {dict(stats_tt)}",
        "- 回滚：`backup/creo_style_20261229/`（ansa.ts/ansa.qm/tooltips.json 及部署副本）。",
        "",
        "## tooltips.json 逐条改动",
        "",
        "| # | key | 原译 | 新译 |",
        "|---|---|---|---|",
    ]
    for i, c in enumerate(rev_tt, 1):
        lines.append(f"| {i} | `{c['key']}` | {c['old']} | {c['new']} |")
    lines += ["", "## ansa.ts 逐条改动", "", "| # | 上下文 | 源文 | 原译 | 新译 | 规则 |", "|---|---|---|---|---|---|"]
    for i, c in enumerate(rev_ts, 1):
        src = c["source"].replace("\n", "\\n").replace("|", "\\|")
        lines.append(f"| {i} | {c['context'] or '(空)'} | `{src}` | {c['old']} | {c['new']} | {','.join(c['rules'])} |")
    (HERE / "creo_revisions_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    print("ansa.ts changed messages:", len(rev_ts), dict(stats_ts))
    print("ansa.qm size:", (ZH / "ansa.qm").stat().st_size)
    print("tooltips changed descriptions:", len(rev_tt), dict(stats_tt))

    if deploy:
        ANSA_ZH.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ZH / "ansa.qm", ANSA_ZH / "ansa.qm")
        shutil.copy2(TT, ANSA_ZH / "tooltips.json")
        print("deployed ansa.qm + tooltips.json ->", ANSA_ZH)
    return 0


if __name__ == "__main__":
    sys.exit(main())
