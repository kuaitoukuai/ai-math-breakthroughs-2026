# Anthropic crypto-notes 的 Lean 证明核验

> **日期**：2026-12-23　**版本**：v1.0　**作者**：大大的小数据 / WorkBuddy
> **一句话**：8 条点名数学成果**全部**附带独立的 Lean 4.34.1 工程，README 均声明「除 Lean 三条标准公理外不作任何假设」；我们逐文件扫描 648 个 `.lean`（82,030 行）+ 共享库 1,561 个（194,929 行），**0 个 `sorry`、0 个 `admit`、0 条自定义 `axiom`**。但**没有任何新闻说「Lean 验证通过」**——新闻只说「附 Lean 文件 / 意图机检」；且仓库无 CI、无已存检查结果、我们也未在本机重新编译。

---

## 第一层 · 摘要层

### 1. 新闻里到底怎么说的
| 来源 | 关于 Lean 的原话/表述 | 是否说「Lean 验证通过」 |
|---|---|---|
| 36kr（12-22） | #139「Claude 还附上了 Lean 证明，声称结论同样适用于量子电路」 | 否，只说「附了」 |
| aiweekly（12-22） | "The proofs ship with Lean files intended to be machine-checked. None have been peer reviewed." | 否，明确「意图机检、未经同行评审」 |
| Bitcoin Magazine（12-22） | 只讲比特币升级审查，未提 Lean | — |
| chaininsider / 腾讯新闻 / 华尔街见闻 | 只讲市场反应与密码学内容，未提 Lean | — |
| 仓库 README（12-22） | "rough notes and working ideas… presented as is" | 未提 Lean 状态 |

**结论**：新闻层面只有「附 Lean 文件 / 附 Lean 证明」这种模糊说法，**没有一家说「独立编译通过」或「Lean 已验证」**。要判断置信度必须看仓库本身。

### 2. 仓库里的 Lean 证据（我们实际扫描）
| # | 成果 | Lean 工程 | 文件 / 行数 | sorry | 自定义 axiom | 假设 | README 声明 |
|---|---|---|---:|---:|---:|---|---|
| 139 | 柯尔莫哥洛夫猜想反例 | 有 | 184 / 23,755 | 0 | 0 | 无 | 仅 propext / Classical.choice / Quot.sound |
| 142 | 四维球面识别不可判定 | 有 | 123 / 17,763 | 0 | 0 | 无 | 除 3 标准公理外不作假设 |
| 213 | 加法基猜想（1992） | 有 | 23 / 2,485 | 0 | 0 | 无 | "Nothing is assumed" |
| 193 | 非 sofic 双曲群（Gromov 问题） | 有 | 69 / 8,318 | 0 | 0 | 无 | "assumes nothing" |
| 140 | Aaronson–Ambainis 猜想（2009） | 有 | 62 / 6,518 | 0 | 0 | 无 | 仅 3 标准公理 |
| 217 | 超立方体切割下界（1971） | 有 | 21 / 1,684 | 0 | 0 | 无 | "Nothing is assumed" |
| 214 | List 1-2-3 猜想 | 有 | 35 / 3,427 | 0 | 0 | 无 | 仅 3 标准公理 |
| 220 | 量子熵不等式（Pippenger 2003） | 有 | 29 / 3,986 | 0 | 0 | 无 | "Nothing is assumed" |
| 178 | 图同构 n^O(log n)（副榜） | 有 | 102 / 14,094 | 0 | 0 | **3 条 CFSG 推论** | "assumes three consequences of CFSG" |

- **共享库**（`000017-index-of-encryption-and-complexity-notes/lean`，Turing 机、电路、分布、熵等定义）：1,561 文件 / 194,929 行，**0 sorry / 0 自定义 axiom**（唯一「admit」命中是结构体名 `Admits` 的子串）。
- 全部工程用 `leanprover/lean4:v4.34.1` + Mathlib；各篇 `lean/README.md` 给出定理对照表与「从哪读起」（Definitions / Statements 约 170–300 行）。
- 仓库带 `tools/lean/` 审计工具（audit / replay / kernels / compare / mutate / lock）：可查 `sorry`、公理依赖、重放内核、用 con-leche 与 nanoda 两个独立内核复核、Comparator 比对题述。
- **未确认项**：仓库无 `.github/workflows`（无 CI）、未提交检查结果文件（claims.txt / claims.lock / basis.txt 不在树里）；我们**没有**在本机 `lake build`（需 Lean 4.34.1 + Mathlib，构建成本高）。

### 3. Lean 完成判定规则（2026-12-23 大罗定）
**规则**：提及 Lean + 有 Lean 文件 + 无其他新闻明确报道 Lean 运行错误/失败 → 判「Lean 完成」（T2.6 = 0.70）。
**按规则新增 3 条**（此前低于 T2.6）：

| 条目 | 主体 | 原档位 | 依据 | 新档位 |
|---|---|---|---|---|
| Beal 猜想 | OpenAI | T2 | 「Lean 翻译完成」，无 Lean 失败报道 | T2.6（H，+0.6） |
| Astra 十项 | OpenAI | T2 | 「10 项附 Lean 4 形式化」；Connes 被驳属数学结论争议（单独 T0 扣分），非 Lean 运行失败 | T2.6（H，+0.6） |
| 无外力三维 N–S | Anthropic | T1 | 「79 页 + Lean」；无 Lean 运行失败报道 | T2.6（M，+2.25） |

**未纳入**：Anthropic 黎曼猜想维持 T2.5——Nielsen 公开称其 Lean 证明为同义反复（有争议，不属「无失败报道」）。

### 4. 对计分的影响（已落地）
新增档位 **T2.6「Lean 完整证明（0 sorry / 仅标准公理；源码级核验）」= 0.70**（高于 T2 0.50、低于 T3 0.80）。crypto-notes 4 项 H 级 + 按规则新增 3 条：

| 指标 | 更新前（v2.3） | 规则前（v2.4） | 规则后（v2.5） |
|---|---|---|---|
| Anthropic 主榜 | 19.95（100） | 22.35（100） | **24.6（100）** |
| OpenAI | 18.0（90） | 18.0（81） | **19.2（78）** |
| 腾讯混元 / 上海+北大 | 6.75（34）/ 2.4（12） | 6.75（30）/ 2.4（11） | 6.75（**27**）/ 2.4（**10**） |
| Anthropic 领先 OpenAI | 1.95 分 | 4.35 分 | **5.4 分** |

> 说明：若 Lean 复检失败，Anthropic 回落至 13.95 退居次席（已写入评语）。

### 5. 待拍板（3 条）
1. **T2.6 = 0.70 是否合适**？你强调「Lean 置信度很高、比同行评审更快」，可上调到 0.75–0.80（等同/超过独立专家核验）。现取 0.70 是因为尚未独立编译、题述保真仍待社区。
2. **是否要本机编译复核**？需装 Lean 4.34.1 + Mathlib 缓存（数 GB、数小时）；要做我可以排期。
3. **#178 条件于 3 条 CFSG 推论**，现仍放副榜 T2.6；是否降为 T2？

### 6. 交付物
- 报告：`Anthropic_crypto-notes_Lean核验_2026-12-23.md`（本文件）
- 数据：`data/lean-audit-crypto-notes.json`（逐篇扫描结果）、`data/top-claims-76.*`（口径已补 Lean 规模）、`data/scorecard-2026-12-23.*`（T2.6）
- 网站：https://workbuddy.link/p/L2F2TGakbvQOueNrrHWz4h （v16，能力榜标「v2.5 · Lean 完成规则」）
- GitHub：v2.5.0（见 Release）

---

## 第二层 · 上下文层

### 做法
1. GitHub API 非递归遍历 `notes/<note>/lean` → 9 篇共 648 个 `.lean`；逐文件拉 raw（并发 12–16），正则扫 `\bsorry\b` / `\badmit\b` / `^\s*axiom\b` / `native_decide`（跳过 `--` 与 `*` 开头行）。
2. 扫描共享库 `notes/000017-.../lean`（1,561 文件，11.2 MB，194,929 行）——因为 9 篇的 lakefile 都 `require papers`（`packagesDir = ../../000017-...`）。
3. 拉每篇 `lean/README.md`、`project.json`、`lean-toolchain`、`lakefile.toml`，读公理声明、定理清单、Lean 版本。
4. 核对 `tools/lean/README.md`（审计工具能查什么）与 `.github`（404，无 CI）。
5. 重算计分卡（build_scorecard.py 加 T2.6）、重建前端 v9、部署（prepare 12 → finalize 13 → publish 14）、GitHub v2.4.0。

### 实测原始数据
```
000139  files=184  lines=23755  sorry=0 admit=0 axiom=0
000140  files= 62  lines= 6518  sorry=0 admit=0 axiom=0
000142  files=123  lines=17763  sorry=0 admit=0 axiom=0
000193  files= 69  lines= 8318  sorry=0 admit=0 axiom=0
000213  files= 23  lines= 2485  sorry=0 admit=0 axiom=0
000214  files= 35  lines= 3427  sorry=0 admit=0 axiom=0
000217  files= 21  lines= 1684  sorry=0 admit=0 axiom=0
000220  files= 29  lines= 3986  sorry=0 admit=0 axiom=0
000178  files=102  lines=14094  sorry=0 admit=0 axiom=0
shared  files=1561 lines=194929 sorry=0 admit=1(子串) axiom=0
```

### 关键原文摘录（lean/README.md）
- **#139**："It uses Lean 4.34.1 and Mathlib. Nothing is assumed, from the literature or elsewhere. The only axioms are `propext`, `Classical.choice` and `Quot.sound`." 定理表 11 行（`SuperlinearBound`、`NoLinearCircuits`、`LookupParityIsHard`、`SortingIsHard`…）。
- **#140**："This folder proves the Aaronson–Ambainis conjecture, the simulation conjecture, the polynomial compatibility conjecture and the other theorems of the paper, with the paper's exponents and constants. It uses Lean 4.34.1 and Mathlib, and nothing is assumed beyond Lean's three standard axioms."（并贴出 `AaronsonAmbainisConjecture` 的 Lean 定义）
- **#142**："This project proves all the theorems and corollaries of the paper, with no hypotheses. … The only axioms are `propext`, `Classical.choice` and `Quot.sound`."
- **#193**："This project proves the results of the paper's introduction, for the paper's own group E and complex X. It uses Lean 4.34.1 and Mathlib, and assumes nothing."
- **#213**："This project proves the additive basis conjecture, and every other numbered result of the paper. … **Nothing is assumed.** … The only axioms are `propext`, `Classical.choice` and `Quot.sound`."
- **#214**："…proves the List 1-2-3 Conjecture, the counting criterion, the splitting theorem, and every other numbered theorem and corollary of the paper. … assumes nothing beyond Lean's three standard axioms."
- **#217**："…proves the paper's results over the real numbers, with the paper's constants… Nothing is assumed, and the only axioms are Lean's three standard ones."
- **#220**："Every state of 28 finite-dimensional systems satisfies ZY(a₁, b₁, c₁, d₁) + 10⁵ Δ ≥ 0… **Nothing is assumed.** … Lean 4.34.1 and Mathlib."
- **#178**："…proves all the theorems and corollaries of the paper's introduction… **It assumes three consequences of the classification of finite simple groups**, drawn from published work, and nothing else."（`turing_machine_for_graphs (schreier : Schreier) (cameron : Cameron)`）

### 审计工具（tools/lean/README.md）
- `audit`：本模块用 `sorry` 即失败；安全声明若依赖 `propext`/`Classical.choice`/`Quot.sound` 之外公理即失败（`native_decide`/`bv_decide` 会加公理）。
- `replay`：Lean 内核拒绝已加载模块即失败。
- `kernels`：con-leche / nanoda 两个独立内核拒绝即失败。
- `compare`：Comparator 发现定理与 Challenge.lean 所述不一致即失败。
- `lock`：题述与 claims.lock 不一致即失败。
- 运行方式（README 原文）：`cd notes/NNNNNN-name/lean && lake build` → `python3 ../../../tools/lean/check.py audit basis lock replay` → `LEAN435=/path/to/lean-4.35.0 python3 ../../../tools/lean/check.py kernels`

### 已知限制
- 我们只做**源码级扫描**（0 sorry / 0 自定义 axiom），不是内核编译；「0 sorry」不能排除 `native_decide` 类公理（扫描 native_decide 命中 0）或语义错位（题述保真需人读 Statements）。
- 仓库无 CI、无已存检查结果；`project.json` 有定理清单但未验证清单与源码逐一对齐（Statements 以 `def X : Prop := …` 给出，theorem 在 Main 等文件）。
- 新闻对 Lean 的描述停留在「附 Lean 文件 / 意图机检」，不能引用为「已验证」。
- `lean-toolchain` 为 `leanprover/lean4:v4.34.1`（README 也写 4.34.1）。

### 来源（访问日期 2026-12-23）
- https://github.com/anthropics/crypto-notes
- https://github.com/anthropics/crypto-notes/blob/main/tools/lean/README.md
- https://github.com/anthropics/crypto-notes/tree/main/notes/000139-p-needs-superlinear-circuits/lean
- https://www.36kr.com/p/4124026159157257
- https://aiweekly.co/alerts/anthropic-dumps-222-cryptography-research-notes-on-github-claims-proofs-of

### 交接启动包（可直接粘贴给另一个 AI）
> 项目：`C:\Users\admin\WorkBuddy\2026-12-20-01-02-16`；GitHub `kuaitoukuai/ai-math-breakthroughs-2026`（v2.4.0）；网站 `https://workbuddy.link/p/L2F2TGakbvQOueNrrHWz4h`（node_id `L2F2TGakbvQOueNrrHWz4h`，数据表 `QwiRJiFqstnMkgsHIqwHhK`）。
> 数据：`data/top-claims-76.json`、`data/scorecard-2026-12-23.json`（含 T2.6）、`data/lean-audit-crypto-notes.json`。
> 复现：`python ai-math-tracker/lean_audit_1223.py` → `python ai-math-tracker/build_scorecard.py` → `python ai-math-tracker/build_v9.py` → `v9_test.py` → 托管 prepare/finalize（`db:math_claims` 替换为真实 ID）→ publish。
> 若要真编译：装 `leanprover/lean4:v4.34.1`（elan），在 `notes/000139-p-needs-superlinear-circuits/lean` 下 `lake build`，再跑 `python3 ../../../tools/lean/check.py audit basis lock replay`（README 给的命令）。
> 禁止：不要把「源码扫描 0 sorry」写成「已编译通过」；不要把 #178 说成无条件；不要在没有独立编译前给 T3 以上。

## 补充（2026-12-28）：「Lean 完成」的边界证据 —— 黄金图书馆 1% 错误率

Anthropic 12-23 官方博客《Tools for a Golden Library》（David Jordan 客座，https://www.anthropic.com/research/tools-for-a-golden-library ）给出一组关键的反向数据：
- 量子拓扑黄金库：421 pinnacles（385 里程碑定理 + 36 猜想陈述）、1,819 支撑定理、58 猜想、24,957 定义、356,248 Lean 文件、约 7,700 万行 Lean。
- 12-10 抽查六个外部 AI 生成库（OpenAI 10-06、AxiomMath Stacks Project、DeepMind formal-papers、Math, Inc. sphere packing、Tau Ceti、Prove2Me）共 13,605 个定理与定义，**约 1% 存在 critical 或 major 错误**（各库平均 0.2%–1.6%）。
- 对抗性审计覆盖 11 个库（含 FLT、RH、Hironaka 的 Lean 证明），共标记 **3,916 个疑似 critical/major 错误**（2,037 critical + 1,879 major），**尚未经人工确认**。
- 官方定义：critical = 使认证完全无意义；major = 定理与其形式化可证不同。主要风险在**定义**而非证明步骤：模型可能「悄悄强化假设或弱化结论」，极端情形是 **vacuity（空洞性）**——假设矛盾导致定理技术为真却无用。

**对判定规则的影响**：「提及 Lean + 有 Lean 文件 + 无公开失败报道 → Lean 完成」只保证**形式推导与题述未发现报错**，不等于「命题保真」或「高置信到可当定理」。黄金图书馆的 1% 抽样错误率与 3,916 个疑似标记，应作为该规则已知局限一并保留。
