# AI 大模型 2026 年数学突破调研

# AI Math Breakthroughs 2026: Company Claims vs Human Refutations

> **当前版本 v2.13.2**（见 [`VERSION`](./VERSION) · 变更记录 [`CHANGELOG.md`](./CHANGELOG.md)）

按"研究级未解问题"口径，统计 2026 年国外与国内 AI 大模型**宣称证明/否证**的顶级数学难题数量，以及**被人类明确否定**的数量。

A 2026 survey of research-level (non-competition) math problems that AI labs **claimed to solve**, and which claims were **refuted or withdrawn** by humans.

## 在线网站 Live Site

**AI 数学进展追踪台**：https://workbuddy.link/p/L2F2TGakbvQOueNrrHWz4h

12 个标签页（v19）：总览看板 / 全部记录（在线表已同步 61 条至 12-30）/ 录入新进展 / 722 专题 / 顶级问题库（86 条）/ 未解问题分级（62 条）/ 消息来源（43 条，最新 12-30）/ 能力榜（含「不明确（匿名主体）」共 5 行）/ 发展曲线（按天间隔 + 6 种拟合实时重算）/ 拟合实验室（模型选择与残差诊断）/ 全公司数学动态（21 家公司 · 42 条防漏记录）/ 解题数预测（按个数拟合 5 家公司与总体，6 模型外推 1 个月 / 1 季度 / 半年 / 1 年）。

- 前端主源码：[`ai-math-tracker/frontend/index_v20.html`](./ai-math-tracker/frontend/index_v20.html)（列表含序号列，默认自适应全览换行显示，取消表头吸顶与卡片裁切，支持「自适应全览 / 宽表横滚」切换）
- 全公司防漏调研报告：[`著名大模型公司数学动态调研_2026-12-30.md`](./著名大模型公司数学动态调研_2026-12-30.md) — 系统解答「Google / Kimi / GLM / DeepSeek 等是不是没有数学突破」，含 Epoch 官方 FrontierMath T4 分数、开源 Lean 证明器与竞赛成绩的不计入原因说明
- **独立新页面**：《AI 数学能力发展曲线与模型拟合》[`ai-math-tracker/frontend/growth-fit-lab.html`](./ai-math-tracker/frontend/growth-fit-lab.html)（自包含交互专题页）
- 构建脚本：[`ai-math-tracker/build_v16.py`](./ai-math-tracker/build_v16.py)、[`ai-math-tracker/build_lab_page.py`](./ai-math-tracker/build_lab_page.py)、纯 JS 拟合引擎 [`ai-math-tracker/growth_engine.js`](./ai-math-tracker/growth_engine.js)
- 改版截图：[`output/v16前端改版_总览看板_2026-12-30.png`](./output/v16前端改版_总览看板_2026-12-30.png)、[`output/v16前端改版_发展曲线_2026-12-30.png`](./output/v16前端改版_发展曲线_2026-12-30.png)、[`output/v16拟合实验室_独立页_2026-12-30.png`](./output/v16拟合实验室_独立页_2026-12-30.png)

## 口径 Scope

**计入 Included**：千禧年七题、希尔伯特级世纪悬案、数学界公认的中心开放猜想、有专名且长期悬置的著名开放问题（含高悬赏 Erdős 题）。

**剔除 Excluded**：IMO / AIME / CMO 等竞赛题（有标准答案）、FrontierMath 类基准题、已证定理的形式化（命题已知为真）、常规 Erdős 清扫、OEIS 猜想、拉姆齐数下界改进。完整口径与 Lean 完成判定规则见 [`项目交接与后续AI协作手册_2026-12-28.md`](./项目交接与后续AI协作手册_2026-12-28.md)。

**统计单元 Unit**：公司官方博客 / GitHub / 公告页；员工个人发布单独标注。

**顶级问题口径（v2.0）**：千禧年大奖难题级、希尔伯特问题级、或悬置数十年的中心猜想；剔除竞赛题、常规 Erdős 清扫、OEIS 猜想、基准测试题。其余事件以「旁证 / 批量层 / 社区背景」保留并标注。

## 核心结论 Key findings

| 指标 Metric | 数值 Value |
|---|---|
| 可点名官方宣称 Named official claims | 约 59 项（OpenAI 28 / DeepMind 15 / Anthropic 7 / xAI 5 / 腾讯 4） |
| 被明确否定 Refuted / withdrawn / downgraded | 约 10 起（铁证 8 + 争议 2），否定率 ~17% |
| 千禧年七题 Millennium problems | 4 题有官方宣称，克雷研究所至 12-20 未认定任何一题解决 |
| 顶级问题库 Top-level claims DB | 86 条事件（主口径 37 条，被否定/撤回 10 件），2024-01 ~ 2026-12 |
| 能力榜 Scorecard（v2.10.0，强 BSD T3） | 主榜：Anthropic 24.6（100）/ OpenAI 23.2（94）/ 腾讯混元 6.75（27）/ 上海 AI Lab+北大 2.4（10）/ 不明确（匿名主体）2.1（9）；研究级副榜 DeepMind 第 1（58 题，Science 同行评审） |
| 发展曲线 Growth curve | 2026-05-01 ~ 12-30 共 244 天、33 计分事件、累计 59.05 分；6 种拟合最佳为分段线性（断点 2026-11-20，R² 0.9860），另附 7 日移动平均与各主体日均斜率 |
| 未解问题分级 Unsolved problems | 62 条（L0 6 / L1 7 / L2 25 / L3 18 / L4 6） |
| 消息来源 News sources | 32 条（数学/形式化 18 + 经济/金融 14），附页面与原文链接 |

详细内容见 [`AI大模型2026数学突破调研_2026-12-20.md`](./AI大模型2026数学突破调研_2026-12-20.md)。

Full report: [AI大模型2026数学突破调研_2026-12-20.md](./AI大模型2026数学突破调研_2026-12-20.md)（中文，含逐公司宣称清单、被否定案例表、来源网址、交接启动包）。

## 数据集 Data

| 文件 | 内容 | 条数 |
|---|---|---:|
| [`data/top-claims-86.json`](./data/top-claims-86.json) / [`.csv`](./data/top-claims-86.csv) | 顶级数学问题宣称事件库（12-28 周度增补 6 条 + 午间一手核验；12-30 增补 2 条：匿名 constantterm/gln 数域 GL_n 朗兰兹互反等 29 项、北大刘济豪函数域朗兰兹函子性；Rubinstein 强 BSD 核验 12-30 全部完成） | 86 |
| [`data/scorecard-2026-12-23.json`](./data/scorecard-2026-12-23.json) / [`.csv`](./data/scorecard-2026-12-23.csv) | AI 公司顶级数学能力计分卡（主榜 5 行含「不明确（匿名主体）」+ 33 条计分事件 + 研究级副榜 10 行 + 计分规则；强 BSD T3） | 33 事件 |
| [`data/growth-curve-2026-12-30.json`](./data/growth-curve-2026-12-30.json) | 按天间隔发展曲线（244 天累计分、日增量、7 日移动平均、6 种拟合参数与 R²/RMSE/MAE、+30 天外推） | 244 天 |
| [`data/llm-company-math-news.json`](./data/llm-company-math-news.json) / [`.csv`](./data/llm-company-math-news.csv) | 全公司数学动态防漏库（21 家公司、7 类标记，含竞赛/基准/F 级/形式化工具等未入主榜原因与交叉引用；不计主榜分） | 42 条 |
| [`data/solved-forecast-2026-12-30.json`](./data/solved-forecast-2026-12-30.json) / [`solved-forecast-summary-2026-12-30.csv`](./data/solved-forecast-summary-2026-12-30.csv) | 顶级问题计数基础序列（净宣称 30 / 全部 33 / 高置信 21 三种口径逐日序列）与多模型预测快照（30/90/180/365 天期望新增、95% 泊松区间） | 144 快照行 |
| [`data/lean-audit-crypto-notes.json`](./data/lean-audit-crypto-notes.json) | Anthropic crypto-notes Lean 核验（9 篇：文件/行数/0 sorry/公理声明/假设；共享库扫描） | 9 篇 |
| [`data/unsolved-problems-62.json`](./data/unsolved-problems-62.json) / [`.csv`](./data/unsolved-problems-62.csv) | 未解数学问题五级难度库（L0–L4） | 62 |
| [`data/news-sources-43.json`](./data/news-sources-43.json) / [`.csv`](./data/news-sources-43.csv) | 消息来源（AIHOT 检索 + 一手核验页/权威报道，按日期降序，最新 12-30 置顶；数学 29 + 经济 14） | 43 |
| [`data/source-codes.json`](./data/source-codes.json) | 未解问题库的来源代码表 | 22 |

## 能力榜 Scorecard（v2.1 新增，v2.4 Lean 核验，v2.10.0 强 BSD T3 + 匿名主体单列）

用「公开未证明的顶级数学问题」当公共标尺，对 AI 公司做能力侧写。**单个结果得分 = 问题权重 W（千禧年 5 / 世纪级名题 3 / 研究级 1） × 验证系数 V（T4 同行评审 1.0 / T3 独立专家 0.80 / T2.6 Lean 完整证明（0 sorry、仅标准公理，源码级核验）0.70 / T2.5 0.65 / T2 0.50 / T1 0.25 / T0 0）；被撤回/被驳回再扣 0.3W；R 级只进副榜不并入主榜。** 生成脚本 [`ai-math-tracker/build_scorecard.py`](./ai-math-tracker/build_scorecard.py)，完整规则与逐条证据见网站「能力榜」标签页。

| 排名 | 公司 / 机构 | 主榜得分 | 指数 | 千禧年级 | 世纪级 | 被否定 | 平均验证 | 流程 |
|---|---|---:|---:|---:|---:|---:|---:|---|
| #1 | Anthropic | 24.6 | 100 | 2 | 10 | 0 | 0.61 | B- |
| #2 | OpenAI | 23.2 | 94 | 6 | 10 | 3 | 0.43 | C+ |
| #3 | 腾讯混元 | 6.75 | 27 | 0 | 3 | 0 | 0.75 | B |
| #4 | 上海 AI Lab + 北大 | 2.4 | 10 | 0 | 1 | 0 | 0.80 | B+ |
| #5 | 不明确（匿名主体） | 2.1 | 9 | 0 | 1 | 0 | 0.70 | 待定 |

> 说明：这是编辑部依据公开报道做的侧写，不是权威排名。硬事实（日期/事件/验证状态）与判断（权重/分数）分开标注。强 BSD 经大罗 12-30 拍板由 T2.6 升 T3；#85 匿名 constantterm/gln 单列「不明确（匿名主体）」，确认公司归属后再并入。

## 发展曲线 Growth curve（v2.10.0 新增，v2.11.0 深度合并入主站并新增拟合实验室）

按天间隔（t = 距 2026-05-01 的天数，2026-05-01 ~ 12-30 共 244 天）叠加主榜 33 条计分事件，累计总分 59.05 分；用 **线性 / 指数 / 幂律 / 二次多项式 / Logistic / 分段线性（自动断点）** 六种方法拟合，最佳为分段线性（断点 2026-11-20，R² 0.9860，前段 0.0381 → 后段 1.2336 分/天）。

- **页面内交互（v16）**：第 9 标签页「发展曲线」支持时间窗口切换（全部 / 120 / 90 / 60 / 30 天）实时前端重拟合、模型开关、+30 天外推与 95% 残差重采样波动带、事件散点；第 10 标签页「拟合实验室」与独立页 [`growth-fit-lab.html`](./ai-math-tracker/frontend/growth-fit-lab.html) 支持任选序列（总分 / 单公司 / 事件数 / 日增量）、自定义日期区间、0–60 天外推滑块、AIC/BIC 排序与残差诊断。
- **离线生成脚本**：[`ai-math-tracker/build_growth_curve.py`](./ai-math-tracker/build_growth_curve.py) → `data/growth-curve-2026-12-30.json`；静态总览图 [`output/发展曲线_按天拟合_2026-12-30.png`](./output/发展曲线_按天拟合_2026-12-30.png)。外推仅作描述性参考，不构成预测。

## 解题数预测 Solved-count forecast（v2.13.0 新增）

按**个数**而非分数拟合主榜 M/H 级问题事件：默认「净宣称」（剔除已被否定/撤回 T0，当前合计 30 个：OpenAI 13、Anthropic 12、腾讯 3、上海 AI Lab+北大 1、不明确主体 1），另可切「全部宣称（33）」或「高置信核验（21）」。用 **线性 / 泊松窗口速率 / 近 30 天动量 / 幂律 / 二次 / Logistic 饱和** 6 种模型外推，总体由各公司自下而上加总并给出 **95% 泊松概率区间**。

- **全窗口 244 天**：未来 1 个月总体预计新增 **5.19 个**（95% 区间 **1–10**，到期累计 35.19）；未来 1 季度（90 天）新增 **15.18 个**（区间 **8–23**，累计 45.18）；半年 **23.27**、1 年 **38.39**。
- **近 90 天窗口**（计入更多 12 月爆发）：1 个月 **12.62**（6–20）、1 季度 **36.30**（25–49）——体现窗口非平稳敏感性。

引擎 [`ai-math-tracker/forecast_engine.js`](./ai-math-tracker/forecast_engine.js)，快照导出 [`ai-math-tracker/export_forecast_snapshot.py`](./ai-math-tracker/export_forecast_snapshot.py)。**注意**：净宣称个数 ≠ 数学界认证解决数（克雷仍认定 0 道千禧年题获解），外推不构成预测保证。

## 公众号文章

- [`公众号文章草稿_大大的小数据_2026-12-21.md`](./公众号文章草稿_大大的小数据_2026-12-21.md) — 面向公众号「大大的小数据」的图文定稿草稿（标题备选、正文、5 张配图按节嵌入、数据附表、编辑备注与来源清单）。**已推送至公众号草稿箱**（2026-12-21，media_id `jGUJUcE0L2AmiC44IGPQbADmEukKkPM4soSOoOpH-tc58gumGE_9xma3LHdXUD_v`），推送脚本 [`articles/push_to_wechat_draft.py`](./articles/push_to_wechat_draft.py)。
- 图文预览：[`articles/公众号文章预览_大大的小数据.html`](./articles/公众号文章预览_大大的小数据.html)（浏览器打开即所见即所得）。
- 配图（900px 宽，6 张）：[`articles/figures/`](./articles/figures/) — 封面 `01_cover.png`、时间线 `03_timeline.png`、计分规则 `04_method.png`、主榜 `02_main_ranking.png`、副榜 `06_rboard.png`、DeepMind 对比 `05_deepmind.png`；生成脚本 [`articles/build_figures.py`](./articles/build_figures.py)。

Excel 工作簿：[`output/AI顶级数学宣称事件数据库_2026-12-21.xlsx`](./output/AI顶级数学宣称事件数据库_2026-12-21.xlsx)（6 个工作表）· [`output/未解数学问题分级库_2026-12-21.xlsx`](./output/未解数学问题分级库_2026-12-21.xlsx)（9 个工作表），含公式统计与图表。

数据字段说明：`data/*.csv` 为 UTF-8 BOM，可直接用 Excel / WPS 打开。

## 消息来源 Sources

消息来源由两部分构成：**AIHOT**（https://github.com/KKKKhazix/AIHOT ，MCP `https://aihot.news/api/mcp`，12-21 / 12-23 / 12-28 / 12-30 四轮检索，每条保留 AIHOT 页面与原文链接）+ **一手核验页与权威报道直接收录**（如 Rubinstein 与 Sutherland 核验页、量子位、科学美国人、钛媒体、官方博客等，页面直接显示来源链接与原文链接）。原始清单见 [`AIHOT数学经济新闻搜索清单_2026-12-21.md`](./AIHOT数学经济新闻搜索清单_2026-12-21.md)（已追加 12-30 第 4 轮补录）。

> **托管原生表同步说明**：网站前 3 个标签页绑定 WorkBuddy 原生 CSV 数据表（非静态 86 条主库）。2026-12-30 已用 [`ai-math-tracker/sync_native_db.py`](./ai-math-tracker/sync_native_db.py) 从初始 26 条种子原地更新+补充至 **61 条**（最大日期 2026-12-30，覆盖全部 33 条主榜 M/H 事件）。今后每次更新主库或主榜，必须同步检查原生表日期与静态 `news-sources` 日期。

## 特别专题 Special Report

- [OpenAI 722 篇数学手稿事件](./ai-math-tracker/frontend/openai-722-special.html) — 2026-10-06 一次性宣称 722 篇 / 372 个问题族，42% 附 Lean，次日撤回 3 篇、修订 14 篇。独立宣传展示页，含时间线、代表问题清单、证据台阶与原始出处；也已并入在线追踪台「722 专题」标签页。

A standalone showcase page for the largest single AI math claim event: OpenAI's 722 manuscripts / 372 problem families (2026-10-06), with timeline, named-problem list, evidence ladder and sources.

## 项目交接 Handoff

- [`项目交接与后续AI协作手册_2026-12-28.md`](./项目交接与后续AI协作手册_2026-12-28.md) — 人机双层结构：本地路径、三层架构、完整口径、计分公式、Lean 完成规则、更新 SOP、关键 ID 存放位置、13 条踩坑纠错、实测输出、来源网址、可直接粘贴给其他 AI 的交接启动包与 10 条禁止事项。

## 版本管理 Versioning

- 版本号：根目录 [`VERSION`](./VERSION)（SemVer），当前 `2.13.2`
- 变更记录：[`CHANGELOG.md`](./CHANGELOG.md)
- 版本标签：`v1.0.0`（首版报告）→ `v1.1.0`（722 专题页）→ `v2.0.0`（顶级问题库 + 未解问题分级 + 消息来源 + 数据导出 + 网站 v5）→ `v2.1.0`（顶级问题库 53 条 + 能力榜计分卡 + 公众号文章）→ `v2.1.1`（公众号配图 6 张 + 图文预览）→ `v2.1.2`（推送微信公众号草稿箱）→ `v2.1.3`（正文加入站点 + GitHub 地址，覆盖更新草稿）→ `v2.2.0`（12-23 数据更新：问题库 67 条 / 能力榜 27 事件 / 消息来源 25 条 / 网站 v7）→ `v2.3.0`（12-23 二次更新：Anthropic crypto-notes 222 篇入库 / 问题库 76 条 / 能力榜 Anthropic 19.95 反超 OpenAI 18.0 / 网站 v8）→ `v2.3.1`（crypto-notes 调研笔记）→ `v2.4.0`（Lean 核验：新增 T2.6 档 / Anthropic 22.35 / OpenAI 81 / 网站 v9）→ `v2.4.1`（文档）→ `v2.5.0`（Lean 完成规则：Beal / Astra / NS 升 T2.6，Anthropic 24.6 / OpenAI 19.2 / 网站 v10）→ `v2.6.0`（12-23 晚间巡检：问题库 78 条 / 网站 v11）→ `v2.7.0`（12-28 周度更新：强 BSD / 黄金图书馆 / 问题库 84 条 / 消息 32 条 / 网站 v12）→ `v2.7.1`（Lean 核验报告补黄金图书馆边界证据）→ `v2.8.0`（项目交接与后续 AI 协作手册）→ `v2.8.1`（Rubinstein 强 BSD 一手独立核验与 Sutherland 62 条未公布定理核验证据补强，网站 v13）→ `v2.9.0`（12-30 朗兰兹批次：问题库 86 条、Rubinstein 核验全部完成、网站 v14）→ `v2.10.0`（强 BSD 升 T3、匿名主体单列主榜、新增「发展曲线」标签页与 6 种拟合、网站 v15）→ `v2.11.0`（前端大幅改版：曲线实时拟合合并入主站、新增「拟合实验室」标签页与独立页 `growth-fit-lab.html`、深色模式与 Hash 路由、修复 `.wrap` 嵌套，网站 v16）→ `v2.12.0`（全公司数学动态防漏库：21 家 42 条非主口径数学新闻记录并标记原因，新增第 11 标签页与独立调研报告，网站 v17）→ `v2.13.0`（按个数拟合各公司与总体顶级问题并外推 30/90/180/365 天，6 模型 + 泊松区间，新增第 12 标签页「解题数预测」，网站 v18）→ `v2.13.1`（修复原生表与消息来源未同步问题：原生表 26→61 条最新至 12-30、消息来源 32→43 条、链接 bug 修复，网站 v19）→ `v2.13.2`（各列表加序号列，取消 th 吸顶遮挡与卡片裁切，默认自适应全览换行 + 宽表切换，网站 v20）
- 每个 tag 对应一个 GitHub Release；查看全部：https://github.com/kuaitoukuai/ai-math-breakthroughs-2026/releases

## 数据说明 Disclaimer

数据为 2026-12-30 前公开报道与一手核验页汇总，未逐条同行评审。"官方宣称" ≠ "学术成立"。详见报告第二层的已知限制。

Data aggregated from public sources and primary verification pages up to 2026-12-30; not peer-reviewed. "Company claim" does not equal "established mathematics". See Known Limitations in the report.

## 许可 License

MIT — 见 [LICENSE](./LICENSE)。
