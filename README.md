# ANSA 2026.1 简体中文界面（非官方汉化）

> 让 BETA CAE Systems **ANSA 2026.1.0**（Windows x64）在启动时由自身加载简体中文语言包：**窗口首次出现即为中文**，无需插件、无需延迟隐藏；同时保留英文界面切换。本仓库只包含文本资源、脚本、文档与截图，**不包含任何 BETA 原厂二进制文件**。

![多组面配对](docs/images/multi_face_pairs_zh_3x.png)
![中面页签](docs/images/midsurface_ribbon_zh.png)

## 特性

- **原生 zh-CN 语言包**：`ansa.qm`（208,729 条 / 15.5 MB）与 `zh-CN/tooltips.json`（3,509 条悬停说明全中文）。由 ANSA 自身 `B_TranslatorHandler` 在构造主窗口前加载。
- **标题变体全覆盖**：同时收录折行（词间 `\n`）与大小写形态的变体，ribbon 标题按宽度自动换行后仍能命中中文；并补齐了 ANSA 帮助索引中 229 个此前遗漏的命令标题（如 `Multi Face Pairs` → 多组面配对、`Move Nodes` → 移动节点、`Fill Holes` → 填充孔）。
- **运行时显示适配**（`native/plugin/ribbon_font.py`，仅做显示层）：分组小标题字体与一级页签对齐、标题栏/开始页/文件对话框运行时文案、懒构建菜单/悬停标题兜底（不改命令 ID、不改模型数据）。
- **启动空白修复**：禁用旧的 `_RibbonStartup` 冻结逻辑（它会让几何页签功能区在启动时空白约 1.1 秒）；见 [docs/启动空白修复_20261229.md](docs/启动空白修复_20261229.md)。
- **英文模式**：桌面 `ANSA 2026.1 (English)` 快捷方式（`ansa64.bat --language en-US`）。
- **可回滚**：`uninstall.py` 恢复原始 DLL 与文件。
- **速度**：汉化只影响界面显示，不改网格/求解算法与模型数据；启动到主窗口可见实测 10.2–10.6 s，与英文/精简词典无差异（见 `evidence/perf_20261229/startup_timing_ab.txt`）。

## 环境要求

- Windows 10/11 x64；**ANSA 2026.1.0**。
- 本包针对 ANSA 2026.1.0 的 `shared_2026.1.0\win64\beta-gui.dll` 制作；安装器只接受以下 SHA256 之一：原版 `648de18f…`、已打 4 处启动补丁 `dbc1c466…`、完整补丁 `0362b18f…`（完整值见 `backup/beta-gui.patch.json` 与 `install.py`）。其他 build 会被拒绝，**不要强行套用**。
- Python 3.8+（仅安装脚本用；也可按“手动安装”复制文件）。

## 安装（自动，推荐）

1. **关闭 ANSA**（`ansa_win64.exe`）。
2. 在本目录执行：

   ```powershell
   python install.py
   ```

   自动探测常见安装路径（`D:\Program Files (x86)\BETA_CAE_Systems\ansa_2026.1.0`、`C:\Program Files\...` 等）；自定义路径：

   ```powershell
   python install.py --ansa-dir "C:\Program Files\BETA_CAE_Systems\ansa_2026.1.0"
   ```

   脚本会：备份原始 `beta-gui.dll` 到 `backup/beta-gui.dll.orig` → 打 4 处启动补丁 + `beta-gui.dll` 侧栏 10 项文字补丁 → 复制语言资源到 `<ANSA>\config\locales\` → 安装 `ribbon_font.py` 与 `ANSA_TRANSL.py` 钩子 → 创建/刷新桌面快捷方式。
3. 双击桌面 **ANSA 2026.1**，窗口首次出现即为中文。ASCII 界面用 **ANSA 2026.1 (English)**。
4. 自检：`python verify.py` → `RESULT: PASS`；回滚：`python uninstall.py`。

> 说明：4 处 DLL 字节补丁使 ANSA 2026.1 在冷启动时走“已安装本地化”分支（否则 `--language zh-CN` 不生效、界面仍英文）。`--no-dll` 只复制资源/钩子，中文**不会**自动生效。
> 可选：在 GUI 中把 Ribbon 字号调大——`Settings (Ctrl+I) → GUI settings → Sizing and Scaling → Ribbon = Large`。

## 手动安装（不想运行脚本）

令 `ANSA` = ANSA 安装目录（含 `ansa64.bat`），`USER_ANSA` = `%USERPROFILE%\.BETA\version_*\ANSA`：

1. 备份 `shared_2026.1.0\win64\beta-gui.dll`。
2. 复制 `native\locales\languages.json` → `ANSA\config\locales\`；`native\locales\zh-CN\*` → `ANSA\config\locales\zh-CN\`；`native\locales\en-US\ansa.qm` → `ANSA\config\locales\en-US\`。
3. 复制 `native\plugin\ribbon_font.py` → `USER_ANSA\plugins\HanPanel\`；用 `native\ANSA_TRANSL.py` 覆盖 `USER_ANSA\profiles\default\scripts\ANSA_TRANSL.py`（先备份原文件）。
4. 打 DLL 补丁：`python install.py --no-shortcut`（仍执行 DLL 补丁与资源/钩子）；或参考 `install.py` 的 4 处偏移/字节与 `tools/apply_creo_ui_text_patch.py`。
5. 打开 ANSA。

## 回滚

```powershell
python uninstall.py
```

恢复 `backup/beta-gui.dll.orig`，移除已复制的 `zh-CN` 资源、`ribbon_font.py` 与钩子并删除英文快捷方式。若 `backup/beta-gui.dll.orig` 不存在（安装前 DLL 已被其他补丁改过），请从 ANSA 安装介质恢复 `beta-gui.dll`。

## 目录结构

```
ANSA-2026.1-zh-CN/
  install.py / uninstall.py / verify.py   通用安装 / 回滚 / 自检（Windows）
  native/                                 部署用语言资源与运行时适配
    locales/languages.json
    locales/zh-CN/{ansa.ts, ansa.qm, tooltips.json}
    locales/en-US/{ansa.qm, ansa.ts}
    plugin/ribbon_font.py  ANSA_TRANSL.py
  backup/                                  beta-gui.patch.json、ANSA_TRANSL.py.original
                                           （beta-gui.dll.orig 由 install.py 在本机自动生成，不入库）
  tools/                                   词典修订 / 变体生成 / 帮助审计 / Abaqus 对照脚本
  docs/                                    方案、验证、修复记录与截图
  evidence/                                启动帧、启动耗时与 Abaqus 词典统计
```

## 已知限制

- 只汉化 ANSA GUI；不改网格/求解算法、求解器或模型数据，**求解速度与结果不受影响**。
- 视口 `Quality Monitor / Solids / Hexas`（GL 自绘）、部分状态栏瞬时消息、文件类型过滤器整串 `All Supported Files (…)` 仍为英文（语义/匹配键原因，见 docs）。
- 结构（Structure）模块因许可证未验证；tooltip 未逐句人工审校（底部 104 条人工精译，其余为机翻 + 术语校正）。
- 修改共享库会破坏数字签名；ANSA 升级/修复安装会覆盖 `beta-gui.dll`，需重新运行 `install.py`。
- 启动后仍有一次约 0.5 秒的按钮重排过渡（字体统一适配触发 ANSA 重新布局，有按钮、非空白）；见 `docs/启动空白修复_20261229.md`。
- 词典为 ANSA 2026.1.0 本机 build 制作；其他版本/语言可能不适用。

## 许可与免责

- 脚本/工具：MIT（见 `LICENSE`）。
- 中文译文/词表：仅供学习交流、非商业使用；ANSA、BETA CAE 为 BETA CAE Systems 的商标。请在拥有合法 ANSA 许可的前提下使用；本仓库不包含任何 BETA 原厂二进制文件，安装脚本仅在本机对您已有的 DLL 做可回滚的字节补丁。
- 安装/使用风险自担，请先备份（`install.py` 会自动备份 DLL）。

## 开发与验证记录

- [docs/启动空白修复_20261229.md](docs/启动空白修复_20261229.md)：启动时几何页签功能区空白帧的复现、根因与修复（前后帧证据在 `evidence/startup_fix_20261229/`）
- [docs/帮助补全_20261229.md](docs/帮助补全_20261229.md)：帮助索引 229 条标题 + 全量折行/大小写变体（`tools/help_audit/`）
- [docs/Abaqus方案对照_20261229.md](docs/Abaqus方案对照_20261229.md)：Abaqus 2024 本地化方案实测（界面/脚本/GUI 日志三词典）与 ANSA 对照
- [docs/Creo对照优化_20261229.md](docs/Creo对照优化_20261229.md)：Creo 官方中文风格对照（助记符/省略号/冒号/品牌名/术语）
- [docs/验证报告.md](docs/验证报告.md)、[docs/README.md](docs/README.md)：方案、安装/回滚、逐轮验证记录
- 脚本：`tools/apply_help_titles.py`、`tools/expand_title_variants.py`、`tools/help_titles_zh.json`、`tools/apply_creo_style.py`、`tools/apply_creo_ui_text_patch.py`（幂等，可 `--deploy`，默认作用于作者本机路径，使用前请按需调整路径常量）

> `docs/` 是作者本机的原始记录，含本机路径与命令示例，仅供参考；安装请以本 README 与 `install.py` 为准。

## 致谢

- BETA CAE Systems（ANSA）
- 参考了 Creo 10 官方中文版与 Abaqus 2024 本地化（`ABAQUS_USE_LOCALIZATION`）的做法与取舍。
