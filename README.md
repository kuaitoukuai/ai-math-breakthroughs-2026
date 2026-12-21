# AI 大模型 2026 年数学突破调研

# AI Math Breakthroughs 2026: Company Claims vs Human Refutations

> **当前版本 v2.0.0**（见 [`VERSION`](./VERSION) · 变更记录 [`CHANGELOG.md`](./CHANGELOG.md)）

按"研究级未解问题"口径，统计 2026 年国外与国内 AI 大模型**宣称证明/否证**的顶级数学难题数量，以及**被人类明确否定**的数量。

A 2026 survey of research-level (non-competition) math problems that AI labs **claimed to solve**, and which claims were **refuted or withdrawn** by humans.

## 在线网站 Live Site

**AI 数学进展追踪台**：https://workbuddy.link/p/L2F2TGakbvQOueNrrHWz4h

7 个标签页：总览看板 / 全部记录 / 录入新进展 / 722 专题 / 顶级问题库（46 条）/ 未解问题分级（62 条）/ 消息来源（20 条）。前端源码见 [`ai-math-tracker/frontend/index_v5.html`](./ai-math-tracker/frontend/index_v5.html)。

## 口径 Scope

**计入 Included**：千禧年七题、有专名的著名猜想、Erdős / OEIS 开放问题、Smale / Hilbert 清单。

**剔除 Excluded**：IMO / AIME / CMO 等竞赛题（有标准答案）、已证定理的形式化（命题已知为真）。

**统计单元 Unit**：公司官方博客 / GitHub / 公告页；员工个人发布单独标注。

**顶级问题口径（v2.0）**：千禧年大奖难题级、希尔伯特问题级、或悬置数十年的中心猜想；剔除竞赛题、常规 Erdős 清扫、OEIS 猜想、基准测试题。其余事件以「旁证 / 批量层 / 社区背景」保留并标注。

## 核心结论 Key findings

| 指标 Metric | 数值 Value |
|---|---|
| 可点名官方宣称 Named official claims | 约 59 项（OpenAI 28 / DeepMind 15 / Anthropic 7 / xAI 5 / 腾讯 4） |
| 被明确否定 Refuted / withdrawn / downgraded | 约 10 起（铁证 8 + 争议 2），否定率 ~17% |
| 千禧年七题 Millennium problems | 4 题有官方宣称，克雷研究所至 12-04 未认定任何一题解决 |
| 顶级问题库 Top-level claims DB | 46 条事件（主口径 19 条，被否定/撤回 10 件），2024-01 ~ 2026-12 |
| 未解问题分级 Unsolved problems | 62 条（L0 6 / L1 7 / L2 25 / L3 18 / L4 6） |
| 消息来源 News sources | 20 条（数学/形式化 8 + 经济/金融 12），附页面与原文链接 |

详细内容见 [`AI大模型2026数学突破调研_2026-12-20.md`](./AI大模型2026数学突破调研_2026-12-20.md)。

Full report: [AI大模型2026数学突破调研_2026-12-20.md](./AI大模型2026数学突破调研_2026-12-20.md)（中文，含逐公司宣称清单、被否定案例表、来源网址、交接启动包）。

## 数据集 Data

| 文件 | 内容 | 条数 |
|---|---|---:|
| [`data/top-claims-46.json`](./data/top-claims-46.json) / [`.csv`](./data/top-claims-46.csv) | 顶级数学问题宣称事件库 | 46 |
| [`data/unsolved-problems-62.json`](./data/unsolved-problems-62.json) / [`.csv`](./data/unsolved-problems-62.csv) | 未解数学问题五级难度库（L0–L4） | 62 |
| [`data/news-sources-20.json`](./data/news-sources-20.json) / [`.csv`](./data/news-sources-20.csv) | 消息来源（AIHOT 检索的数学/经济新闻，含页面与原文链接） | 20 |
| [`data/source-codes.json`](./data/source-codes.json) | 未解问题库的来源代码表 | 22 |

Excel 工作簿：[`output/AI顶级数学宣称事件数据库_2026-12-21.xlsx`](./output/AI顶级数学宣称事件数据库_2026-12-21.xlsx)（6 个工作表）· [`output/未解数学问题分级库_2026-12-21.xlsx`](./output/未解数学问题分级库_2026-12-21.xlsx)（9 个工作表），含公式统计与图表。

数据字段说明：`data/*.csv` 为 UTF-8 BOM，可直接用 Excel / WPS 打开。

## 消息来源 Sources

新闻来自 **AIHOT**（数字生命卡兹克开源的 AI 资讯引擎，https://github.com/KKKKhazix/AIHOT ），MCP 端点 `https://aihot.news/api/mcp`，2026-12-21 检索；原始清单见 [`AIHOT数学经济新闻搜索清单_2026-12-21.md`](./AIHOT数学经济新闻搜索清单_2026-12-21.md)。每条新闻在网站「消息来源」页与 `data/news-sources-20.*` 中均保留 AIHOT 页面与原文两个链接。

## 特别专题 Special Report

- [OpenAI 722 篇数学手稿事件](./ai-math-tracker/frontend/openai-722-special.html) — 2026-10-06 一次性宣称 722 篇 / 372 个问题族，42% 附 Lean，次日撤回 3 篇、修订 14 篇。独立宣传展示页，含时间线、代表问题清单、证据台阶与原始出处；也已并入在线追踪台「722 专题」标签页。

A standalone showcase page for the largest single AI math claim event: OpenAI's 722 manuscripts / 372 problem families (2026-10-06), with timeline, named-problem list, evidence ladder and sources.

## 版本管理 Versioning

- 版本号：根目录 [`VERSION`](./VERSION)（SemVer），当前 `2.0.0`
- 变更记录：[`CHANGELOG.md`](./CHANGELOG.md)
- 版本标签：`v1.0.0`（首版报告）→ `v1.1.0`（722 专题页）→ `v2.0.0`（顶级问题库 + 未解问题分级 + 消息来源 + 数据导出 + 网站 v5）
- 每个 tag 对应一个 GitHub Release；查看全部：https://github.com/kuaitoukuai/ai-math-breakthroughs-2026/releases

## 数据说明 Disclaimer

数据为 2026-12-21 前公开报道汇总，未逐条同行评审。"官方宣称" ≠ "学术成立"。详见报告第二层的已知限制。

Data aggregated from public sources up to 2026-12-21; not peer-reviewed. "Company claim" does not equal "established mathematics". See Known Limitations in the report.

## 许可 License

MIT — 见 [LICENSE](./LICENSE)。
