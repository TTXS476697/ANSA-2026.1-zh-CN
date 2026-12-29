# ANSA 2026.1 汉化交付（2026-12-28 成果 + 2026-12-29 Creo 对照优化 + 帮助索引补全，已切回生效）

## 2026-12-29 最新（11:59）：按用户决定切回“全量变体版”

11:48–11:59 曾按 Abaqus 方案回退；**11:59 用户决定“切回图片里的全量变体版”**。已从 `backup/full_variants_20261229/` 恢复包内与部署文件并验证：

- **当前生效**：`ansa.ts` 28,973,253 B（SHA256 `2DB47C0F…8688F43`）、`ansa.qm` **15,537,724 B**（SHA256 `A509C234…24C275A`）、`tooltips.json` 425,358 B（3509/3509 含中文）、`ribbon_font.py` **36,386 B**（SHA256 `E3521BDB…`；含 `_info_zh`、`_FilterCaption`/`_filter_rows`、`_menu_lookup`/`_compose_ribbon`/`_ribbon_popup`/`_ribbon_tip`；**2026-12-29 12:26 启动空白修复后 `_RibbonStartup` 已禁用**）、`verify.py` 16,747 B（含 help-index 检查）。`all`/`''`/`B_Translator` 各 **69,304 条**、总 **208,729 条**；帮助 983 标题中 788 个中文（559 原有 + 229 补齐），195 个保留英文。
- **启动空白修复（12:09–12:26）**：启动时几何页签功能区先空白再显示 → 逐帧抓取复现（空白帧 12614/12674 B，约 0.7–1.8 s）→ A/B 对照定位 `_RibbonStartup` 的 `panel.setUpdatesEnabled(False)` 冻结造成（ANSA ribbon 绘制忽略 QWidget updatesEnabled）→ 禁用 `_RibbonStartup` 实例化；空白帧消失（剩约 0.5 s 布局重排过渡，非空白）；`verify.py` PASS。见 **[启动空白修复_20261229.md](启动空白修复_20261229.md)**、`evidence/startup_fix_20261229/`。
- **验证**：`python verify.py` → `STATIC CHECKS: PASS`；进程内探针 `evidence/help_20261229/probe_after_switchback.log`：`Multi Face Pairs` 及 5 种折行/大小写变体→多组面配对、`Move Nodes`→移动节点、`Fill Holes`→填充孔、`In META Viewer`→在 META Viewer 中、`Thin Cross Section to Solid`→薄壁截面转实体 等命中；`Abaqus`/`CBUSH`/`BOUNDARY`/`PLOAD1` 保持英文。实拍 `evidence/help_20261229/05_switchback_main_zh.png`：主界面/开始页中文，底部“正在生成代码…”中文。
- **Abaqus 式回退状态**：另存 `backup/abaqus_style_fallback_20261229/`（ansa.ts 4,056,372 B、ansa.qm 1,956,781 B、tooltips 425,334 B、ribbon_font 21,435 B、verify 14,463 B）；需要时整体拷回即可再切回。
- **说明**：旧实例需关闭，新启动/重启的 ANSA 才加载切回后的 15.5 MB 语言包（12:00 启动的实例已是该版本）。详见 **[帮助补全_20261229.md](帮助补全_20261229.md)**；Abaqus 方案调研与回退步骤见 **[Abaqus方案对照_20261229.md](Abaqus方案对照_20261229.md)**。

## 2026-12-29 11:48–11:59：按 Abaqus 方案回退（已按用户 11:59 决定切回全量变体版，当前未生效）

当时按用户决定“**ANSA 2026.1 按 Abaqus 汉化方案搞，不用每一个选项翻译成中文**”。详见 **[Abaqus方案对照_20261229.md](Abaqus方案对照_20261229.md)**。摘要：

- **Abaqus 方案（本机实测）**：`locale.txt` 映射 + 三个词典——界面 `zh_CN_Dict.py` 28,587 条中 23,974 条（83.9%）翻译；脚本 `zh_CN_PyDict.py` 4,351 条中仅 231 条（5.3%）翻译；GUI 日志 `zh_CN_GuiLogDict.py` 1,287 条 0 翻译；`ABAQUS_USE_LOCALIZATION=1` 开关。即**界面词典为主、脚本/日志基本保留英文、不逐项翻**。
- **ANSA 调整**：词典回退到 `sketch_20261229`（10:05）基线——`ansa.ts` 4,056,372 B、`ansa.qm` **1,956,781 B**（SHA256 `0F43E33A…40AAE1F9`）、`all`/`''`/`B_Translator` 各 **11,220 条**、总 **34,477 条**、`tooltips.json` 425,334 B（3509/3509 含中文）；保留 10:04–10:05 的 262 条 Abaqus 风格术语修订与 Creo 修订，撤回 10:14–11:45 的 9,698 变体 + 229 帮助标题 + 41,672 全量变体。`ribbon_font.py` 回退到 07:43 版（21,435 B）：撤销 `_info_zh`（日志/状态栏消息汉化）、`_FilterCaption`/`_filter_rows`（过滤器重绘）、`_RibbonStartup`、`_menu_lookup`/`_compose_ribbon`/`_ribbon_popup`/`_ribbon_tip`（菜单/悬停逐项兜底），保留 50 条运行时界面词典。`verify.py` 回退到 07:43 版（14,463 B）。
- **验证**：`verify.py` → `STATIC CHECKS: PASS`；进程内探针（`evidence/abaqus_scheme_20261229/probe_after_fallback.log`）确认 `Geometry`→几何、`Midsurface`→中面、`Generate Mesh`→生成网格、`Align to Middle`→对齐中面、`Airfoil Mesh`→翼型网格、`Thin Mesher`→薄壁网格 仍中文；`Multi Face Pairs`/`Move Nodes`/`Fill Holes`/`Surfaces [Untrim]`/`In META Viewer` 等逐项补齐项回英文（符合 Abaqus 方案）；`Abaqus`/`CBUSH`/`BOUNDARY`/`PLOAD1` 保持英文。实拍 `evidence/abaqus_scheme_20261229/01_main_after_fallback_zh.png`：主界面/开始页/几何页签中文，底部状态消息回英文。
- **回滚**：`backup/full_variants_20261229/`（本轮调整前的 69,304 条全量版）；`backup/sketch_20261229/` 为当前生效基线；`tools/help_titles_zh.json`、`apply_help_titles.py`、`expand_title_variants.py`、`help_audit/`、`evidence/help_20261229/` 保留为**实验存档（未生效，不要跑 `--deploy`）**。

## 2026-12-29 当前生效（11:59 切回）：帮助索引补全 + 标题变体全覆盖（11:07–11:45）

详见 **[帮助补全_20261229.md](帮助补全_20261229.md)**。摘要：

- **帮助索引标题补全**：从 ANSA 内置 Sphinx 帮助的 `menuselection` 提取 952 页 / 1,456 条菜单路径 / 983 个唯一命令标题，与 `ansa.ts` 折叠比对出 424 个无中文标题；新增 **229 条**译文（`Multi Face Pairs`→多组面配对、`Move Nodes`→移动节点、`Fill Holes`→填充孔、`Surfaces [Untrim]`→曲面 [取消修剪]、`Solids to Polyhedrals`→实体单元转多面体单元、`In META Viewer`→在 META Viewer 中、`Thin Cross Section to Solid`→薄壁截面转实体 等），**195 条**登记保留英文（求解器品牌、Abaqus/NASTRAN 卡片与关键字、代号、文档串）。
- **标题变体全覆盖**：ANSA 在绘制前把 ribbon 标题折行（插入 `\n`）再查词典，且大小写形态多变；本轮对短标题短语（4–55 字符、≤8 词、无 HTML/句末标点）生成“大小写（含 ANSA 实词大写/虚词小写风格、缩写保持型）× 折行 × 斜杠”变体：帮助标题 6,991 条/上下文 + 全量补全 41,672 条/上下文 → `all`/`''`/`B_Translator` 各 **69,304 条**（原 21,161），总 **208,729 条**；`ansa.ts` 28,973,253 B、`ansa.qm` **15,537,724 B**（原 3,899,746 B），SHA256 `A509C234…24C275A`。补上了上一轮 9,698 条变体没有可复现脚本的缺口。
- **工具**：`tools/help_titles_zh.json`（229 译 + 195 保留清单）、`tools/apply_help_titles.py`、`tools/expand_title_variants.py`、`tools/help_audit/`（提取/比对脚本与数据快照）。
- **验证**：`verify.py` 新增 `help-index title gap fill` 节（229/229 base、189/189 first-wrap、13/13 代表项、品牌/代号保持英文 OK）→ `STATIC CHECKS: PASS`；进程内 `B_TranslatorHandler::translateText` 探针 60 条全符合预期（`evidence/help_20261229/probe_help_titles.log`）；重启后实拍主界面、中面页签与“创建”分组更多按钮弹出的 **“多组面配对”**（`evidence/help_20261229/01–03*.png`）。
- **备份/回滚**：`backup/help_titles_20261229/`（补全前 11:07 版，21,161 条/上下文）、`backup/variant_fill_20261229/`（全量补全前 11:35 中间版，27,548 条/上下文）。
- **残留**：帮助账本仅覆盖带菜单路径的页面，无路径命令仍需 UI 实测发现（如上一轮手工补的 `Shells to Polygons`）；未对 983 个标题逐项实拍；`ansa.qm` 15.5 MB（原 3.9 MB），未做严格启动耗时 A/B；既有残留不变（视口 `Quality Monitor`、部分状态栏消息、文件类型过滤器整串、结构模块未验证、tooltip 未逐句审校）。

## 2026-12-29 第一阶段：Creo 对照优化（借鉴 Creo 10 官方中文方案；以下数字为当时状态）

详见 **[Creo对照优化_20261229.md](Creo对照优化_20261229.md)**。摘要：

- **ansa.ts → ansa.qm**：修订 336 条消息（助记符 36、省略号 42、冒号 84、品牌原名 81、主线术语 96）；`ansa.qm` **34,477 条 / 1,955,103 B**，SHA256 `22EC4120…7D7EFF3`。
- **tooltips.json**：修订 **229 条描述**（两轮机翻误译/术语修订；3509/3509 含中文、0 空、0 同英文、36 个旧译坏词 0 命中）；SHA256 `31E47D7E…5BAF7`。
- 新增 `tools/apply_creo_style.py`（幂等应用 + `--deploy`）、`tools/creo_terms_zh.json`、`tools/creo_revisions_zh.json`、`tools/creo_revisions_report.md`（逐条旧→新）、`tools/glossary_zh.tsv`（35 条术语表）。
- 新增桌面 `ANSA 2026.1 (English)` 快捷方式（`ansa64.bat --language en-US`）；默认中文快捷方式不变。`install.py`/`uninstall.py`/`verify.py` 已配套。
- 验证：进程内探针（`evidence/creo_20261229/transl_probe_zh.log`）与独立实例实拍（`evidence/creo_20261229/screenshots/01…05`）；`verify.py` → `STATIC CHECKS: PASS`。
- **第二轮（运行时残留）**：`ribbon_font.py` 扩展为 50 条运行时词典 + 1 条动态正则（文件对话框 toolbar tooltip/书签菜单/占位/过滤菜单动作/分页按钮），21,435 B；`beta-gui.dll` 侧栏 10 项显示字符串补丁（`Recent places/Bookmarks/Places/Computer/Network places/User Home/Documents/Pictures/Downloads/Desktop` → 中文；SHA256 `0362B18F…A91E`），`apply_creo_ui_text_patch.py` + `creo_ui_text.patch.json`；实拍 `evidence/creo_20261229/screenshots/06…png`。
- 残留未解（如实）：文件类型过滤器 `All Supported Files (…)` 保留英文（其常量兼作匹配键，改中文后列表变空，已回滚 `beta-common.dll`）；状态栏瞬时消息与视口 `Quality Monitor`（自绘/ImGui，不经本地化层）；结构模块仍未验证；tooltip 未逐句人工审校。
- 回滚：`backup/creo_style_20261229/`（12-29 资源与旧 ribbon_font）；`backup/creo_ui_text_20261229/`（`beta-gui.dll.before_text`、`beta-common.dll.before_text`）。

---

# 2026-12-28 中文界面复核

本机增量备份，依赖既有 ANSA 2026.1 中文环境及 HanPanel/ribbonqt，不含共享 DLL。沿用修改版共享库。
- 原生语言包：`ansa.qm` **34,477 条 / 1,950,501 B**（`ansa.ts` 4,051,782 B）；tooltip **3509 / 3509 全中文**（0 空、0 同英文；43 个原数字占位已按菜单路径补写说明）；底部 104 条人工精译、其余为机翻+术语保护/校正，未逐句语义审校。
- 自绘/原生边界：`ribbon_font.py` 负责第三层级字体、标题栏、开始页、部分集合标签/参数悬停说明，以及文件对话框的 `total/selected`、`Search in <目录>` 运行时文案。
- 已实拍确认：标题栏、改善质量对话框、装配页「去重」、退出确认、文件菜单、文件对话框主体（`evidence/screenshots/`）。
- 仍残余：视口 `Quality Monitor / Solids / Hexas`（GL 自绘）；状态栏瞬时消息；文件对话框侧栏分组标题 `Recent places`/`Bookmarks` 与文件类型过滤器整串；结构模块因许可证失败未扫描。未执行网格生成。
- 回退：备份在 `backup/`（`ansa.*.before_{tooltips,exitdlg,filemenu,filedlg}`、`depth_20261228/`、`review_20261228/` 等）；只回滚某项时把对应 `ansa.ts/ansa.qm/tooltips.json/ribbon_font.py` 拷回并重新部署。

---
# ANSA 2026.1 简体中文 — 原生语言初始化（最终状态）

更新：2026-12-28 20:10（Asia/Shanghai）
适用：本机 ANSA 2026.1.0（`D:\Program Files (x86)\BETA_CAE_Systems\ansa_2026.1.0`，共享库 `shared_2026.1.0\win64\beta-gui.dll`）

## 1. 现状（一句话）

**ANSA 自身在构造主窗口之前安装 `zh-CN` 语言资源，首次绘制即为中文。** 不再需要
`start_zh.py` 启动包装/延迟隐藏，不再需要 `ribbon_zh.py` 汉化插件，不再需要
语言加载层面的 `QTranslator` 事件过滤器或整界面运行期文本替换（仅 `ribbon_font.py` 对少数自绘/运行时文案做绑定）。桌面「ANSA 2026.1」快捷方式已恢复为
ANSA 原生 `ansa64.bat`。
`profiles\default\scripts\ANSA_TRANSL.py` 保留原有 autoopen 逻辑，并额外加载一个**字体与自绘文案**适配
`ribbon_font.py`：把第三层级分组小标题设为一级页签的字体/字号/字重，并为标题栏、开始页提示、
部分集合标签/参数悬停说明及文件对话框运行时文案提供中文绑定；语言包本身仍由 DLL 补丁 + 原生 `ansa.qm` 完成加载。

- 默认启动（桌面快捷方式 / `ansa64.bat` 无参数）：**简体中文**
- 英文界面：`ansa64.bat --language en-US`
- 中文资源：`config\locales\zh-CN\ansa.qm`（由 `ansa.ts` 用 `lrelease` 生成）
- 语言注册表：`config\locales\languages.json`（en-US / zh-CN）
- 英文资源：`config\locales\en-US\ansa.qm`（identity catalog，供 `--language en-US` 使用）

## 1.1 字体与字号层级（2026-12-28 20:00 追加）

**问题**：ANSA 2026.1 新增了原生 GUI 设置 `Settings (Ctrl+I) → GUI settings → Sizing and Scaling`。
本机此前 Ribbon 文字大小处于默认的 **XX-Small**，而一级页签（文件/三维草图/几何/中面/…）
使用 Application UI 的 **Medium**，导致功能区第二层级的按钮文字明显小于页签，被用户指出。

**处理 A — 第二层级（功能区按钮文字）：纯 ANSA 原生 Sizing 设置**：

| 设置项 | 原值 | 现值 | 说明 |
|---|---|---|---|
| Text size → Application UI | Medium | Medium（不变） | 一级页签字体，基准 |
| Text size → Ribbon | **XX-Small** | **Large** | 功能区按钮文字（第二层级）；实测与一级页签观感、字高一致 |
| Text size → Model area | Medium | Medium（不变） | 图形区 |
| Quick access toolbar | 法向 Normal | Normal（不变） | |
| Ribbon layout density | 法向 Normal | Normal（不变） | |
| Scaling | 100% (Recommended) | 100%（不变） | |

- 实测对比：Ribbon=`Medium` 时按钮仍小于页签（`evidence/screenshots/font_ribbon_medium_compare.png`），
  Ribbon=`Large` 时按钮与页签同级（`…/font_ribbon_large_surface_mesh.png`、`…/font_ribbon_large_volume_mesh.png`）。
  ANSA 的 Ribbon 字号枚举比 Application UI 低一档，所以"一级页签 = Medium"对应的 Ribbon 档位是 `Large`。
- 持久化位置：用户 GUI 配置 `C:\Users\1\.BETA\version_26.10.000\ANSA\profiles\default\gui\ANSA.xml`
  的 `<GUI><Fonts><ribbon size="large" /></Fonts>`（ANSA 自己保存的格式，重启后保持，
  验证见 `evidence/screenshots/font_ribbon_large_after_restart.png`）。
- 备份：`backup/ANSA.xml.before_fonts`（改前，无 Fonts 节点）、`backup/ANSA.xml.with_fonts`
  （ANSA 保存的带 Fonts 版本，install.py 在缺 Fonts 时用它替换并先备份当前文件）。
- 回归：`python verify.py` 会检查 `Fonts: <ribbon size="large" />`。

**处理 B — 第三层级（分组小标题"直接/清理/设计/编辑/工具/设置"）：字体适配 `ribbon_font.py`**

ANSA 的 Sizing 页没有分组小标题的独立字号项（`B_MainRibbonSectionMoreButton` 的字号在绘制层固定）。
运行时探针实测的字体（`tools`/`work/font/fonts.log` 记录）：

| 位置 | 控件类 | 字体族 | 像素大小 | 字重 |
|---|---|---|---|---|
| 一级页签 | `B_MainRibbonTabBar` | IBM Plex Sans | 14 px | 50 (Normal) |
| 功能区按钮 | `AnsaRibbonButton` | IBM Plex Sans | 15 px | 50 (Normal) |
| 分组小标题（改前） | `B_MainRibbonSectionMoreButton` | IBM Plex Sans SemiBold | 11 px | 63 |
| 分组小标题（改后） | 同上，由 `ribbon_font.py` 设 `font` 属性 | **IBM Plex Sans** | **14 px** | **50 (Normal)** |

- 做法：`native/plugin/ribbon_font.py` 在 `ANSA_TRANSL.py` 里加载；用 Qt 事件过滤器在
  Show/Polish/PolishRequest/UpdateRequest/Resize 时给 `B_MainRibbonSectionMoreButton` 设置
  `QFont(IBM Plex Sans, 14px, weight 50)`（与一级页签完全相同的字体参数），并在启动后
  300/900/2000/4000ms 各扫一次已有控件。**只碰字体属性，不碰文案/翻译/布局。**
- 对比证据：`evidence/screenshots/group_labels_before.png` / `group_labels_after.png`（同位置裁切）、
  `group_labels_match_tabs.png`（整屏）。
- 回滚：`uninstall.py` 会还原 `ANSA_TRANSL.py.original` 并删除活动目录里的 `ribbon_font.py`。

## 1.2 底部工具栏 tooltip 中文化（2026-12-28 20:20 追加）

**问题**：悬停底部工具条图标时，部分 tooltip 仍为英文。三例实拍（用户提供）：
1. `壳单元` 标题已是中文，但描述仍是 `Activate and deactivate the visibility of FE-Model shell items that are not defined by the structure surface geometry`；
2. `Faces Draw Mode`（Alt+D）标题+描述全英文；
3. `Perimeter points` 标题+描述全英文。

**机制（ANSA 原生本地化，两处来源）**：
- tooltip 标题 = 动作显示名（`B_TranslatorHandler` 从 `ansa.qm` 翻译，来源是 `ansa.ts`）；
- tooltip 长描述 = `config/locales/<locale>/tooltips.json` 中 `ActionsTooltips[<动作ID>].description`
  （与 `en-US/tooltips.json` 同结构，共 3509 条；`image path` 字段一并保留）。
本机 `zh-CN` 目录此前只有 `ansa.qm`，没有 `tooltips.json` → ANSA 回退到 en-US 描述；同时
`Faces Draw Mode`、`Perimeter points` 等 52 个动作名不在 `ansa.ts` 中，标题也停在英文。

**修复（全量 3509 条，21:07 复核定稿）**：
1. 新增 `config/locales/zh-CN/tooltips.json`（包内 `native/locales/zh-CN/tooltips.json`）：
   以 en-US 的 3509 条为底，**全部 description 中文化**：
   - 104 条底部工具条/相关菜单描述为人工精译（`backup/tooltips.bottom_only.json` 存档）；
   - 其余 3405 条中的 2234 条去重英文描述先经 Google 翻译（`clients5` 免密接口）批量机翻，
     翻译前用 ~85 条 ANSA 术语表做占位保护（如 `Faces→面`、`Shells→壳单元`、`Midsurface→中面`、
     `Hexa Block→六面体块`、`Surface Mesh→面网格`、`Volume Mesh→体网格`、`Boundary Conditions→边界条件`、
     `FE-Model→有限元模型` 等），译后再做术语校正（面、中面、面网格、体网格、六面体、实体、部件、边界 等）；
   - 21:07 复核：修订 **418 条**译法；**43 条原文为数字占位 `1`** 的条目按菜单路径补写中文说明；
   - 最终：**3509 / 3509 条含中文**，0 条空译文，0 条与英文相同；键集合 / `image path` 与 en-US 完全一致。
2. `ansa.ts`：早期补齐 52 个缺失动作标题（`all`/空/`B_Translator` 三上下文），深度复核再新增 503 个原文键；
   本轮又补退出确认 9 条、文件菜单 12 条、文件对话框 138 条；`lrelease` 重编译 `ansa.qm`
   → **34,477 条 / 1,950,501 B**（`ansa.ts` 4,051,782 B）。
3. 覆盖核查（`check_tooltips.py` + `verify.py`）：运行时枚举到的 **134 个 `MBToolButton` 标题 100% 有中文译文**；
   `verify.py` 统计 **3509/3509 含中文、0 空、0 同英文**，键集合 / `image path` 与 en-US 一致，`STATIC CHECKS: PASS`。

**实测（重启后悬停实拍）**：
- `壳单元` → `显示或隐藏未由结构表面几何定义的有限元模型壳单元`（`evidence/screenshots/tooltip_shell_zh.png`）
- `周边点` → `显示或隐藏周边点`（`tooltip_perimeter_points_zh.png`）
- `面绘制模式`（Alt+D）→ 全中文描述（`tooltip_faces_draw_mode_zh.png`）

**范围与边界**：
- 3509 条 tooltip 全中文，但除 104 条底部菜单为人工精译外，其余为**批量机翻 + 术语保护/校正**（含 21:07 的 418 条修订），未逐句人工审校。
- 实测：底部三例（壳单元/周边点/面绘制模式）与功能区按钮（编辑几何）悬停均为中文标题+中文描述
  （`evidence/screenshots/tooltip_ribbon_edit_geometry_zh.png` 等）。
- 备份：`backup/ansa.qm.before_tooltips`、`backup/ansa.ts.before_tooltips`、`backup/tooltips.bottom_only.json`；
  只回滚 tooltip 时把这俩语言包拷回 `zh-CN/` 并替换/删除 `zh-CN/tooltips.json` 即可。

## 1.3 深度优化与面板审计（2026-12-28 21:40 追加）

### 1.3.1 深度优化复核（对话框 / 自定义控件 / 标题栏）

- **标题栏**：`ANSA 2026.1 基础版 (…/ReviewC.ansa)` 中文（`ribbon_font.py` 绑定，路径与脏标记保留）。
- **改善质量对话框**：整窗中文（重建/平滑/修复质量、来源/实体、受影响实体区数量、外部边界移动/受约束、两行`最大距离`、PID 边界移动/无约束、冻结不可见壳单元/不约束二阶节点/约束层节点/冻结线单元、确定/取消）；实拍 `evidence/screenshots/improve_quality_dialog_zh.png`。
- **装配页签**：按钮「去重」（原 `Remove Duplicat.`）等全部中文；实拍 `evidence/screenshots/assembly_tab_zh.png`。
- **退出确认对话框**：标题「确认」、正文 `您即将退出当前数据库！！ / 是否保存当前模型的更改？`、按钮 确定/放弃/取消 全中文；实拍 `evidence/screenshots/exit_confirm_dialog_zh_crop.png`。实现：`ansa.ts` 的 `all`/空/`B_Translator` 三上下文各补 3 条（整段原文、单句、带空格大写变体），共 9 条；备份 `backup/ansa.{ts,qm}.before_exitdlg`。
- **文件菜单**：`比较`、`输入`、`输出`、`日志` 4 项补齐（与原有 新建/打开/合并/保存/另存为/退出 一致）；实拍 `evidence/screenshots/file_menu_zh.png`；备份 `*.before_filemenu`。
- **文件对话框（ANSA 自绘 `B_FileDialog`）**：补齐 46 个静态源文（`File name: `、`File type: `、`Go back`、`File Metadata`、`File Tags`、`ANSA File Info` 等，共 138 条消息）；并在 `ribbon_font.py` 增加运行时适配：`total N → 总计 N`、`selected N → 已选 N`、`Search in <目录> → 在 <目录> 中搜索`。实拍 `evidence/screenshots/file_dialog_zh.png` 可见 `文件名：`/`文件类型：`/`总计 35`/`已选 0`/`在 work 中搜索`、打开/取消、列头均为中文；备份 `*.before_filedlg`。
- **文件对话框仍残留**：侧栏分组标题 `Recent places`、`Bookmarks`（自绘列表项；目录词条已在 qm，界面未取用，尝试了大小写/& 变体仍无效）；文件类型过滤器整串 `All Supported Files (*.ansa …)`（运行时拼接，模型改写未生效）；预览面板及少数自绘提示未逐项实拍。

### 1.3.2 Volume Mesh 面板批量审计（scanB / scanC）

- 方式：在 `ReviewC.ansa` 副本上，用只在 `UI_QA_DIR` 环境变量下启用的临时探针驱动界面，逐个点开 56 个 Volume Mesh 面板/子模式并抓取可见控件文本；`scanB` 覆盖 56 个入口（含切到其它页签），`scanC` 为当前新资源下从「体网格」页签重跑的入口（26 个面板/模式 + idle 基线成功；30 个在其它页签被跳过，由 scanB 覆盖）。探针已从部署插件移除（`verify.py` 会检查）。
- 汇总表 `evidence/audit/panel-audit.csv`（`tools/audit_final.py` 按最终资源重算）：**49 个入口、681 行、346 个唯一可见标签**，**22 个唯一标签未匹配**，均为不可译项：
  - 表达式/输入：`* local length`、`0.1*local`、`0.35*L`、`Y+`、`< D <`、`dx/dy/dz`、`X/Y`；
  - 模型/属性名：`name=Fluid Layers Property`、`name=LAYERS`；
  - 求解器/标记/占位：`CBAR`、`RBE2`、`Mx/My/Mz/Nz/Qx/Qy`、`<b>[  ?  -  ?  ]</b>`、`<head>`。
- `scanC` 新资源回归：缺失仅 `* local length / 0.1*local / 0.35*L / Y+ / name=Fluid Layers Property / name=LAYERS`（`evidence/audit/scanC_missing.txt`），无英文 UI 标签残留。
- 结构（Structure）模块扫描遇 `License Acquisition Failed`（CROSS_ADV），未验证，保持跳过；`Improve`/装配等已实拍中文。
- 复现脚本/日志：`evidence/audit/{panelprobe,panelscan,summaryscan,catalog,probeC}.py`、`scanC_run.log`；汇总脚本 `tools/audit_final.py`。

## 2. 为什么要改 `beta-gui.dll`（调查结论）

本轮先逆向/实测了 ANSA 2026.1 自带的本地化设施（`beta-gui.dll` 导出）：

| 符号 | 含义 |
|---|---|
| `B_TranslatorHandler::instance()` | 翻译器单例 |
| `fillLocaleMaps()` | 读取 `locales/languages.json`，建立 locale 映射 |
| `setCurrentLanguage(locale)` | 切换当前 locale（内部再调 `fillLocaleMaps` / `removeTranslators`） |
| `installTranslationFiles(vector<QString>)` | 加载 `locales/<locale>/<catalog>.qm`，成功后才把静态标志 `s_isTranslationInstalled` 置真 |
| `initTranslationFromCommandLine(QString)` | 启动时调用；**先调 `BetaApp::Application::isLocalizationEnabled()`**，为假时只写入 `en/en-US/locales/` 默认值并返回；为真时才扫描 `--language` / `-lng` 并执行 `setCurrentLanguage` + `installTranslationFiles` |
| `isTranslationInstalled()` | 仅查询静态标志（本机冷启动时为假） |

实测（探针日志见 `evidence/before_after_probe_*.log`）：

1. 原版 ANSA 冷启动时 `installed=False`、`currentLocale=en-US`；
   `--language zh-CN`、`--language Chinese`、`-lng zh-CN` **均无效**（仍在 `en-US`）。
   原因：`isLocalizationEnabled()` 为假 → 走"未安装"默认分支，`--language` 根本不会被扫描。
2. 通过 ANSA 自带 Launcher 对话框（`launcher.txt` 里 `language=Chinese`、`idoNotAskMe=0`，点 OK）
   启动，界面仍为英文（插件禁用时），说明 `launcher.txt` 的 `language=Chinese` 不是冷启动加载开关。
3. 只有运行期由脚本调用 `installTranslationFiles`（旧 `ribbon_zh` 做法）才能生效，但
   `ANSA_TRANSL.py` 在主窗口可见（约启动后 9.2s）之后才执行（日志 10s），所以旧方案被迫
   加 `start_zh.py` 隐藏首帧、延迟显示。

因此：**不修改 ANSA 二进制时，无法让 ANSA 自身在窗口创建前安装中文包**；`ANSA_TRANSL.py`
这一官方扩展点执行得太晚。本次用最小、可回滚的字节补丁补上这一环。

## 3. 补丁明细（4 处，全部在 `beta-gui.dll`）

原始文件 SHA256：`648de18f703a004dc58ab072b8a47ae2fc6b5e18b9529c3aa2ea8ed9bfde8a67`
补丁后 SHA256：`dbc1c4667671c20a110fbf512dadaf09347a036d25d53112ad2e4ca7fe8a91df`（59,870,720 字节）

| 文件偏移 | 原始字节 | 补丁后 | 作用 |
|---|---|---|---|
| `0x71c40` | `0fb605b1d77b03c3` | `b801000000c39090` | `isTranslationInstalled()` 恒返回 true（安装完成后各 UI 查询走翻译路径） |
| `0x6e42f` | `ba07000000` | `ba05000000` | 启动默认语言长度 `mov edx,7` → `mov edx,5` |
| `0x1464c88` | `456e676c69736800`（"English"） | `7a682d434e000000`（"zh-CN"） | 启动默认语言字面量 English → zh-CN |
| `0x2b0f7b` | `ff152f4c0801`（call `isLocalizationEnabled`） | `b80100000090`（`mov eax,1; nop`） | `initTranslationFromCommandLine` 冷启动直接进入"已安装"分支，扫描 `--language`/`-lng`；无参数时回退到默认 `zh-CN` |

补丁后的冷启动路径：

```
App 构造 → B_TranslatorHandler::instance()
        → initTranslationFromCommandLine("zh-CN")
        → isLocalizationEnabled 强制真
        → getArguments() 扫描 --language/-lng（无参数则跳过）
        → fillLocaleMaps()（读 languages.json）
        → setCurrentLanguage("zh-CN" 或参数指定 locale)
        → installTranslationFiles(应用名目录)  → 加载 locales\zh-CN\ansa.qm 等
        → 之后才创建/绘制主窗口：所有控件首次取文案即中文
```

- 首选资源目录 `locales\zh-CN\ansa.qm` 被原生装好；`isTranslationInstalled` 恒真不会破坏
  运行（安装在本路径中总会先完成；`en-US\ansa.qm` 也随包提供）。
- 修改了 BETA 共享库，**会破坏其数字签名**；安全软件/完整性校验可能报警；ANSA 升级或
  修复安装会覆盖 `beta-gui.dll` → 重新运行 `install.py`（哈希不匹配会拒绝并给出提示）。

## 4. 验证摘要（完整见 `验证报告.md`，原始日志/截图在 `evidence/`）

- 探针（`HAN_SKIP_PLUGIN=1`，即**完全不加载汉化插件**）冷启动：
  `installed=True, currentLocale='zh-CN', currentLanguageName='Chinese'`；
  `translateText('Geometry')='几何'`、`File='文件'`、`Source='来源'`、
  `Maximum distance='最大距离'`、`Number of affected solid zones='受影响实体区数量'`、
  `Fix Quality='修复质量'`、`Base Release='基础版'`、`Drop files here to open='将文件拖到此处打开'`。
- 静态检查 `python verify.py`：4 处补丁 PATCHED、资源（含 `zh-CN/tooltips.json`）与包内一致、
  `ANSA_TRANSL.py` 无 `ribbon_zh`/`probe_state` 且仅加载 `ribbon_font` 适配器、活动 HanPanel 目录
  无 `ribbon_zh.py`/`start_zh.py`、桌面快捷方式目标为 `ansa64.bat`、字体设置 `ribbon=large`、
  证据探针项全部 OK → `STATIC CHECKS: PASS`。
- tooltip（1.2 节）实拍：`tooltip_shell_zh.png`、`tooltip_perimeter_points_zh.png`、
  `tooltip_faces_draw_mode_zh.png`、`tooltip_ribbon_edit_geometry_zh.png`；脚本核查 134 个 `MBToolButton`
  标题 0 遗漏、全量 3509 条 tooltip 描述 3509 条含中文、0 空译文、0 同英文（43 个原数字占位已按菜单路径补写说明）。
- 两次连续通过**恢复后的桌面快捷方式**冷启动：`screenshots/launch1_native_zh.png`、
  `launch2_native_zh.png`，均中文界面；`ANSA_TRANSL.py` 只写入原有的两行 autoopen 日志
  （末端另加载 `ribbon_font.py` 适配器，无报错）。
- 深度复核（1.3 节）：退出确认、文件菜单 4 项、文件对话框主体已中文化并实拍；Volume Mesh 56 面板副本审计 49 入口 / 681 行 / 346 唯一标签 / 22 个不可译未匹配；结构模块许可证失败未验证。
- 中面 / 体网格页签实拍：`screenshots/native_zh_midsurface.png`、`native_zh_volume_mesh.png`，
  功能区按钮均为中文且未见裁切。
- 英文模式：`ansa64.bat --language en-US` → 英文界面 `screenshots/launch_en_US.png`，
  探针 `probe_native_en.log`：`currentLocale='en-US'`、`Geometry='Geometry'`。

## 5. 已知残留（如实说明，非"全面原生"的边界）

1. **标题栏 / 开始页 / 退出确认 / 文件菜单**：已中文化（`ribbon_font.py` 绑定标题；开始页提示自绘文本由适配器绘制；退出确认经原生词条；文件菜单 `比较/输入/输出/日志` 已补词条），实拍见 1.3 节。
2. **文件对话框（自绘 `B_FileDialog`）**：`文件名：`、`文件类型：`、`总计 N`、`已选 N`、`在 <目录> 中搜索`、`打开/取消`、列头、预览面板词条已中文；**仍残留**侧栏分组标题 `Recent places`、`Bookmarks`（自绘列表项）与文件类型过滤器整串 `All Supported Files (*.ansa …)`；工具提示/预览面板未逐项悬停实拍。
3. **视口覆盖层 `Quality Monitor / Solids 37,740 / Hexas 37,740`**：由 GL 层自绘，`ansa.ts` 虽有词条但不经翻译器，保持英文。
4. **状态栏/信息区瞬时消息**：`Open file completed: 1.4sec.`、`Select SOLID` 等动态消息仍英文；`Open file: Aborted` 等日志原文保留英文。
5. 可编辑下拉的值 token（`Auto`、`existing`、`create new per volume` 等）保留英文以免破坏表达式/逻辑；悬停由 `ribbon_font.py` 提供中文说明。
6. 拉丁专名/求解器名/输入卡关键字按原方案保留英文（Nastran、Epilysis、CBUSH、CBAR、COORD、GRID、CONM2、PID 等）；面板审计中 22 个未匹配标签均属此类或纯表达式/占位符。
7. 结构（Structure）模块扫描因许可证 `License Acquisition Failed`（CROSS_ADV）未验证；`Improve`/装配等对话框/页签已实拍中文。
8. 旧插件承担的"按钮 9pt 字体/折行/最小宽度"已移除；字号分两层：按钮用 ANSA 原生 Sizing（Ribbon=Large），第三层级用 `ribbon_font.py`（IBM Plex Sans 14px Normal）。未做全量 18 页裁切回归。
9. 跟随系统语言/自动切换不再提供：默认 `zh-CN`，英文 `--language en-US`。
10. 补丁为 ANSA 2026.1.0 本机 build 专用；换 build/升级后 `install.py` 因字节不匹配拒绝打补丁，需重做偏移分析。

## 6. 文件清单

```
i18n/
  README.md                     本文件
  验证报告.md                    本轮验证记录与原始证据索引
  install.py                    安装/更新（幂等，关 ANSA 后运行）
  uninstall.py                  回滚到原版（还原 DLL/资源/钩子/快捷方式/GUI 字体设置）
  verify.py                     静态自检（补丁/资源/无汉化插件/快捷方式/字体/证据）
  native/locales/               languages.json、zh-CN/{ansa.qm,ansa.ts,tooltips.json}、en-US/ansa.qm+.ts
  native/ANSA_TRANSL.py         部署用钩子（原版 autoopen + import ribbon_font）
  native/plugin/ribbon_font.py  字体与自绘文案适配：分组小标题 -> IBM Plex Sans 14px Normal，及标题栏/开始页/文件对话框绑定
  backup/                       beta-gui.dll.orig、beta-gui.patch.json、ANSA_TRANSL.py.original、
                                launcher.txt.original、ANSA 2026.1 original.lnk、
                                ANSA.xml.before_fonts / ANSA.xml.with_fonts（字体层级）
  evidence/                     探针日志（补丁前/后、中/英）＋ screenshots/（含字体前后对比）
  tools/                        observe.py（冷启动抓帧）、probe_state.py（状态探针）、
                                patch_gui.py（最小组装补丁脚本，install.py 已含同等逻辑）
  legacy_plugin/                旧方案存档：ribbon_zh/start_zh/ui.qm、旧 README/验证报告、旧交付物
```

## 7. 安装 / 回滚 / 日常使用

```powershell
# 关闭 ANSA 后
D:\...\python.exe install.py     # 应用补丁 + 部署资源 + 钩子/字体适配 + 原版快捷方式 + Ribbon=large
D:\...\python.exe verify.py      # 静态自检
D:\...\python.exe uninstall.py   # 回滚到原版英文 ANSA（含还原 GUI 字体设置）
```

- 日常：双击桌面「ANSA 2026.1」→ 原生中文；不需要任何额外脚本/隐藏窗口。
- 英文：`D:\Program Files (x86)\BETA_CAE_Systems\ansa_2026.1.0\ansa64.bat --language en-US`
- 若 ANSA 升级覆盖了 `beta-gui.dll`：重新跑 `install.py`；若提示哈希/字节不匹配，
  说明版本不同，**不要强行套用**，按第 5.6 条重新定位偏移。
- 回滚后 `legacy_plugin/` 里的旧插件不会自动恢复；如确需旧方案，按
  `legacy_plugin/README_旧方案_1553.md` 操作（不推荐，旧方案依赖延迟显示与事件过滤器）。
## 本机复核补充（2026-12-28 21:40，以此节为准）

- 当前翻译使用修改版共享库和原生资源；`installed` 恒真不能证明翻译有效，历史日志不是现场验收。
- 最终资源与部署：`ansa.qm` 1,950,501 B / 34,477 条；`tooltips.json` 426,426 B（3509/3509 含中文、0 空、0 同英文）；`ansa.ts` 4,051,782 B。`verify.py` 对照完整 DLL 及备份 SHA256、快捷方式、tooltip 键集合/图片路径、语言包/插件字节一致、字体设置，并新增「部署插件无临时探针」检查；当前 `STATIC CHECKS: PASS`。
- 复核记录（21:10–21:40）：退出确认、文件菜单 4 项、文件对话框主体已中文化并实拍；Volume Mesh 56 面板用 `ReviewC.ansa` 副本重新审计（49 入口 / 681 行 / 346 唯一标签 / 22 个不可译未匹配），`evidence/audit/` 下有 CSV/日志/脚本；结构模块因许可证失败未验证。
- 备份：`backup/ansa.ts.before_{tooltips,exitdlg,filemenu,filedlg}`、`backup/ansa.qm.before_{tooltips,exitdlg,filemenu,filedlg}`、`backup/depth_20261228/`、`backup/review_20261228/`；`ribbon_font.py` 包内版本与部署一致（SHA256 前缀 `97089C92E866`）。
- 本次未执行网格生成，未改模型数据；修改仅限语言资源、备份与 `ribbon_font.py`（字体与自定义文案适配）。
