# 帮助索引标题审计（2026-12-29）

从 ANSA 2026.1 自带 Sphinx 帮助（`docs/**/*.html` 中的 `menuselection` 菜单路径）提取 GUI 命令标题，
与 `ansa.ts` 词典比对，找出未被汉化的标题，作为 `tools/help_titles_zh.json` 的来源与回归基线。

| 文件 | 说明 |
|---|---|
| `extract_help_titles.py` | 扫描帮助 HTML，抽取 `menuselection` 菜单路径 → `help_commands.json`（1456 条路径 / 952 页 / 983 个唯一标题） |
| `compare_titles2.py` | 把 983 个标题按换行/大小写折叠后与 `ansa.ts` 的 `all` 上下文比对 → `missing_titles.json`（当前剩余无中文标题；补全前快照见下一行） |
| `help_commands.json` | 菜单路径快照（path/title/h1/page/level1/depth） |
| `missing_titles_before_fill.json` | 补全前 424 个缺失标题 + 示例菜单路径（本轮输入） |
| `missing_titles.json` | 当前剩余 195 个无中文标题（全部在 `kept_english` 中登记保留英文；重跑 compare 得到 788 命中 / 195 剩余） |

复现（本机 ANSA 安装路径写死在 `extract_help_titles.py` 的 `DOCS`）：

```
python extract_help_titles.py
python compare_titles2.py
```

424 个缺失标题的去向：
- 229 个在 `tools/help_titles_zh.json` 的 `titles` 中新增译文；
- 195 个在 `kept_english` 中登记为保留英文（求解器品牌、NASTRAN/Abaqus 卡片与关键字、代号/参数名、仅文档字符串）。

处理脚本：`tools/apply_help_titles.py`（新增词条 + 大小写/折行变体）与 `tools/expand_title_variants.py`
（对词典中全部短标题短语补齐变体）。验证见 `evidence/help_20261229/` 与 `verify.py` 的
`help-index title gap fill` 节。
