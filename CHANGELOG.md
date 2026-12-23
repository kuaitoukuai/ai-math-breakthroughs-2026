# Changelog / 版本记录

本项目遵循[语义化版本 SemVer](https://semver.org/lang/zh-CN/) `MAJOR.MINOR.PATCH`：

- **MAJOR**：数据口径 / 仓库结构不兼容变更
- **MINOR**：新增数据集、新增网站标签页 / 新页面
- **PATCH**：文字修订、链接 / 样式修复

当前版本记录在根目录 [`VERSION`](./VERSION) 文件；每个版本对应一个 Git tag（`vX.Y.Z`）与 GitHub Release。

## [2.2.0] — 2026-12-23

### Added
- **顶级问题库 53 → 67 条**（`data/top-claims-67.json` / `.csv`、`ai-math-tracker/update_claims_1223.py`）。新增 14 条：Anthropic 无外力纳维–斯托克斯（11-20）、双方瓦利安特猜想 VP≠VNP（11-23）、Anthropic ETH 证伪（10-27）、OpenAI 霍奇 CM 特殊情形（10-07）、人类 940 页 GRH 草稿（11-20）、AGMAI 声明（12-15）、Alpöge 重命名整理版 +62 定理（12-16）、424 人联署谴责（12-18）、《科学》年度头号突破（12-17）、Sutherland BSD 48 项终检（12-20）、数学家要求公开解释（12-23）、OpenAI & Anthropic 密码学联合声明争议（12-05）、Impagliazzo 等受托核查 ETH（10-26）；更新 6 条状态/说明（NS、ETH、RH、41 项、YM 获 Gross 委员会背书、BSD 48 项/294 万行）。
- **能力榜计分卡更新**（`data/scorecard-2026-12-23.json` / `.csv`）：27 条计分事件。OpenAI 16.0 → **18.0**（加霍奇 CM 特殊情形 M/T1、Valiant H/T1；M 5 / H 10）；Anthropic 11.95 → **13.95**（加无外力 NS M/T1、Valiant H/T1；M 2 / H 6）；腾讯 6.75、上海 AI Lab+北大 2.4 不变；指数 OpenAI 100 / Anthropic 77 / 腾讯 38 / 上海+北大 13。Anthropic 流程评级 B+ → **B-**（424 人联署谴责、AGMAI 声明）；副榜新增 Anthropic ETH。
- **未解问题分级库 L1 状态更新**（62 条不变）：L1-05 NS 加无外力版本、L1-07 BSD 改 48 项终检、L1-06 YM 加 Gross 委员会背书、L1-04 霍奇加 CM 特殊情形、L1-03 加 ETH/Valiant 进展。
- **消息来源 20 → 25 条**（`data/news-sources-25.json` / `.csv`，数学 11 + 经济 14）：新增 BSD 预印本、密码学「战争」争议、Mistral Discovery、The Verge / IT之家 数学家要求公开解释。
- **在线追踪台 v7**（`frontend/index_v7.html`，`build_v7.py`）：副标题更新为「顶级问题库 67 条 / 未解问题分级 62 条 / 消息来源 25 条 / 能力榜 · 数据截止 2026-12-23」。

### Changed
- `build_v5.py` / `build_v6.py` 改为 glob 取最新数据文件（避免旧脚本因数据文件改名失败）。

### Removed
- `data/top-claims-53.*`、`data/scorecard-2026-12-21.*`、`data/news-sources-20.*`（被新版本文件名取代；历史见 tag `v2.1.3`）。

## [2.1.3] — 2026-12-21

### Changed
- **文章草稿 v1.3**：正文尾声加入两个地址——在线榜单 `https://workbuddy.link/p/L2F2TGakbvQOueNrrHWz4h`、GitHub 开源 `https://github.com/kuaitoukuai/ai-math-breakthroughs-2026`（公众号正文不能放外链，以纯文本呈现）；同步更新编辑备注的发布提示。
- **已覆盖更新公众号草稿箱**（同一 media_id `jGUJUcE0L2AmiC44IGPQbADmEukKkPM4soSOoOpH-tc58gumGE_9xma3LHdXUD_v`，不新增条目）：正文 14059 字符、5 图、含站点与 GitHub 地址，回读校验通过。
- 推送脚本 `articles/push_to_wechat_draft.py` 增加 `--update=<media_id>` 覆盖更新能力（复用原草稿封面素材；draft/get 不回 thumb 时回退重新上传封面）。

## [2.1.2] — 2026-12-21

### Added
- **文章已推送至微信公众号草稿箱**（「大大的小数据」）：media_id `jGUJUcE0L2AmiC44IGPQbADmEukKkPM4soSOoOpH-tc58gumGE_9xma3LHdXUD_v`，正文 13567 字符、5 张 mmbiz 正文图、封面永久素材、阅读原文指向在线能力榜。个人订阅号无发布接口，**群发需人工在后台确认**。
- 推送脚本 `articles/push_to_wechat_draft.py`（解析 md 正文 → 上传 5 图 + 封面 → draft/add → draft/get 回读校验；`--dry-run` 只出预览）。

### Changed
- 文章草稿升级 v1.2：头部记录发布状态与 media_id；README 同步。

## [2.1.1] — 2026-12-21

### Added
- **公众号文章配图 6 张**（900px 宽，`articles/figures/`）：`01_cover.png`（封面 900×383）、`03_timeline.png`（2026 时间线）、`04_method.png`（计分规则）、`02_main_ranking.png`（主榜）、`06_rboard.png`（副榜）、`05_deepmind.png`（主榜 0 分 vs 副榜第 1）。
- **配图生成脚本** `articles/build_figures.py`（Python 拼 HTML → Edge headless 截图，改数可重跑）与**图文预览** `articles/公众号文章预览_大大的小数据.html`（`articles/make_preview.py` 由 md 生成）。
- 文章定稿：`公众号文章草稿_大大的小数据_2026-12-21.md` v1.1 图文版——正文 5 张图按节嵌入、表格移入「数据附表」、编辑备注记录三项决策（定性措辞保留并标注编辑部观点 / 黎曼 T2.5 / 配图清单）与发布提示。

### Changed
- `.gitignore` 增加 `articles/figures_src/`（配图中间 HTML，不入库）。

## [2.1.0] — 2026-12-21

### Added
- **能力榜 · AI 公司顶级数学能力计分卡**：`data/scorecard-2026-12-21.json` / `.csv`、`ai-math-tracker/build_scorecard.py`。计分规则：单题得分 = 问题权重 W（千禧年 5 / 世纪级名题 3 / 研究级 1）× 验证系数 V（T4 同行评审 1.0 → T0 被否定 0），被撤回/被驳回扣 0.3W；R 级只进副榜不并入主榜。主榜 4 家（OpenAI 100 / Anthropic 75 / 腾讯混元 42 / 上海 AI Lab + 北大 15）+ 23 条计分事件 + 研究级副榜 9 行。
- **顶级问题库扩容 46 → 53 条**：`data/top-claims-53.json` / `.csv`（`ai-math-tracker/update_claims.py`）。新增 4D 光滑庞加莱×2（OpenAI / Anthropic）、OpenAI BSD 秩猜想（896 页）、Rubinstein 核验扩展 RH、Sutherland 核验 Anthropic 41 项、OpenAI 费马大定理新证法、Clay 12-04 声明；更新 41 项（S1 已核验）、腾讯 HYM140（65 道官方口径）、丘成桐圆周作用猜想（S1 已核验）等 5 条状态。
- **在线追踪台 v6**：新增第 8 个标签页「能力榜」（主榜表 + 计分方法 + 公司证据卡 + 研究级副榜 + 其余主体位置）；源码 `ai-math-tracker/frontend/index_v6.html`，构建脚本 `ai-math-tracker/build_v6.py`。
- **公众号文章草稿**：`公众号文章草稿_大大的小数据_2026-12-21.md`（标题备选 / 正文 / 硬事实时间线 / 计分方法 / 榜单与点评 / 局限 / 编辑备注与来源清单）。

### Changed
- 网站副标题更新为「顶级问题库 53 条 / 未解问题分级 62 条 / 消息来源 20 条 / 能力榜 · 数据截止 2026-12-21」。
- README 增加「能力榜 Scorecard」「公众号文章」章节，数据集表更新为 `top-claims-53` 并新增 `scorecard-2026-12-21`。

### Removed
- `data/top-claims-46.json` / `.csv`（被 `top-claims-53` 取代；历史版本见 tag `v2.0.0`）。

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
