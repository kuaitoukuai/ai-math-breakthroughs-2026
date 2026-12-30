# Changelog / 版本记录

本项目遵循[语义化版本 SemVer](https://semver.org/lang/zh-CN/) `MAJOR.MINOR.PATCH`：

- **MAJOR**：数据口径 / 仓库结构不兼容变更
- **MINOR**：新增数据集、新增网站标签页 / 新页面
- **PATCH**：文字修订、链接 / 样式修复

当前版本记录在根目录 [`VERSION`](./VERSION) 文件；每个版本对应一个 Git tag（`vX.Y.Z`）与 GitHub Release。

## [2.13.2] — 2026-12-30（增加序号列 · 彻底修复表格遮挡与显示不全）

### 遮挡根因
- v16 起给表格 `th` 全局加了 `position:sticky; top:0`（在样式表中重复了 3 次）：位于横向滚动容器内时表头会吸在容器顶部**盖住下面的数据行**，在非滚动容器内又钻到吸顶导航栏（`z-index:50`）下方；卡片 `overflow-x:auto` 同时会把 `overflow-y` 变为 `auto`，裁切内容与图表提示。
- 「顶级问题库」等表列单元格有 `min-width:200~360px`，10 列撑出约 2200px 宽，右侧「说明 / 来源」被卷进横向滚动区（看起来像被遮挡、显示不全）；「全部记录」甚至没有显示备注列，也没有任何序号列。

### Fixed / Added（`build_v20.py` → `frontend/index_v20.html`，资源 `layout_fix_v20.css`、`layout_fix_v20.js`）
- **增加序号列**：
  - 「全部记录」加首列「序号」（按当前筛选/排序后的视图从 1 连续编号，筛选「BSD」后自动重排为 1–N），并补出原本未显示的「备注 / 说明」列（共 10 列）。
  - 「顶级问题库」加首列「序号」显示主库原编号（#1–#86，筛选时保持原编号便于溯源，共 10 列）。
  - 「未解问题分级」加首列显示「序号」（保留原「编号」如 L1-01，共 11 列）；「消息来源」卡片左上角加 `#1` / `#2`… 序号徽标。
- **根治遮挡与显示不全**：
  - 用 `!important` 强制全站表格 `th` 为 `position: static`，并把卡片 `overflow` 设为 `visible`，彻底消除表头叠盖与容器裁切。
  - 默认「**自适应全览**」模式：主表统一 `table-layout:fixed; width:100%` + 精确百分比 `<colgroup>` 列宽（总和严格 100%）+ `min-width:0` 覆盖旧约束 + `word-break/overflow-wrap` 强制换行，使全部列在 1180px 窄屏下也不横向溢出、完整换行可见。
  - 工具栏新增「**自适应全览 / 宽表横滚**」分段开关：宽表模式下单行横滚查看但同样保持 `th` 不吸顶；手机超窄屏（≤760px）自动兜底横向滚动。
- **实测与发布**：`v20_test.py` 在 **1180px** 窄窗口下探针全过（`listScrollFit` / `claimsScrollFit` / `unsolvedScrollFit` / `scoreScrollFit` 全为 `true`、`allThStatic` 为 `true`、序号 1–61 与 1–86 正确、`errs=[]`）；托管 finalize 37 → publish 38（`publish_version=38`）。无数据变更。

## [2.13.1] — 2026-12-30（修复原生表/消息来源未同步问题 · 全面校核来源与统计）

### 问题根因（大罗反馈「全部记录」停在 12-15）
- 「全部记录 / 总览看板 / 录入新进展」绑定的是 **WorkBuddy 托管原生 CSV 数据表**，不是静态 86 条主库；此前多轮迭代只更新了静态内嵌 JSON 和页面，**从未回写原生表**，导致原生表一直停留在初始 26 条种子（最大日期 2026-12-15），且部分状态过时。
- 「消息来源」静态库停在 32 条、最大日期 12-27：AIHOT 单关键词接口只返回**前 5 条精选**，上轮按「数学」核查漏掉了若干带其他关键词的数学报道；且此前自定「非 AIHOT 不进消息来源」的习惯把最新一手核验页排除在外。页面来源计数与访问日期文案也硬编码未刷新。

### Fixed / Changed
- **原生数据表全量校核同步（已写库并回读验证）**：新增 `ai-math-tracker/sync_native_db.py`（`--database-id` CLI 传入，不在仓库写入真实表 ID）。保留原有 26 条 `record_id` **原地更新**（修正过时状态：四维光滑庞加莱 OpenAI「待核实」→「专家核验」并更正其非 Clay 千禧年七题的类别；丘成桐圆周作用「待核实」→「专家核验」等），并**新增 35 条**（覆盖全部 12-16 ~ 12-30 新进展：强 BSD T3 核验完成、匿名朗兰兹、北大刘济豪、黄金图书馆、crypto-notes 各项 T2.6、Beal、abc/Vojta/Schanuel 等）。写后回读 CSV：**共 61 条，最大日期 2026-12-30**（最新三行 12-30、12-30、12-29），scorecard 33 条 M/H 计分事件 100% 覆盖；主榜分数与主库 86 条不变。
- **消息来源 32 → 43 条**（`data/news-sources-43.json` / `.csv` 取代 32 文件，`ai-math-tracker/update_1230_sources_fix.py`）：补 4 条 AIHOT 漏收报道（12-29 Gary Marcus 质疑 Aaronson、12-26 Aaronson 预计一年内解 P vs NP、12-26 Aaronson 论定理证明主力转移、12-24 The Decoder「Leanslop」抵制条目）+ 7 条一手核验页/权威报道（12-30 Rubinstein 核验完成、12-30 量子位朗兰兹、12-29 科学美国人、Sutherland 朗兰兹核验页、钛媒体强 BSD、GitHub 核验仓库、12-24 Seed Prover 1.5 官方博客）。按日期降序排列（**12-30 置顶**），数学 29 + 经济 14。
- **#49 / #79「Sutherland 70/88」出处修正**：核实**钛媒体 12-29**（tmtpost.com/8256147）确有报道引述 88 项过 70 项，不再表述为「仅小自媒体」；但仍属二手媒体引述、未见 Sutherland 本人公开核验页直接对应条目，标「二手引述待一手确认」（与 Rubinstein 已完成的独立核验区分）。`build_scorecard.py` 对应 note 同步更新。
- **前端修复（`build_v19.py` → `frontend/index_v19.html`）**：
  - 消息来源标题计数/日期区间/数学与经济条数/访问日期脚注全部改为**按数据动态计算**；补非 AIHOT 来源链接标签（不再把非 AIHOT 链接显示为「AIHOT 页面」）。
  - 修复 `val()` 对 URL 数组返回 `text`（如「OpenAI」）而非 `link` 导致「链接」href 错误的 bug。
  - 「全部记录」页顶部加来源说明横幅（解释在线表 61 条与主库 86 条的关系，附跳转「顶级问题库」「消息来源」链接）。
  - 原始检索清单 `AIHOT数学经济新闻搜索清单_2026-12-21.md` 追加第 4 轮补录章节（含 AIHOT 前 5 条精选上限教训）；新增 `refresh_records_raw.py` 刷新本地 mock 数据。托管 finalize 33 → publish 34，线上已截图确认 v2.13.1。

## [2.13.0] — 2026-12-30（按「个数」预测顶级问题 · 新增第 12 标签页「解题数预测」）

### Added
- **新数据集** `data/solved-forecast-2026-12-30.json`（`ai-math-tracker/build_forecast.py`）：从计分卡 33 条 M/H 事件中构建三种计数口径的逐日累计序列——`net` 净宣称（剔 T0，当前合计 **30**）/ `all` 全部宣称（含 T0，**33**）/ `high` 高置信核验（≥T2.5，**21**）。另导出离线快照 CSV `data/solved-forecast-summary-2026-12-30.csv`（`export_forecast_snapshot.py` 调同一 JS 引擎生成，零双实现漂移，144 行覆盖窗口 × 口径 × 主体 × 时间跨度 × 各模型）。
- **纯 JS 预测引擎** `ai-math-tracker/forecast_engine.js`（Node 与浏览器共用）：
  - **6 种互补模型**：线性趋势、泊松速率（全窗口均值）、近期动量速率（近 30 天）、幂律、二次趋势（负增量截断为 0）、Logistic 饱和；稀疏主体（跃迁 <3 次或累计 <3 个）自动停用 Logistic/幂律并在页面注明原因，避免极小样本拟合出荒谬极值。
  - **输出**：多模型综合参考（单主体取有效模型中位数；**总体采用自下而上加总** `aggregateBottomUp` 取各公司综合期望之和，表格行间严格可加，且独立泊松叠加仍为泊松分布 → 给出对应的 **95% 泊松概率整数区间**），同时给出模型极值范围、到期累计总数。
- **网站新增第 12 个标签页「解题数预测」**（`ai-math-tracker/frontend/index_v18.html`、`build_v18.py`、`forecast_ui.js`），支持 `#forecast` 直达：
  - 可切换 3 种计数口径、4 种拟合窗口（全部 244 天 / 120 / 90 / 60 天）、勾选参与主体（勾选变化时合计同步重算）、选择查看明细的主体（总体或任一公司）。
  - 内容包含：核心数字结论卡（30 天 / 90 天 / 180 天 / 365 天四张 + 贡献占比条 + 自动文字解读）、各主体与总体预测矩阵表（含 1 个月末与 1 季度末累计）、6 模型逐项明细表、4 张图（30/90 天各主体对比柱状图、历史阶梯 + 6 模型 90 天外推曲线、7~365 天多跨度分化曲线、三种计数口径预测对比）。
  - 标签栏超宽时激活标签自动居中滚入视野；从「发展曲线」「能力榜」页内横幅均可一键跳转。

### 关键数值参考（净宣称口径，当前 30 个）
- **全窗口 244 天拟合**：未来 1 个月（30 天）总体预计新增 **5.19 个**（95% 概率区间 **1–10**；OpenAI 2.53、Anthropic 2.07、腾讯 0.37、上海 AI Lab+北大 0.14、不明确主体 0.08）；未来 1 季度（90 天）新增 **15.18 个**（区间 **8–23**，累计约 45.18）；半年 **23.27**、1 年 **38.39**。
- **近 90 天窗口拟合**（更多计入 12 月爆发）：1 个月 **12.62 个**（区间 6–20）、1 季度 **36.30 个**（区间 25–49）——两种窗口在页面并列提示，体现窗口非平稳敏感性。

### 说明
- 口径边界随页面显著标注：「净宣称且未被否定 ≠ 数学界已认证解决（克雷仍认定 0 道千禧年题被解决）」；打包成果（如 Astra 十项）按 1 条主榜事件计；主榜分数与主库 86 条完全未改。
- 本地自动探针（`v18_test.py`）：12 标签全部激活、12 个面板全在 `.wrap` 内、合计=各公司之和、口径 30/21/33 切换、窗口敏感性（5.19 → 12.62）、稀疏主体剔除提示、4 图全部实例化、跨标签 `data-goto` 跳转正常，`errs=[]`。托管 finalize 31 → publish 32（`publish_version=32`）。

## [2.12.0] — 2026-12-30（全公司数学动态防漏库 · 新增第 11 标签页）

### Added
- **新数据集** `data/llm-company-math-news.json` / `.csv`（构建脚本 `ai-math-tracker/build_llm_math_news.py`）：专门检索 **21 家著名大模型公司与数学 AI 公司**（Google DeepMind、DeepSeek、Moonshot/Kimi、智谱 GLM、阿里 Qwen、xAI、字节 Seed、Mistral、Meta、百度、MiniMax、阶跃、华为盘古、星火、商汤、面壁、Amazon、Harmonic、Axiom Math，以及 OpenAI/Anthropic 对照），共 **42 条核实记录**（16 条含开源权重或代码）。
  - **7 类防漏标记**：形式化证明工具/开源模型（5）、竞赛成绩·口径剔除（12）、研究级基准·口径剔除（10）、开放问题探索·非顶级主口径（6）、已证定理形式化 F 级（2）、专用数学模型/方法（4）、泛数理推理/周边动态（3）。每条含 `top_level`、`oss`、`exclude_reason`（「为何未进顶级主榜」）、`links`、`related`（与主库/R 副榜交叉引用）。
  - 一手核验的关键新补内容：DeepSeek-Prover-V2（官方 README miniF2F 88.9%、PutnamBench 49/658、ProverBench 325 题）与「R2 从未独立发布」事实核查；Kimi×Numina Kimina-Prover（开源 1.5B/7B、miniF2F pass@8192 80.7%，并拦截了错误猜测仓库 404、改用真实仓库 `MoonshotAI/Kimina-Prover-Preview`）与 Kimi K3.1 Pro Epoch FrontierMath T4 65.9%；智谱 MathGLM / ChatGLM-Math 与 GLM 5.4 T4 41.5%；Qwen2.5-Math 开源与 Qwen4 Max T4 53.7%；Mistral Leanstral / 1.5（Apache 2.0，miniF2F 100%、PutnamBench 587/672、FLTEval 开源）；字节 Seed Prover 1.5（IMO 前 5 题 16.5h Lean 可编译、Putnam 88%）；面壁 MiniCPM5 端侧 CMO 123/126 官方金牌（科技日报一手）；ERNIE 5.0 官方 AIME 89.06%（精确解析表格列位）；星火 X1 MATH-500 97.7%；Meta Muse Wonder T4 70.7% 与 Amazon Ergo 51.2%；Epoch AI 官方 FrontierMath T4 v2 完整分数与标准误。
- **网站新增第 11 个标签页「全公司数学动态」**（`ai-math-tracker/frontend/index_v17.html`、`build_v17.py`、`llm_news_ui.js`）：支持直达 `#llmnews`；含 FrontierMath T4 官方分数对比柱状图（明确标注「测试集成绩 · 非开放问题 · 不计主榜」）、21 家公司覆盖矩阵（一键筛选该公司明细）、公司/分类/地区/关键词/「只看开放」「只看开源」多维筛选、卡片/表格双视图；每条附黄色「为何未进顶级主榜」说明框与来源链接。
- **调研报告**：`著名大模型公司数学动态调研_2026-12-30.md`（由 `ai-math-tracker/export_llm_math_report.py` 从 JSON 自动生成，保证与数据一致）。

### Changed
- `ai-math-tracker/build_scorecard.py` 的 `others` 说明更新为指向第 11 标签页与 `data/llm-company-math-news.json`（补充 DeepSeek/Kimi/GLM/Qwen/Mistral/Meta 等非主口径数学亮点），**主榜分数与事件数完全不变**（Anthropic 24.6 / OpenAI 23.2 / 腾讯 6.75 / 上海 AI Lab+北大 2.4 / 不明确 2.1，33 事件；问题库仍 86 条、主口径 37）。
- **口径纪律遵守**：按手册禁止事项第 1、2 条，未将竞赛题、FrontierMath 基准题、已证定理形式化计入顶级主口径，也未擅自改主榜权重；用户要求「没有达到顶级数学问题的新闻也记录和标记，防止缺漏」通过独立的防漏补充层满足。
- 托管站 finalize 29 → publish 30（`publish_version=30`），已对公开链接截图验证线上 11 标签与 v2.12.0 徽标。本地自动探针 11 标签全 ok、DeepSeek 筛选 4 条 / 竞赛类 12 条 / 表格 12 行 / Leanstral 3 条命中、11 个面板全在 `.wrap` 内、`errs=[]` 零脚本错误。

## [2.11.0] — 2026-12-30（前端大幅改版 · 曲线合并入主站 · 新增拟合实验室页面）

### Added
- **纯前端实时拟合引擎** `ai-math-tracker/growth_engine.js`：与 `build_growth_curve.py` 同算法（全时段 R² 与 Python 端对齐至 4 位小数），额外支持调整 R²、AIC、BIC，以及 7 天块长残差移动块重采样（B=400）生成 95% 波动带；所有模型在浏览器内毫秒级实时拟合。
- **新增第 10 个标签页「拟合实验室」**（`#lab`，直达链接 `#lab`）：
  - 可选目标序列：主榜累计总分、5 个主体各自的累计得分、累计计分事件条数、当日新增净分。
  - 可选时间区间（全部 / 近 120 / 90 / 60 / 30 天 / **自定义起止日期**），外推天数滑块（0–60 天），模型开关联动。
  - 按 **AIC / BIC** 排序的模型表（含 R²、调整 R²、RMSE、MAE、外推末值、公式），附最优模型残差诊断图与 R² 横向排行图。
- **独立新页面** `ai-math-tracker/frontend/growth-fit-lab.html`（`ai-math-tracker/build_lab_page.py` 生成）：自包含《AI 数学能力发展曲线与模型拟合》专题页，上半部为概览曲线，下半部为完整拟合实验室工作台，支持深色模式与锚点导航。

### Changed
- **发展曲线与 6 种拟合深度合并进第 9 标签页**（`#growth`，不再是静态图）：新增窗口切换（全部 244 天 / 120 / 90 / 60 / 30 天）即时重拟合、6 模型点击开关、`+30 天外推与 95% 波动带`开关、计分事件散点标注开关，以及窗口 KPI 卡、R²/调整 R² 对比图与动态精度表。
- **主站前端大幅改版**（`ai-math-tracker/build_v16.py` → `frontend/index_v16.html`，样式 `site_v16.css`、站点交互 `site_ui_v16.js`）：
  - 深蓝渐变 Hero 头图（状态徽章、SVG 图标快捷按钮、口径卡片、深色模式按钮）。
  - **玻璃拟态吸顶标签栏**（毛玻璃模糊背景、横向滚动防换行、标签计数徽标、新功能高亮）。
  - 支持**深色模式**（记忆 `localStorage`，自动更新 Chart.js 配色，保留 `#special` 722 专题独立视觉）。
  - 支持 **Hash 路由直达**（`#growth`、`#lab`、`#score` 等，刷新保持当前标签）、键盘 `Alt+1~9/0` 切换标签、回到顶部按钮、表格横向滚动容器与表头样式。
  - **修复历史遗留 HTML 嵌套 bug**：722 专题末尾多出一个 `</div>` 导致 `#claims` 起后续所有面板掉出 1320px `.wrap` 容器通栏显示；v16 修正嵌套并显式闭合 `.wrap`，10 个面板宽度与 Hero 完全对齐。
- **测试**：`ai-math-tracker/v16_test.py` 注入 mock SDK + 自动化探针，验证 10 标签逐个激活、近 30 天窗口切换触发实时重拟合（结果变化）、实验室序列与 45 天外推滑块联动、深色模式开关切换，**`errs=[]` 零脚本错误**；并对公开链接 `https://workbuddy.link/p/L2F2TGakbvQOueNrrHWz4h` 截图确认线上已加载 v16。
- **托管发布**：finalize 27 → publish 28（`publish_version=28`）。
- 数据与计分口径不变（问题库 86 / 未解 62 / 消息 32 / 主榜 33 事件；Anthropic 24.6 / OpenAI 23.2 / 腾讯 6.75 / 上海 AI Lab+北大 2.4 / 不明确（匿名主体）2.1）。独立旧曲线页 `frontend/growth_curve.html` 保留兼容，新功能集中在 `growth-fit-lab.html`。

## [2.10.0] — 2026-12-30（大罗拍板：强 BSD 升 T3 · 匿名主体单列 · 发展曲线）

### Changed
- **强 BSD 由 T2.6 升 T3**（大罗 12-30 拍板）：#79 强 BSD（M 级）验证系数 0.70 → 0.80（5×0.80 = 4.0 分），OpenAI 由 22.7 → **23.2（指数 94）**，距 Anthropic 24.6 差 1.4 分；`data/top-claims-86.json` #79 状态改「S3 独立核验（T3）」；`build_scorecard.py` 的 `RUBRIC.caveat` 记录拍板依据。
- **匿名主体单列「不明确（匿名主体）」进入主榜**（大罗 12-30 拍板）：#85 `constantterm/gln` 以 1 项 H 级 T2.6 计 2.1 分（不逐条重复计 29 项），主榜扩为 5 行、计分事件 33 条；若日后确认公司归属，再并入该公司主榜。北大刘济豪 #86 仍作个人/人类对照，不入公司榜。

### Added
- **第 9 个标签页「发展曲线」与独立图表页**（`ai-math-tracker/build_growth_curve.py`、`build_growth_page.py`、`growth_render.js`、`data/growth-curve-2026-12-30.json`、`frontend/growth_curve.html`、`output/发展曲线_按天拟合_2026-12-30.png`）：
  - 横轴按**天间隔**（t = 距 2026-05-01 的天数，2026-05-01 ~ 12-30 共 244 天；仅到月份的日期归一化到该月 1 日），主榜累计总分阶梯曲线 33 条事件、终值 59.05 分。
  - **6 种拟合方法**：线性 R²=0.5042 · 指数 0.6104 · 幂律 0.2437 · 二次多项式 0.7564 · Logistic（S 曲线）0.8849 · 分段线性（自动断点）**0.9860**（断点 t=203 / 2026-11-20，前段斜率 0.0381 分/天、后段 1.2336 分/天），附 R² / RMSE / MAE 与 +30 天描述性外推。
  - 另附各主体累计曲线、当日新增分与 7 日移动平均、各主体线性日均斜率；所有外推均标注「描述性参考，不构成预测」。
- **网站 v15**（`ai-math-tracker/build_v15.py` → `frontend/index_v15.html`）：9 个标签页，副标题「…发展曲线 · 数据截止 2026-12-30（强 BSD T3 · 匿名主体单列）」，能力榜标「v2.10.0 · 强 BSD T3 / 匿名主体单列」；托管 finalize 25 → publish 26。本地实测 9 标签、86 条 / 32 条消息、6 条拟合结果、零脚本错误。

## [2.9.0] — 2026-12-30（朗兰兹批次巡检）

### Added
- **顶级问题库 84 → 86 条**（`data/top-claims-86.json` / `.csv`、`ai-math-tracker/update_1230.py`；主口径 36 → 37，被否定仍 10，国外 74 / 国内 12）：
  - #85 **匿名 constantterm/gln 数域 GL_n 朗兰兹互反 + 大黎曼假设、Ramanujan–Selberg、Fontaine–Mazur 等 29 项主定理**（129,496 Lean 文件 / 18,164,373 行 / 99.7 GB export，3,858 挑战定理）。MIT Sutherland 12-29 15:31 UTC 独立核验：8 项检查 5 通过、1 项 comparator 运行、2 项 con-ron 因 export 过大无结论（已接受前 69% 声明，非拒绝）、**0 拒绝**；明确「所检为作者挑战文件中的命题，是否贴合名称所示是另一个问题」。仓库注释疑似指向 Alpöge/Anthropic，双方均未认领，**按「公司/机构公开宣称」统计单元不计入任何公司能力榜分数**。
  - #86 **北大刘济豪函数域全局朗兰兹函子性与拟分裂约化群互反**（`liuxiv:2612.0205` v1 12-28 2596 页 → v2 12-29 396 页；Danus_v6.3 + Claude Code，底座 GPT 6.3-Astra / Opus 5.6；机器验证 ✓、人类核验 ✗）。作「人类数学家引导 + 公开商业模型」的国内对照，非公司官方宣称，不计入公司榜。
- **计分卡「其余主体位置」新增说明行**（`ai-math-tracker/build_scorecard.py`）：记录上述两批次不入公司榜的口径依据。

### Changed
- **#79 / #49 强 BSD 核验升级为「全部完成」**：Michael Rubinstein 12-30 04:00 UTC 更新——发布版 11/11 `--compare`、replay 18,085/18,108（0 拒绝）；隔离 2-patch 验证树 **100%**（18,108/18,108 replay、11/11 Comparator、6/6 合并内核含 `lean4lean` v4.34、10/10 paranoid）。**主榜分数不变，是否由 T2.6 升 T3 仍待大罗拍板**。
- **网站 v14**（`ai-math-tracker/build_v14.py` → `frontend/index_v14.html`）：副标题「86 / 62 / 32 / 能力榜 · 数据截止 2026-12-30（朗兰兹批次）」，能力榜标「v2.9.0 · 朗兰兹批次」；托管站 finalize 23 → publish 24。本地实测 8 标签、86 条 / 32 条消息、榜单 24.6 vs 22.7、零脚本错误。
- 交接手册更新 WorkBuddy HTML 脚本目录为 `versions/5.14.2`（5.13.2 已被升级替换）。

### 说明
- AIHOT 近 7 天 14 关键词无新增数学报道（本轮 2 条新事件来自 WebSearch/WebFetch 一手核验页）；消息来源保持 32 条。主榜不变：Anthropic 24.6（100）/ OpenAI 22.7（92）/ 腾讯混元 6.75（27）/ 上海 AI Lab + 北大 2.4（10）。

## [2.8.1] — 2026-12-28（强 BSD 一手独立核验补证）

### Changed
- **#79 / #49 强 BSD 核验口径由自媒体转述升级为一手证据**（`ai-math-tracker/update_1228_pm.py` → `data/top-claims-84.json` / `.csv`）：补入 Michael Rubinstein（滑铁卢大学）独立核验页与实时状态页——检查 commit `0364b3e0`（PR #11，12-27 07:10:01 UTC 合并），Lean v4.34.1 + Mathlib `d13f23b7`；11 项 Comparator 挑战依赖 18,108 模块 / 3,580,522 行 / 138 MB；静态扫描 0 `axiom` / 0 `native_decide` / 0 `implemented_by` / 0 `unsafe` / 0 `admit` tactic，`sorry` 仅 11 个挑战文件各 1 处；**18,108/18,108 模块编译 0 错误**，11 条定理 `#print axioms` 仅三条标准公理（0 非标准公理、0 `sorryAx`）；`nanoda` / `conron` / `conleche` 接受 11 GB proof export；截至 12-28 02:28 UTC 后检 80.2%（`leanchecker` replay 18,083/18,108、Comparator 2/11、内核 3/6、0 内核拒绝，预计 12–24+ 小时完成）。AI 辅助命题保真初审未发现空洞命题/退化见证/归一化错误，但指出 #9 MonodromyIndependence 窄于 `387.md` 简述、#11 KatoMainConjecture 需专家人工复核；定义是否匹配预期数学对象仍是独立人类任务。自媒体「Sutherland 70/88」仍无一手页面佐证，不采纳为事实。
- **#61 补入 Sutherland 一手核验细节**：`math.mit.edu/~drew/alpoge-anon-claude/further/`——源码 README 另列 62 条未宣布定理，除 2 条条件版外 60 条重写为 Mathlib 独立命题、各跑 8 项独立验证共 **480 项机器检查全过**；还原 28 万余条编码标识符、命名 2,193 个核心声明；41 条主命题中仅 2 条与 DeepMind Formal Conjectures 对上号；`nanoda` 4 线程栈溢出改单线程通过。
- **计分卡证据同步**（`ai-math-tracker/build_scorecard.py` → `data/scorecard-2026-12-23.json` / `.csv`）：#79 强 BSD 事件说明更新为一手核验口径。按大罗 Lean 完成规则**维持 T2.6（0.70），不擅自升 T3**；是否据此升档留待大罗确认。
- **网站 v13**（`ai-math-tracker/build_v13.py` → `frontend/index_v13.html`）：副标题「…数据截止 2026-12-28（Rubinstein 独立核验）」，能力榜标「v2.8.1 · 强 BSD 独立核验」；托管站 finalize 21 → publish 22。本地实测 8 标签、84 条 / 32 条消息、榜单 24.6 vs 22.7、零脚本错误。
- 交接手册同步补入一手核验状态与「待大罗确认是否升 T3」待拍板项；README 修正「31 条计分事件」→「32 条」与数据截止日期 12-23 → 12-28。

### 说明
- 无数据行数与分数变更（问题库 84 / 未解 62 / 消息 32；主榜 Anthropic 24.6（100）/ OpenAI 22.7（92）/ 腾讯混元 6.75（27）/ 上海 AI Lab + 北大 2.4（10））。

## [2.8.0] — 2026-12-28

### Added
- **项目交接与后续 AI 协作手册**：`项目交接与后续AI协作手册_2026-12-28.md`（人机双层结构：本地路径、三层架构、完整口径、计分公式、Lean 完成规则与边界、更新 SOP、关键 ID 存放位置、13 条踩坑纠错、实测输出、来源网址、交接启动包与 10 条禁止事项）。
- 补齐 `v2.7.1` 变更记录（Lean 核验报告补黄金图书馆 1% 错误率边界证据）。

### Changed
- `VERSION` 由 `2.7.0` 对齐至 `2.8.0`；README 的 Scope 章节更新为收紧后的现行口径（剔除竞赛题、基准题、常规 Erdős 清扫、OEIS 猜想、拉姆齐下界改进）。

### 说明
- 无数据变更（问题库 84 / 未解 62 / 消息 32 / 能力榜 Anthropic 24.6 · OpenAI 22.7 保持不变）。

## [2.7.0] — 2026-12-28（周度新闻更新）

### Added
- **顶级问题库 78 → 84 条**（`data/top-claims-84.json` / `.csv`、`ai-math-tracker/update_1228.py`）：
  - #79 **OpenAI 强 BSD 猜想（Family 387，8 篇 / 2478 页，12-25 commit / 12-27 公布）**：补上首项系数并推广到任意数域阿贝尔簇；新增 StrongBSD.lean 等挑战文件，按 Lean 完成规则判 T2.6；主论文仍注明仅 s=1 附近局部定义、全局亚纯延拓与函数方程未解；未同行评审、克雷仍列未解；自媒体称 Rubinstein 0 报错 / Sutherland 70/88 待独立核实
  - #80 **Anthropic × David Jordan「黄金图书馆」量子拓扑 Lean 库**（12-23 官方博客）：421 pinnacles / 24,957 定义 / 约 7700 万行；抽查 6 个外部 AI 库 13,605 条目约 1% critical/major 错误（0.2%–1.6%）；11 库对抗性审计标记 3,916 疑似（未经人工确认）——「Lean 完成 ≠ 高置信」的关键边界证据
  - #81 Anthropic Claude Opus 5.6 / Sonnet 5.6 的数学与密码学保守限制（MathArena 初步测试半数被拒答）
  - #82 Google DeepMind Gemini 密码分析防护 + 陶哲轩论 AI 破解加密 + Aaronson 披露 OpenAI 专家委员会（Gowers、Witten）
  - #83 人类对照：刘建亚、李嘉旻《哥德巴赫猜想的假设性证明》（12-10 Hexagon，GRH + 谱假设下）
  - #84 数学界对「张量欧几里得几何」通用框架与 Lean 一致性的质疑（尚无利用漏洞证据）
- **消息来源 25 → 32 条**（`data/news-sources-32.json` / `.csv`，数学 18 + 经济 14）：AIHOT 近 7 天新增 7 条
- **能力榜重算**：OpenAI 加 M/T2.6 强 BSD（+3.5）→ **22.7（92）**；Anthropic 24.6（100）仍第一，领先收窄至 1.9 分；32 条计分事件
- **网站 v12**（`frontend/index_v12.html`、`build_v12.py`）：副标题「84 / 62 / 32 / 能力榜 · 数据截止 2026-12-28」

### Changed
- #49 BSD 口径补强 BSD 与克雷 12-23 说明；#62 联署 424 → 547 人（Leanslop 公开信，补 Hadamard 矩阵约 400 万美元算力等细节）。

## [2.6.0] — 2026-12-23（晚间巡检）

### Added
- **顶级问题库 76 → 78 条**（`data/top-claims-78.json` / `.csv`、`ai-math-tracker/update_1223_evening.py`）：新增 2 条社区背景
  - #77 加密社区首个第三方 Lean 初查：#000011 比特币笔记 76 个 Lean 模块全部通过、暂无主定理被证伪；支付通道「活性」未证，Zcash 笔记仍挂 8 条待解猜想
  - #78 Vitalik 12-23 07:55 对 #000018 的工程质疑（常数 C > 2^2^2^2^42000、仅 XiO 弱混淆）+ Peikert「太疯狂了」/ Tessaro「wow」+ de Valence 溯源（仓库创建 7 秒后加入 `hdevalence-ant`）+ 市场回吐
- **#49 BSD 口径补注**：Sutherland 40/40 checks exit 0（五项挑战，合并 19,775 模块 / 2,937,788 行；仅弱 BSD 秩等式、一般情形首项系数留白；署名 Andrew Sutherland (MIT), with Claude Code；0 篇期刊评审、克雷未认定）
- **网站 v11**（`frontend/index_v11.html`、`build_v11.py`）：副标题与问题库计数更新为 78 条

### 说明
- 12-23 14:00 后无新增顶级数学宣称、独立核验或撤回；主榜分数不变（Anthropic 24.6 / OpenAI 19.2）。

## [2.5.0] — 2026-12-23

### Changed
- **Lean 完成判定规则**（大罗定）：提及 Lean + 有 Lean 文件 + 无其他新闻明确报道 Lean 运行错误/失败 → 判「Lean 完成」（T2.6 = 0.70）。规则写入计分卡 `RUBRIC.caveat`。
- 按规则新增 3 条：OpenAI **Beal 猜想**（H，T2 → T2.6，+0.6）、OpenAI **Astra 十项**（H，T2 → T2.6，+0.6；Connes 被驳单独 T0 扣分）、Anthropic **无外力三维 N–S**（M，T1 → T2.6，+2.25）。
- Anthropic **24.6（100）** / OpenAI **19.2（78）** / 腾讯混元 6.75（27）/ 上海 AI Lab+北大 2.4（10）；领先 5.4 分。
- 问题库 #13 / #33 / #56 / #68 口径加注「按 Lean 判定规则判 Lean 完成」。
- **网站 v10**（`frontend/index_v10.html`、`build_v10.py`）：能力榜标「v2.5 · Lean 完成规则」。

### 未纳入
- Anthropic 黎曼猜想维持 T2.5：Nielsen 公开称其 Lean 证明为同义反复（有争议，不属「无失败报道」）。

## [2.4.1] — 2026-12-23

### Changed
- 调研笔记 `Anthropic_crypto-notes_222篇_调研_2026-12-23.md` 增加 Lean 核验交叉引用。

## [2.4.0] — 2026-12-23

### Added
- **Lean 核验**（`data/lean-audit-crypto-notes.json`、`Anthropic_crypto-notes_Lean核验_2026-12-23.md`、`ai-math-tracker/lean_audit_1223.py`）：crypto-notes 9 篇数学笔记共 648 个 `.lean` / 82,030 行 + 共享库 1,561 个 / 194,929 行，源码扫描 **0 sorry / 0 admit / 0 自定义 axiom**；全部 Lean 4.34.1 + Mathlib；8 篇 README 称仅 3 条标准公理、不作假设；#178 图同构以 3 条 CFSG 推论为前提。
- **计分卡新增 T2.6 档**「Lean 完整证明（0 sorry / 仅标准公理；源码级核验）」V = 0.70（`build_scorecard.py`）：crypto-notes 4 项 H 级 T2 → T2.6（各 2.1 分）；Anthropic 19.95 → **22.35**（指数 100），OpenAI 18.0（指数 81），腾讯 6.75（30），上海 AI Lab+北大 2.4（11）；副榜 Anthropic tier → T2.6。
- **问题库 #68–#76** 口径补入 Lean 工程规模 / 0 sorry / 公理声明。
- **网站 v9**（`frontend/index_v9.html`、`build_v9.py`）：规则表新增 T2.6 行；`tierCls` 支持 T2.6；能力榜标记「v2.4 · Lean 核验」。

### 说明
- 新闻只称「附 Lean 文件 / 意图机检」，无一家说「Lean 验证通过」；仓库无 CI、无已存检查结果；本次为源码级扫描，**未在本机编译**。
- #178 条件于 3 条 CFSG 推论，仍列副榜。

## [2.3.1] — 2026-12-23

### Added
- 调研笔记 [`Anthropic_crypto-notes_222篇_调研_2026-12-23.md`](./Anthropic_crypto-notes_222篇_调研_2026-12-23.md)：事件核实、8 条点名成果原文要点、222 篇目录分区、来源网址、已知限制、交接启动包。

## [2.3.0] — 2026-12-23（二次更新）

### Added
- **Anthropic crypto-notes 入库**（12-22 发布，`anthropics/crypto-notes`，222 篇 Claude 署名研究笔记，MIT/CC0，不收 PR/Issue）：顶级问题库 67 → **76 条**（`data/top-claims-76.json` / `.csv`，`ai-math-tracker/update_1223_cryptonotes.py`）。新增 1 条批量行（#68）+ 8 条可点名数学成果：
  - #69 柯尔莫哥洛夫猜想反例（P 需要 n(log n)^c 门，附 Lean）
  - #70 四维球面识别不可判定（拓扑与光滑两版本）
  - #71 加法基猜想（1992，2(p−1) 个基，3 页 + Lean）
  - #72 非 sofic 双曲群（Gromov 问题显式反例）
  - #73 Aaronson–Ambainis 猜想（2009，O(T^5)）
  - #74 超立方体切割下界（1971，≥ c·n/log n）
  - #75 List 1-2-3 猜想（三元实数列表）
  - #76 量子熵不等式（Pippenger 2003，28 系统）
  - 主口径 27 → **35**；被否定/撤回仍 10 件；国外/国内 66 / 10
- **能力榜重算**（`data/scorecard-2026-12-23.json` / `.csv`，31 条计分事件）：Anthropic 新增 4 项 H 级 × T2（柯尔莫哥洛夫反例、4 维球面不可判定、加法基猜想、非 sofic 双曲群，各 1.5 分），得分 13.95 → **19.95**，反超 OpenAI（18.0）登顶；指数 Anthropic 100 / OpenAI 90 / 腾讯 34 / 上海+北大 12。R 副榜 Anthropic 1 → **6**（ETH + AA、超立方体切割、List 1-2-3、量子熵、图同构）。Anthropic 评语加入敏感性说明：领先仅 1.95 分，4 项均按 T2 计，若复检失败回落 13.95 退居次席。
- **未解问题库 L1-03（P vs NP）**最佳进展补注 crypto-notes #139。
- **在线追踪台 v8**（`ai-math-tracker/frontend/index_v8.html`，`build_v8.py`）：副标题「顶级问题库 76 条 / 未解问题分级 62 条 / 消息来源 25 条 / 能力榜 · 数据截止 2026-12-23」；能力榜标记「v2.3 更新」。

### Changed
- `README.md` 主榜表、数据集表、版本号同步至 2.3.0。

### 说明
- crypto-notes 为「粗略笔记」，全部结果未经同行评审或独立复检；至少 6 项与独立研究路线重合（#140 与 PSI 11-06、#139 与 OpenAI 矩阵乘法工作、#142 与 MacManus–Vankov、#178 与 Hajiaghayi–JafariRaviz、#217 与 Wang–Zhang、#220 与 Berta–Fanizza–Fraser）。
- 本批未加入 `news-sources`：AIHOT 近 7 天未收录该条（已用多组关键词检索），来源以 GitHub 仓库原文 + 36kr / aiweekly / Bitcoin Magazine 为准。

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
