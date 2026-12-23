# Anthropic crypto-notes（222 篇研究笔记）调研与入库

> **日期**：2026-12-23　**版本**：v1.0　**作者**：大大的小数据 / WorkBuddy
> **一句话**：Anthropic 于 2026-12-22 在 GitHub 静默发布 `anthropics/crypto-notes`——222 篇由 Claude 署名（"By Claude"）的研究笔记，主体是密码学，夹带一批理论计算机科学与数学的「宣称证明」，附 Lean 目录，但**未经同行评审、未经独立复检**，且至少 6 项与独立研究路线重合。


> **Lean 核验补充**：见 `Anthropic_crypto-notes_Lean核验_2026-12-23.md`（9 篇 Lean 工程源码扫描 0 sorry / 0 自定义公理；新增 T2.6 档后 Anthropic 22.35 / OpenAI 18.0）。

---

## 第一层 · 摘要层

### 1. 事件核实（已完成）
- **仓库**：https://github.com/anthropics/crypto-notes（公开；12-22 单次 "Initial release" 提交；README 原文："rough notes and working ideas related to cryptography research… presented as is… Pull requests and issues will not be accepted"；MIT / CC0 双许可）。
- **规模**：`notes/` 下 222 个目录，编号 `000001`–`000222`，每篇首页署 "By Claude"；多数带 `lean/` 目录。
- **覆盖**：密码学工程（#1–16：35 种门限 ML-DSA、机器码级验证、比特币升级审查 #11、Zcash 后量子 #12）→ 公钥加密/复杂度理论构造（#17–138）→ 计算复杂性下界（#139–178）→ 群论/不可判定（#179–196）→ 组合/编码/量子信息（#197–222）。
- **市场反应**：12-22 比特币涨约 7%（一度破 4.95 万美元）、Zcash 涨 22%–30%；报道称与笔记审查比特币/Zcash 抗量子升级有关（单一归因不成立，但时间吻合）。

### 2. 被点名的数学成果（8 条，已入问题库）
| # | 成果 | 年份/悬置 | Lean | 独立路线重合 |
|---|---|---|---|---|
| 139 | 柯尔莫哥洛夫猜想反例：P 中存在问题需 > n(log n)^c 个门 | 约 30 年下界停在 3n | 有 | 与 OpenAI 矩阵乘法指数工作独立（Daniel Weis 等指出同型界） |
| 142 | 四维球面识别不可判定（拓扑 + 光滑两版本） | Novikov 高维 / 4 维缺口 | 有 | MacManus–Vankov 另路得拓扑版本 |
| 213 | 加法基猜想：任意 2(p−1) 个基即可 | 1992，34 年 | 有 | p=3 由 Yu 解决；上界 O(p log n) |
| 193 | 非 sofic 双曲群（Gromov 问题显式反例） | Gromov 问题 | 有 | 沿用 OpenAI 2026、Sandhu–Thom、Douglas–Mghirbi，类型不同 |
| 140 | Aaronson–Ambainis 猜想：O(T^5) 查询模拟 | 2009，17 年 | 有 | PSI 11-06 已宣布另一路证明 |
| 217 | 超立方体切割下界：≥ c·n/log n 个超平面 | 1971，55 年 | 有 | Wang–Zhang 同期同界 |
| 214 | List 1-2-3 猜想（三元实数列表） | Bartnicki–Grytczuk–Niwczyk | 有 | 1-2-3 猜想已是 Keusch 定理；五元列表 Zhu |
| 220 | 量子熵不等式（28 系统，不由基本不等式推出） | Pippenger 2003 | 有 | Berta–Fanizza–Fraser 宣布 5 系统更强结果 |

### 3. 对追踪台 / 计分卡的影响（已完成）
| 指标 | 更新前（12-23 早） | 更新后 |
|---|---|---|
| 顶级问题库 | 67 条（主口径 27） | **76 条（主口径 35）** |
| 国外 / 国内 | 56 / 10 → 现 66 / 10 | 66 / 10 |
| 被否定/撤回 | 10 件 | 10 件（本批 0） |
| 能力榜 #1 | OpenAI 18.0（100） | **Anthropic 19.95（100）** |
| 能力榜 #2 | Anthropic 13.95（77） | OpenAI 18.0（90） |
| 腾讯 / 上海+北大 | 6.75（38）/ 2.4（13） | 6.75（34）/ 2.4（12） |
| 副榜 Anthropic | 1 | 6（ETH + AA、超立方体切割、List 1-2-3、量子熵、图同构） |

> 敏感性：Anthropic 领先 OpenAI 仅 **1.95 分**。4 项 H 级各按 T2（形式化/开源可复检，0.5）计 1.5 分；若独立复检不过，回落 13.95 退居次席。

### 4. 待拍板（3 条）
1. **AA 猜想按 R 级计**（2009，17 年，未满「≥30 年」门槛）——若改按 H 级，Anthropic 得分 21.45、领先扩大；是否同意现口径？
2. **crypto-notes 的 8 条是否全计入主口径**——现为 4 条「是」+ 4 条「是（放宽口径）」；也可整批只留批量行。
3. **是否补进「消息来源」页**——AIHOT 近 7 天未收录该条（多组关键词均未命中），目前只在问题库/能力榜体现。

### 5. 交付物清单
- 网站：https://workbuddy.link/p/L2F2TGakbvQOueNrrHWz4h （v12，公开版；「顶级问题库」76 条、「能力榜」已重算）
- GitHub：https://github.com/kuaitoukuai/ai-math-breakthroughs-2026/releases/tag/v2.3.0 （commit `db93498`）
- 数据：`data/top-claims-76.json/.csv`、`data/scorecard-2026-12-23.json/.csv`、`data/unsolved-problems-62.json/.csv`
- 脚本：`ai-math-tracker/update_1223_cryptonotes.py`、`ai-math-tracker/build_v8.py`、`ai-math-tracker/build_scorecard.py`（已更新）

---

## 第二层 · 上下文层（给接手的 AI）

### 背景与目标
大罗要求「搜索 Anthropic 发布的 222 篇数学论文」，并按既有流程更新网站与 GitHub。核实后确认：不是「222 篇数学论文」，而是 **222 篇研究笔记（crypto-notes）**，主体密码学，夹带 8 条可点名的数学/TCS 成果。

### 做法
1. WebSearch 两轮 + AIHOT 接口多关键词检索（`Anthropic 密码学` 命中 2 条，但均非 crypto-notes 本身；`222篇` 无命中）。
2. GitHub API 直接拉仓库 README、notes 目录树（223 项 = 1 个 readme + 222 笔记）、9 篇笔记 README 原文核对数字与 Lean 声明。
3. 入库：`update_1223_cryptonotes.py` 追加 #68–#76；`build_scorecard.py` 加 4 条 H/T2 事件 + 改 Anthropic 评语 + 副榜 1→6；`build_v8.py` 从 index_v7 生成 index_v8。
4. 本地 mock SDK 实测（76 条、能力榜 4 行、副榜 Anthropic=6、零脚本错误）→ 托管 prepare/finalize/publish（v12）→ GitHub commit/tag/release v2.3.0。

### 问题 / 踩坑 / 纠错
- **原误判**：以为 222 是「论文」。实际是 GitHub 仓库 `notes/` 下 222 个「粗略笔记」，官方自述 "rough notes and working ideas"，不能等同于 222 篇同行评审论文。已按「批量层单列」处理。
- **GitHub API 大仓库树截断**：`git/trees/main?recursive=1` 返回 54,865 项且 `truncated: true`；改用非递归 root tree → notes subtree sha → 非递归列出 223 项。
- **raw.githubusercontent 偶发超时**：改用 `api.github.com/.../contents/<path>` + `Accept: application/vnd.github.raw`。
- **VERSION 文件误写成字面 `\n`**：`"2.3.0\\n"` 在 heredoc 里写成反斜杠 n，已用 Python `newline='\n'` 修正为 `'2.3.0\n'`。
- **发布流程**：finalize 后 publish_version 落后（new_version 11 → publish_version 10），需单独 `workbench_publish.py` 刷新到 12。
- **AIHOT 未收录**：`crypto-notes`、`222篇`、`密码学笔记` 均无结果；`Anthropic 密码学` 仅命中 12-22 的 TechCrunch 密码学争议与 IT之家模型汇总。故未改 news-sources-25。

### 仓库关键事实（2026-12-23 09:5x 拉取）
- `created_at 2026-12-03T17:21:01Z`，`pushed_at 2026-12-22T19:17:42Z`，`stargazers_count 808`，`private: false`
- README 全文：`This repo contains rough notes and working ideas related to cryptography research. Unless otherwise specified, these notes are presented "as is", without warranty of any kind. By sharing these unpolished working ideas, we hope to advance discussion of cryptography. Pull requests and issues will not be accepted. The contents are dual-licensed under MIT or CC0 1.0…`
- 提交：单个 "Initial release"，作者账号名 Claude，1:49 p.m. ET（Bitcoin Magazine）。

### 222 篇目录分区（按目录名归类）
- `000001–000016` 后量子/密码工程：threshold ML-DSA、fast P-521/P-384、ML-KEM、FrodoKEM、PQ-VOPRF、FAEST、verified ML-DSA（机器码）、MPC-in-the-head、hash-based PPSS、bitcoin-upgrade、pq-zcash、pq-vrf、standards、processor-model、hash-to-group
- `000017–000138` 公钥加密 / 复杂度构造：pke-from-three-xors、unconditional-pke、PKE from LPN/LWE/…、key-agreement-*、merkle-*、quantum indifferentiability、Feistel/Luby-Rackoff、secret sharing、OT、obfuscation、KRW、black-box-hypothesis-false、collisions-unlikely-np-hard、permuted-codes-conjecture-false 等
- `000139–000178` 复杂性下界：p-needs-superlinear-circuits、aaronson-ambainis-proof、four-sphere-recognition-undecidable、arbitrary-gates-superlinear-bound、parity-threshold、AC0[p]、formula lower bounds、KRW、branching programs、Frege lower bounds、graph-isomorphism-n-log-n 等
- `000179–000196` 群论 / 拓扑 / 不可判定：braid conjugacy、mapping-class、shift-conjugacy、polynomial-factoring-under-GRH、two-relators-undecidable、one-relator-membership-undecidable、matrix-mortality-undecidable、non-sofic-hyperbolic-group、wall-d2-counterexample、lueck-approximation-fails、symmetric-group-diameter
- `000197–000222` 组合 / 编码 / 量子：extractors、list-decoding、tanner-codes、testable-codes、LCC、mod-three-correlation、fourier growth、Gowers U4、partition-rank、weak-froberg、additive-basis-conjecture-proof、list-1-2-3-conjecture、hypercube-slicing-lower-bound、cube-essential-cover、polyhedron-diameter、quantum-entropy-new-inequality、quantum-oracle-polynomial-speedup

### 8 条点名成果原文要点（已核对 README）
- **#139**："Kolmogorov is said to have conjectured that everything in P can be computed with a linear number of gates. The conjecture is false." 定理：∃c>0，存在 P 中问题需 > n(log n)^c 个门；任意深度、任意二元门、量子电路同样成立；已 proved in Lean。
- **#140**："If a quantum algorithm makes T queries… a classical algorithm with O(T^5) queries can estimate its chance of saying yes… on 99% of all strings." 2009 Aaronson–Ambainis 猜想。
- **#142**："We prove that no algorithm decides whether a triangulated 4-manifold is the 4-sphere, either topologically or smoothly." Lean formally proves all theorems；MacManus–Vankov 另路。
- **#213**：定理 "every vector is a subset sum of any 2(p−1) bases"；3 页 + Lean；素数幂 q 同样成立；p=3 由 Yu 解决。
- **#193**：显式反例——双曲群、含 2 阶元在有限商中变 1、非剩余有限且非 sofic；独立于 OpenAI / Sandhu–Thom / Douglas–Mghirbi。
- **#214**：List 1-2-3 猜想对三元实数列表成立；依赖非零积和式矩阵定理。
- **#217**：至少常数倍 n/log n 个超平面才能切到超立方体每条边；Wang–Zhang 同界。
- **#220**：28 个有限维系统存在不由强次可加性等基本不等式推出的线性熵不等式；Berta–Fanizza–Fraser 5 系统更强（独立）。

### 来源网址（访问日期 2026-12-23）
- https://github.com/anthropics/crypto-notes
- https://raw.githubusercontent.com/anthropics/crypto-notes/main/notes/000139-p-needs-superlinear-circuits/README.md （及 000140/000142/000178/000193/000213/000214/000217/000220 同名 README）
- https://www.36kr.com/p/4124026159157257
- https://aiweekly.co/alerts/anthropic-dumps-222-cryptography-research-notes-on-github-claims-proofs-of
- https://bitcoinmagazine.com/news/anthropics-claude-publishes-notes
- https://chaininsider.org/news/anthropic-posts-222-claude-cryptography-notes-on-github
- https://news.qq.com/rain/a/20261223A042F800
- https://wallstreetcn.com/articles/3788712

### 已知限制
- 全部结果**未经同行评审、未经第三方独立复检**；Lean 目录存在 ≠ 独立编译通过。
- 至少 6 项存在独立研究路线重合（见上表），「首发权」不能仅凭 GitHub 提交时间判断。
- 「222」是笔记数，不是论文数，更不是解决的世界难题数。
- 计分卡中 4 项 H 级按 T2 计分（0.5），带主观性；AA 按 R 级（未满 30 年）。

### 交接启动包（可直接粘贴给另一个 AI）
> 项目：`C:\Users\admin\WorkBuddy\2026-12-20-01-02-16`，GitHub 仓库 `kuaitoukuai/ai-math-breakthroughs-2026`（当前 v2.3.0，commit `db93498`），网站 `https://workbuddy.link/p/L2F2TGakbvQOueNrrHWz4h`（WorkBuddy 数据页 node_id `L2F2TGakbvQOueNrrHWz4h`，数据表 `QwiRJiFqstnMkgsHIqwHhK`）。
> 数据：`data/top-claims-76.json`（问题库）、`data/scorecard-2026-12-23.json`（计分卡）、`data/unsolved-problems-62.json`、`data/news-sources-25.json`。
> 重建：`python ai-math-tracker/update_1223_cryptonotes.py` → `python ai-math-tracker/build_scorecard.py` → `python ai-math-tracker/build_v8.py` → 用 `v8_test.py` 生成本地测试页验证 → 托管 `workbench_edit.py prepare/finalize`（把 `db:math_claims` 替换为真实 ID）→ `workbench_publish.py`。
> 推送：`GIT_SSH_COMMAND="ssh -p 443 -o HostName=ssh.github.com" git push origin main v2.3.0`（22 端口会被 reset）；GitHub Release 用 GCM 里的 token 走 API（有重试）。
> 禁止事项：不要把 `.crypto-notes/`、`.aihot-search-*/`、`ai-math-tracker/*_test.html`、`records_raw.json` 提交进仓库；不要把 `crypto-notes` 说成「222 篇同行评审论文」；不要在计分卡里把未独立复检的结果写成 T3。
