# Changelog / 版本记录

本项目遵循[语义化版本 SemVer](https://semver.org/lang/zh-CN/) `MAJOR.MINOR.PATCH`：

- **MAJOR**：数据口径 / 仓库结构不兼容变更
- **MINOR**：新增数据集、新增网站标签页 / 新页面
- **PATCH**：文字修订、链接 / 样式修复

当前版本记录在根目录 [`VERSION`](./VERSION) 文件；每个版本对应一个 Git tag（`vX.Y.Z`）与 GitHub Release。

## [2.0.0] — 2026-12-21

### Added
- **顶级问题库（46 条）**：`data/top-claims-46.json` / `.csv`、`output/AI顶级数学宣称事件数据库_2026-12-21.xlsx`（6 个工作表）。口径：千禧年大奖难题级 / 希尔伯特问题级 / 悬置数十年的中心猜想；剔除竞赛题、常规 Erdős 清扫、OEIS 猜想、基准测试题。含 19 条主口径、10 件被否定/撤回、22 个来源代码。
- **未解问题分级库（62 条）**：`data/unsolved-problems-62.json` / `.csv`、`output/未解数学问题分级库_2026-12-21.xlsx`（9 个工作表）。L0 原理不可解 6 / L1 千禧年级 7 / L2 世纪中心猜想 25 / L3 Erdős 有奖开放 18 / L4 算力验证中 6。
- **消息来源（20 条）**：`data/news-sources-20.json` / `.csv`，来自 AIHOT（卡兹克开源 AI 资讯引擎）MCP / 公开 API 检索，数学/形式化 8 条 + 经济/金融 12 条，每条含 AIHOT 页面与原文链接；附来源代码表 `data/source-codes.json`（22 个来源）。
- **在线追踪台 v5**：新增「顶级问题库」「未解问题分级」「消息来源」3 个标签页（共 7 个）；源码 `ai-math-tracker/frontend/index_v5.html`，构建脚本 `ai-math-tracker/build_v5.py`，数据导出脚本 `ai-math-tracker/export_data.py`。
- **版本管理**：`VERSION`、`CHANGELOG.md`、Git tag、GitHub Release。

### Changed
- 网站副标题更新为「顶级问题库 46 条 / 未解问题分级 62 条 / 消息来源 20 条 · 数据截止 2026-12-21」。
- `ai-math-tracker/build_v5.py` 改为优先读取仓库 `data/` 目录（缺失时回退本地素材目录），仓库可自包含复现。

## [1.1.0] — 2026-12-21

### Added
- OpenAI 722 篇手稿事件特别专题页：`ai-math-tracker/frontend/openai-722-special.html`（722 篇 / 372 族 / ~42% 附 Lean / 撤回 3 篇 / 修订 14 篇）。
- 追踪台第 4 个标签页「722 专题」（`#special` 作用域样式隔离）。
- README 增加专题页入口。

## [1.0.0] — 2026-12-20

### Added
- 调研报告 v2.0：`AI大模型2026数学突破调研_2026-12-20.md`（人机双层结构：口径定义、逐公司宣称清单、被否定案例、来源网址、交接启动包）。
- `README.md`（中英双语）、`LICENSE`（MIT）、`.gitignore`。
