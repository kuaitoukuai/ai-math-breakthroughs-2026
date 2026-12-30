# -*- coding: utf-8 -*-
"""
sync_native_db.py — 把托管「AI数学研究级宣称记录」原生 CSV 数据表从初始 26 条种子同步到最新校核口径。

背景（2026-12-30 大罗反馈）：前 3 个标签页（总览看板 / 全部记录 / 录入新进展）读的是托管原生表，
此前多轮只更新了静态 JSON（86 主库 / 32 消息），原生表一直停在 26 条种子（最新日期 12-15），造成「不是有最新消息了吗」的错觉。

策略（安全、可重入、零重复）：
  1. 通过 query_database_record.py 拉取现有记录，按「问题名称」精确匹配 26 个原有标题；
  2. 为每条生成 PropertyValue 格式的新属性，先跑 batch_update_database_records.py 原地更新这 26 条（保留 record_id）；
  3. 剩余 CURATED 新条目用 batch_add_database_records.py 批量追加；
  4. 写后回读 get_database_content.py 校验总条数与最大日期，并保存本地备份快照（不入仓库）。
用法：python sync_native_db.py --database-id "<DATABASE_ID>"
"""
import argparse, csv, io, json, os, subprocess, sys, datetime

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
PY = r"C:/Users/admin/.workbuddy/binaries/python/versions/3.13.12/python.exe"
DB_SCRIPTS = r"C:\Users\admin\AppData\Local\Programs\WorkBuddy\versions\5.14.2\resources\app.asar.unpacked\resources\plugins\workbuddy-builtin\skills\workbuddy-html\scripts\database"

COMPANY_OK = {"OpenAI", "Google DeepMind", "Anthropic", "xAI", "腾讯混元", "字节 Seed", "阿里通义",
              "Kimi 月之暗面", "DeepSeek", "智谱 GLM", "其他"}
CAT_OK = {"千禧年大奖", "著名猜想", "Erdős/OEIS", "经典清单", "其他开放问题"}
CTYPE_OK = {"宣称证明", "宣称反例", "部分进展"}
STATUS_OK = {"官方宣称", "Lean形式化", "专家核验", "被否定", "争议中", "待核实"}

# (old_key, date, company, region, cat, ctype, status, title, years, url, note)
ROWS = [
    # ===== 原有 26 条原地更新（old_key 非空，必须与现有 26 标题一一对应）=====
    ("Erdős 单位距离猜想（否证）", "2026-05-20", "OpenAI", "国外", "著名猜想", "宣称反例", "专家核验", "Erdős 单位距离猜想（1946，否证）", 80,
     "https://www.thepaper.cn/newsDetail_forward_34699708", "【主库 #3 / 能力榜 H·T3】9 位数学家联署核验评述，Gowers 称可投 Annals，Sawin 细化下界。已纠正早期误判：属数小时内独立验算次日形式化的正面案例。"),
    ("Navier–Stokes 存在性与光滑性（受迫版）", "2026-09-08", "OpenAI", "国外", "千禧年大奖", "宣称反例", "被否定", "纳维–斯托克斯存在性与光滑性（外力条件爆破宣称）", None,
     "https://github.com/kuaitoukuai/ai-math-breakthroughs-2026", "【能力榜 M·T0】宣称约 1 万智能体 88h 给出外力爆破；10-06 被指出自然语言稿与 Lean 稿至少两处不一致（引理 8.6 m+4 vs m+5）；扣分项，克雷未认定。"),
    ("数学与理论计算机科学十项进展", "2026-08-01", "OpenAI", "国外", "其他开放问题", "宣称证明", "Lean形式化", "Astra 十项长期未解问题（含非 sofic 群等，算力约 $2000）", None,
     "https://openai.com/index/ten-advances-in-mathematics/", "【主库 #27 / 能力榜 H·T2.6】10 项附 Lean 4 形式化，按 Lean 完成规则计 T2.6；其中 Connes 刚性反例被 Nielsen 驳回（单独 T0 扣分）。"),
    ("GitHub 批量发布 722 篇手稿（372 族）", "2026-10-06", "OpenAI", "国外", "其他开放问题", "宣称证明", "官方宣称", "OpenAI 722 篇数学手稿批量发布（372 族，批量层）", None,
     "https://github.com/openai/math", "【主库 #8 批量层】约 42% 主结果形式化；次日撤回 3 篇、修订 14 篇；批量层不单列主榜加分（仓库后续更新见 R 副榜）。"),
    ("四维光滑庞加莱猜想（反例宣称）", "2026-12-04", "OpenAI", "国外", "著名猜想", "宣称反例", "专家核验", "四维光滑庞加莱猜想（OpenAI 构造怪四维球面）", None,
     "https://www.thepaper.cn/newsDetail_forward_34699708", "【主库 #47 / 能力榜 H·T3】更正旧状态「待核实」为「专家核验」（核心引理 Lean 通过、Sutherland 独立核验单个怪球面，无穷家族未全面核验）；4D 光滑庞加莱非 Clay 千禧年七题，类别由「千禧年大奖」纠正为「著名猜想」。"),
    ("AlphaProof Nexus：9 道 Erdős + 44 条 OEIS 猜想", "2026-05-21", "Google DeepMind", "国外", "Erdős/OEIS", "宣称证明", "专家核验", "DeepMind 开放问题清扫：9 个 Erdős（含 2 道悬 56 年）", 56,
     "https://www.science.org/doi/10.1126/science.aej2213", "【主库 #4 / R 副榜第 1】另有 44 个 OEIS（同线合计 58 道含 Hilbert 函数对数凹性，见 R 副榜）；全部 Lean 机检、Science 2026-10 同行评审。Erdős 清扫按口径不入主榜。"),
    ("Aletheia 扫 700 道 Erdős 自主解 4 道", "2026-01-15", "Google DeepMind", "国外", "Erdős/OEIS", "宣称证明", "专家核验", "Aletheia 扫 700 道 Erdős（4 个新解，arXiv:2601.22401）", None,
     "https://arxiv.org/abs/2601.22401", "【主库 #23】700 题中 13 个有意义解里 9 个为文献检索、4 个新解；官方明确不宣称 L3/L4 突破。Erdős 清扫归副榜。"),
    ("Cohen–Lenstra 5-挠猜想", "2026-12-05", "Google DeepMind", "国外", "著名猜想", "宣称证明", "Lean形式化", "Cohen–Lenstra 5-挠猜想（191 页 + 端到端 Lean）", None,
     "", "【原生种子保留补充】191 页证明 + 端到端 Lean 形式化；按主库分类未列入 86 条主事件，作为 Lean 形式化动态保留。"),
    ("Riemann ζ 临界线零点比例下界 41.6%→67.2%", "2026-08-10", "Anthropic", "国外", "著名猜想", "部分进展", "专家核验", "Riemann ζ 临界线零点比例下界 41.6% → 67.2%（部分进展）", None,
     "https://www.anthropic.com/research/riemann-zeta", "【原生种子保留补充】官方博客，Conrey、Goldston 审阅，附 Lean；属部分进展非完整黎曼猜想解决，不计千禧年题。"),
    ("雅可比猜想（三维反例）", "2026-07-20", "Anthropic", "国外", "著名猜想", "宣称反例", "专家核验", "雅可比猜想（1939，三维反例）", 87,
     "", "【主库 #5 / 能力榜 H·T3】三行公式反例，数学家当日复核、SymPy 验证、数日内 Lean 形式化，陶哲轩重构解释；平面情形仍开放。"),
    ("黎曼猜想 + 广义黎曼猜想（GRH）", "2026-11-20", "Anthropic", "国外", "千禧年大奖", "宣称证明", "争议中", "黎曼猜想 / 广义黎曼猜想（Anthropic 1700 万行 Lean 宣称）", 167,
     "https://www.anthropic.com/research", "【主库 #12 / 能力榜 M·T2.5（争议未撤回 ≠ 否定）】Lean FRO + Mathlib 11-21 认证、Sutherland 独立编译通过；Nielsen 公开称「同义反复」，维持 T2.5 有争议。克雷未认定。"),
    ("不变子空间问题（反例）", "2026-12-03", "Anthropic", "国外", "著名猜想", "宣称反例", "官方宣称", "希尔伯特空间不变子空间问题（Anthropic 宣称证伪）", None,
     "", "【主库 #41 / 能力榜 H·T1】Claude 独立署名 5 页论文；scorecard 按 T1（仅官方宣称）计，尚无广泛独立复现。"),
    ("双素数猜想渐近密度上界", "2026-07-22", "xAI", "国外", "著名猜想", "部分进展", "官方宣称", "双素数猜想渐近密度上界（xAI 旁证）", None,
     "", "【主库 #42 / R 副榜 xAI】部分进展（scorecard R 副榜 T1 标注），非完整证明孪生素数猜想。"),
    ("Poisson 半群超压缩在 S⁴ 失效", "2026-07-09", "xAI", "国外", "著名猜想", "宣称反例", "Lean形式化", "Poisson 半群超压缩在 S⁴ 失效（xAI 旁证）", None,
     "", "【主库 #43 / R 副榜 xAI】R 级研究旁证（scorecard R 副榜 T2），不计入主榜。"),
    ("和差集指数上确界 = 2（加法组合学）", "2026-07-31", "腾讯混元", "国外" if False else "国内", "著名猜想", "宣称证明", "专家核验", "和差集指数上确界 = 2（加法组合学，悬 50 年）", 50,
     "", "【主库 #46】加法组合学旁证（R 级非千禧年主口径），数学家核验。"),
    ("Hammer 点源 X 射线问题（反例）", "2026-12-04", "腾讯混元", "国内", "著名猜想", "宣称反例", "Lean形式化", "Hammer 点源 X 射线问题（1961，Hy4 构造反例）", 65,
     "https://hunyuan.tencent.com/h5/research", "【主库 #44 / 能力榜 H·T2.5】Hy4 构造两个不同凸体否定；HyProver 推广 + 自建 HYM140 评测 + 开源轨迹；第三方独立核验报道仍有限。"),
    ("丘成桐圆周作用猜想（反例）", "2026-12-03", "腾讯混元", "国内", "著名猜想", "宣称反例", "专家核验", "丘成桐圆周作用猜想（Hyra 2.0 协同证明）", None,
     "https://hunyuan.tencent.com/research/100127?langVersion=zh", "【主库 #45 / 能力榜 H·T3】更正旧状态「待核实」：Hyra 官方页称协同数学家已核验并整理好证明（scorecard T3）。"),
    ("三维粘性挂谷猜想 Lean 形式化", "2026-09-01", "字节 Seed", "国内", "著名猜想", "宣称证明", "Lean形式化", "三维粘性挂谷猜想 Lean 形式化（约 180 万行）", None,
     "", "【主库 #36 / F 级不计分】90% 由 Seed-Prover 生成；属已证定理的 Lean 形式化（F 级），不是对未解问题的首次证明，不计分。"),
    ("BermudaScope：约 20 年猜想反例", "2026-12-15", "阿里通义", "国内", "著名猜想", "宣称反例", "待核实", "BermudaScope：约 20 年猜想反例（阿里，待核实）", 20,
     "", "【主库 #37 / R 副榜 T1】原表最新一条（12-15）保留并标注待核实；R 副榜 T1 不入主榜。"),
    ("Erdős #263 Lean 证明", "2026-11-15", "Kimi 月之暗面", "国内", "Erdős/OEIS", "宣称证明", "被否定", "Erdős #263 Lean 证明（Kimi，被人类否定）", None,
     "", "【主库 #38 / R 副榜 T0】被人类否定；R 副榜记录、主榜 0 分。"),
    ("Connes 刚性猜想（反例）", "2026-08-01", "OpenAI", "国外", "著名猜想", "宣称反例", "被否定", "Connes 刚性猜想（Astra 十项之一，次日被驳）", None,
     "", "【能力榜 H·T0】反例次日被 Nielsen 逐行核查 3.7 万行 Lean 后驳回（构造的群不满足 ICC 与性质 T）；扣分项。"),
    ("Hodge 猜想相关 3 篇手稿（撤回）", "2026-10-07", "OpenAI", "国外", "千禧年大奖", "宣称证明", "被否定", "Hodge 猜想相关 3 篇手稿（722 批次，撤回）", None,
     "", "【能力榜 H·T0】10-06 发布 722 篇，10-07 撤回 3 篇（符号错误）、修订 14 篇、更新引用 13 篇，722→719。"),
    ("Erdős #411（Claude 证明）", "2026-04-03", "OpenAI", "国外", "Erdős/OEIS", "宣称证明", "被否定", "Erdős #411 相关宣称（原表主体标 OpenAI、题注 Claude，存疑被否）", None,
     "", "【原生种子保留】原表主体为 OpenAI 而标题写 Claude，主体归属存疑且已被否定；Erdős 题归否定旁证。"),
    ("Erdős #51（ChatGPT 单页证明）", "2026-01-11", "OpenAI", "国外", "Erdős/OEIS", "宣称证明", "被否定", "Erdős #51（ChatGPT 单页证明，被否定）", None,
     "", "【原生种子保留】Erdős 开放题社区案例，被否定线记录。"),
    ("GPT-5 解决 10 道 Erdős 问题（闹剧）", "2025-10-18", "OpenAI", "国外", "Erdős/OEIS", "宣称证明", "被否定", "GPT-5「解决 10 道 Erdős」闹剧（降级为文献检索）", None,
     "", "【主库 #21】被 Tao 等社区核查降级为文献检索/已知结果汇编；典型负面案例。"),
    ("Navier–Stokes 稿码不一致", "2026-10-06", "OpenAI", "国外", "千禧年大奖", "部分进展", "争议中", "Navier–Stokes 受迫版稿码不一致质疑（Bastounis 等）", None,
     "", "【主库 #7 关联过程记录】10-06 arXiv:2610.08144 指出自然语言稿与 Lean 稿至少两处不一致；与 9-08 宣称事件构成否定/扣分链条。"),

    # ===== 以下为新增补齐条目（old_key 为空）：scorecard 剩余事件 + 主口径 + 12-16~12-30 最新 =====
    (None, "2026-12-30", "OpenAI", "国外", "千禧年大奖", "宣称证明", "专家核验", "强 BSD 猜想 / 数域阿贝尔簇完整 BSD（Family 387，Rubinstein 核验完成升 T3）", None,
     "https://mrubinst.github.io/openai-bsd-lean-check/", "【主库 #79 / 能力榜 M·T3（12-30 升档）】12-25 手稿、12-27 07:10 UTC 合并（8 篇 2478 页，11 个挑战）；Rubinstein 独立核验 12-30 04:00 UTC 全部完成（2-patch 树 100%：18,108 replay、11/11 Comparator、6/6 内核），大罗拍板 T2.6→T3（OpenAI 23.2）。仅 s=1 附近局部定义，克雷仍列未解；「Sutherland 70/88」钛媒体有引述但属二手待一手确认。"),
    (None, "2026-12-30", "其他", "国外", "其他开放问题", "宣称证明", "Lean形式化", "匿名 constantterm/gln 朗兰兹互反与 29 项主定理（「不明确（匿名主体）」T2.6）", None,
     "https://math.mit.edu/~drew/gln/", "【主库 #85 / 能力榜 H·T2.6】匿名仓库 129,496 Lean 文件 / 1816 万行（GL_n 朗兰兹、大黎曼、Ramanujan–Selberg、Fontaine–Mazur 等），疑似 Alpöge/Anthropic 未认领。Sutherland 8 项检查 5 过、1 运行、2 无结论、0 拒绝；单列「不明确」计 2.1 分（12-30 量子位/36kr 报道）。"),
    (None, "2026-12-29", "其他", "国内", "其他开放问题", "宣称证明", "官方宣称", "北大刘济豪：函数域全局朗兰兹函子性与拟分裂约化群互反（AI 初稿 v2）", None,
     "https://jihaoliu.org/abs/2612.0205/", "【主库 #86 个人对照】liuxiv:2612.0205（v1 12-28 2596 页 → v2 12-29 396 页），Danus_v6.3 + Claude Code（GPT 6.3-Astra / Opus 5.6）；机器验证 ✓、人类核验 ✗。个人/人类对照不入公司主榜。"),
    (None, "2026-12-28", "其他", "国外", "其他开放问题", "部分进展", "争议中", "「张量欧几里得几何」通用框架引发 Lean 一致性与命题保真社区质疑", None,
     "", "【主库 #84 社区背景】Zelinsky、Henke 等质疑算术/张量欧几里得框架跨领域复用是否存在隐藏漏洞；尚无利用 Lean 漏洞的证据。"),
    (None, "2026-12-27", "Google DeepMind", "国外", "其他开放问题", "部分进展", "官方宣称", "DeepMind 上线 Gemini 密码分析专项防护；陶哲轩谈 AI 破解加密；Aaronson 披露 OpenAI 委员会", None,
     "https://aihot.news/items/hsccstc59aexne8e3hmfe9ri3", "【主库 #82 社区背景】Gemini Carbon/Neon 加防护（AIHOT 12-29 亦报道）；陶哲轩 12-26 谈加密；Aaronson 披露 Gowers/Witten 等专家委员会。另 Aaronson 12-26 称预计 AI 一年内解决 P vs NP（已补进消息来源）。"),
    (None, "2026-12-24", "其他", "国外", "其他开放问题", "部分进展", "争议中", "547 人联署公开信谴责 Alpöge 代码混淆（「Leanslop」，AHM/AGMAI 争议升级）", None,
     "https://the-decoder.com/mathematicians-call-for-boycott-of-anthropic-researcher-over-millions-spent-on-supposedly-historic-proofs-they-dismiss-as-leanslop/", "【主库 #62 社区背景】联署从 424 增至 547 人；The Decoder 报道估 Hadamard 矩阵耗约 400 万美元算力。流程评级受影响。"),
    (None, "2026-12-23", "Anthropic", "国外", "其他开放问题", "宣称证明", "Lean形式化", "Anthropic × David Jordan「黄金图书馆」量子拓扑 Lean 库与 1% 错误率审计", None,
     "https://www.anthropic.com/research/tools-for-a-golden-library", "【主库 #80 关键边界证据】421 pinnacles / 24,957 定义 / 约 7700 万行；抽查 6 个外部 AI 库 13,605 条约 1% critical/major 错误（0.2%–1.6%），主要风险在定义保真 →「Lean 完成 ≠ 高置信」。"),
    (None, "2026-12-23", "Anthropic", "国外", "其他开放问题", "部分进展", "争议中", "Claude Opus 5.6 / Sonnet 5.6 数学与密码研究保守限制（MathArena 半数拒答）", None,
     "https://www.theverge.com/ai-artificial-intelligence/1061986/claude-is-refusing-to-do-a-ton-of-math-now", "【主库 #81】The Verge 报道：限制过宽导致数学研究几乎难以开展；影响后续 AI 数学能力测评。"),
    (None, "2026-12-22", "Anthropic", "国外", "其他开放问题", "宣称证明", "官方宣称", "crypto-notes：Anthropic 深夜静默上传 222 篇 Claude 研究笔记（批量层）", None,
     "https://github.com/anthropics/crypto-notes", "【主库 #68 批量层】MIT/CC0、不收 PR/Issue；源码级核验 0 sorry（未本机 lake build）；9 篇数学笔记核验见 lean-audit 数据。"),
    (None, "2026-12-22", "Anthropic", "国外", "其他开放问题", "宣称反例", "Lean形式化", "柯尔莫哥洛夫猜想反例（P 需要 n(log n)^c 门电路；crypto-notes #139）", None,
     "https://github.com/anthropics/crypto-notes", "【主库 #69 / 能力榜 H·T2.6】23,755 行 Lean 工程 0 sorry、仅三条标准公理；任意深度/二元门/量子电路成立；未本机独立编译。"),
    (None, "2026-12-22", "Anthropic", "国外", "著名猜想", "宣称证明", "Lean形式化", "四维球面识别不可判定（拓扑与光滑两版本；crypto-notes #142）", None,
     "https://github.com/anthropics/crypto-notes", "【主库 #70 / 能力榜 H·T2.6】17,763 行 Lean 0 sorry；与 MacManus–Vankov 路线独立。"),
    (None, "2026-12-22", "Anthropic", "国外", "著名猜想", "宣称证明", "Lean形式化", "加法基猜想（1992，Jaeger–Linial–Payan–Tarsi；crypto-notes #213）", None,
     "https://github.com/anthropics/crypto-notes", "【主库 #71 / 能力榜 H·T2.6】2,485 行 Lean 0 sorry，任意 2(p−1) 个基。"),
    (None, "2026-12-22", "Anthropic", "国外", "著名猜想", "宣称反例", "Lean形式化", "非 sofic 双曲群（Gromov 问题显式反例；crypto-notes #193）", None,
     "https://github.com/anthropics/crypto-notes", "【主库 #72 / 能力榜 H·T2.6】8,318 行 Lean 0 sorry。"),
    (None, "2026-12-22", "Anthropic", "国外", "其他开放问题", "宣称证明", "Lean形式化", "Aaronson–Ambainis 猜想（2009，O(T^5) 结果；crypto-notes #140）", None,
     "https://github.com/anthropics/crypto-notes", "【主库 #73】R 级放宽口径列副榜 T2.6（与超立方体、List 1-2-3、量子熵、图同构同列 R 副榜）。"),
    (None, "2026-12-19", "OpenAI", "国外", "千禧年大奖", "宣称证明", "专家核验", "BSD 猜想秩部分（千禧年弱 BSD，896 页；Sutherland 检查通过）", None,
     "", "【主库 #49 / 能力榜 M·T3】Sutherland 独立检查 40/40（合并终版 48 项）全过、仅三条标准公理；克雷 12-23 声明称意义重大但通往人类理解仍艰难（需合格出版满两年）。"),
    (None, "2026-12-16", "Anthropic", "国外", "其他开放问题", "部分进展", "专家核验", "Sutherland 可读版整理：除 41 项外另挖 62 条未公布定理（60 条 480 项检查全过）", None,
     "https://math.mit.edu/~drew/alpoge-anon-claude/further/", "【主库 #61 更新】Claude Code 还原 28 万编码标识符、命名 2,193 声明；41 主命题仅 2 条对上 Formal Conjectures；命题保真仍是独立人类任务。"),
    (None, "2026-12-14", "OpenAI", "国外", "著名猜想", "宣称证明", "Lean形式化", "Beal 猜想（OpenAI 算术张量几何路线，附 Lean）", None,
     "", "【主库 #33 / 能力榜 H·T2.6】Lean 翻译完成，按 Lean 完成规则计 T2.6；Sutherland 提醒 Lean 检查 ≠ 论文宣称。"),
    (None, "2026-12-13", "OpenAI", "国外", "千禧年大奖", "宣称证明", "专家核验", "广义黎曼猜想 / 扩展黎曼（OpenAI 145 页手稿，Rubinstein 1083 文件机检通过）", None,
     "", "【主库 #32/#50 / 能力榜 M·T3】Rubinstein 独立机检 1083 文件约 20 万行多检查器通过、Sutherland 检查通过；题述保真与文字证明仍待社区审阅，克雷未认定。"),
    (None, "2026-12-12", "Anthropic", "国外", "著名猜想", "宣称证明", "专家核验", "Anthropic 41 项数论命题（含 abc、Vojta、扩展 RH；1457 万行 Lean 全过 41/41）", None,
     "https://math.mit.edu/~drew/alpoge-anon-claude/", "【主库 #14 / 能力榜 H·T3】Sutherland 12-14 独立核验 41/41 全过（多检查器 + 仅三标准公理）；代码混淆引发 AGMAI 声明与后续联署。"),
    (None, "2026-12-12", "OpenAI", "国外", "著名猜想", "宣称证明", "官方宣称", "abc 猜想（OpenAI 算术张量几何批次宣称）", None,
     "", "【能力榜 H·T1】Sutherland 检查发现部分证明报错（OpenAI 称不同推理路径、不改变定理含义），未形式化部分官方自认「可能有问题」→ T1。"),
    (None, "2026-12-12", "OpenAI", "国外", "著名猜想", "宣称证明", "官方宣称", "Vojta 猜想（OpenAI 12-12 算术张量几何批次）", None,
     "", "【能力榜 H·T1】与 abc 同批；Dupuy 评价「一年前会说还差 200 年」；仅官方宣称。"),
    (None, "2026-12-12", "OpenAI", "国外", "著名猜想", "宣称证明", "官方宣称", "Schanuel 猜想（OpenAI 12-12 批次算术张量几何手稿）", None,
     "", "【能力榜 H·T1】同批 8 篇算术张量几何/超越数手稿之一；未见独立核验。"),
    (None, "2026-12-07", "Anthropic", "国外", "著名猜想", "宣称反例", "专家核验", "四维光滑庞加莱猜想（Anthropic 独立证伪，12-07 公开）", None,
     "https://www.thepaper.cn/newsDetail_forward_34699708", "【主库 #48 / 能力榜 H·T3】与 OpenAI 同期独立得到；Manolescu 等公开 Lean 代码、纲要与文字证明，Sutherland 独立核验。"),
    (None, "2026-12-04", "其他", "国外", "千禧年大奖", "部分进展", "官方宣称", "克雷数学研究所（Clay）声明：黎曼宣称具历史意义，但严格人类理解需漫长过程", None,
     "", "【主库 #53 机构立场】Clay 12-04 与 12-23 两次说明：不认定任何千禧年题解决，获奖需合格出版后满两年；作为顶级机构口径基准记录。"),
    (None, "2026-12-10", "其他", "国内", "著名猜想", "宣称证明", "官方宣称", "【人类对照】刘建亚、李嘉旻《哥德巴赫猜想的假设性证明》（GRH + 谱假设下）", None,
     "https://news.qq.com/rain/a/20261226A0CEKK00", "【主库 #83 人类对照】在 GRH 与作者谱假设下条件性证明充分大偶数哥德巴赫（12-10 Hexagon），非无条件、非 AI；作国内人类进展对照。"),
    (None, "2026-11-23", "Anthropic", "国外", "著名猜想", "宣称证明", "官方宣称", "瓦利安特猜想 VP ≠ VNP（Anthropic Claude 署名论文）", None,
     "", "【主库 #57 / 能力榜 H·T1】1979 年复杂性问题；Claude 署名，同日 OpenAI 亦公布；无独立核验。"),
    (None, "2026-11-23", "OpenAI", "国外", "著名猜想", "宣称证明", "官方宣称", "瓦利安特猜想 VP ≠ VNP（OpenAI，11-06 取得 11-23 公布）", None,
     "", "【主库 #58 / 能力榜 H·T1】双方同日公布；11-24 另发 9 篇（2 篇扩展该证明）；无独立核验。"),
    (None, "2026-11-20", "Anthropic", "国外", "千禧年大奖", "宣称反例", "Lean形式化", "三维纳维–斯托克斯无外力有限时间爆破（Alpöge + Buckmaster）", None,
     "", "【主库 #56 / 能力榜 M·T2.6】79 页 + Lean（普通与周期空间），按 Lean 完成规则计 T2.6；陶哲轩称策略清楚需规范文本；数值证书未公开、Lean 包未本机重建。"),
    (None, "2026-10-27", "Anthropic", "国外", "其他开放问题", "宣称反例", "官方宣称", "指数时间假设（ETH）证伪：A·2^o(n) 时间算法（Claude）", None,
     "", "【主库 #55 / R 副榜】复杂性理论开放问题证伪宣称（scorecard 列 R 副榜 T2.6），Impagliazzo 等受托核查中。"),
    (None, "2026-10-15", "其他", "国内", "著名猜想", "宣称证明", "专家核验", "三维 Ghys 猜想（1995，30 余年；书生-S2 + 北大团队人机协同）", 30,
     "https://stdaily.com/web/gdxw/2026-10/15/content_596583.html", "【主库 #11 / 能力榜 H·T3】上海 AI Lab + 北大：人机协同推演，北大董彬/刘若川团队 5 天产出 55 万行 Lean，4 条主定理形式化验证通过（上海 AI Lab 主榜唯一 H 级）。"),
    (None, "2026-10-07", "OpenAI", "国外", "千禧年大奖", "宣称证明", "官方宣称", "霍奇猜想 CM 阿贝尔簇特殊情形（OpenAI 部分结果）", None,
     "", "【主库 #54 / 能力榜 M·T1】仅特殊情形部分结果，一般霍奇猜想仍开放；同批 3 篇 Hodge 相关手稿撤回（见撤回记录）。"),
    (None, "2026-09-29", "OpenAI", "国外", "千禧年大奖", "宣称证明", "官方宣称", "杨–米尔斯存在性（OpenAI 纯存在性部分，不含质量间隙）", None,
     "", "【能力榜 M·T1】仅存在性宣称、质量间隙仍开放；未见独立形式化 → T1。"),
    (None, "2026-07-15", "其他", "国外", "著名猜想", "宣称证明", "专家核验", "麦克斯韦猜想（The Maxwell Conjecture is False，AI + 三位数学家）", None,
     "", "【主库 #25 主口径】AI 与三位数学家合作证伪麦克斯韦猜想（经典几何/场论开放问题）。"),
    (None, "2026-07-01", "Anthropic", "国外", "著名猜想", "宣称证明", "待核实", "六维球面存在复结构（Alpöge + Claude 宣称）", None,
     "", "【主库 #26 / 能力榜 H·T1 边界】宣称六维球面复结构，S2 待核验（scorecard 以 H·T1 计 0.75 分，主库标非顶级旁证，两处口径差异在此注明）。"),
    (None, "2026-04-06", "其他", "国内", "其他开放问题", "宣称证明", "专家核验", "交换代数 Anderson 猜想（北大 AI4Math，约 1.9 万行 Lean）", None,
     "", "【主库 #2 放宽口径主口径】约 1.9 万行 Lean 4 核验，效率≥10× 资深专家；scorecard 列 R 副榜 T3（主体为高校团队非公司）。"),
]


def run_py(script_name, payload=None, extra_args=None):
    cmd = [PY, os.path.join(DB_SCRIPTS, script_name)] + (extra_args or [])
    kwargs = {"capture_output": True, "encoding": "utf-8", "errors": "replace", "timeout": 120}
    if payload is not None:
        kwargs["input"] = json.dumps(payload, ensure_ascii=False)
        cmd.append("--stdin")
    r = subprocess.run(cmd, **kwargs)
    out = (r.stdout or "").strip()
    try:
        return json.loads(out)
    except Exception:
        return {"raw": out, "stderr": r.stderr, "code": r.returncode}


def to_props(r):
    (_, date, company, region, cat, ctype, status, title, years, url, note) = r
    assert company in COMPANY_OK, company
    assert cat in CAT_OK, cat
    assert ctype in CTYPE_OK, ctype
    assert status in STATUS_OK, status
    p = {
        "公司": {"select": company},
        "地区": {"select": region},
        "日期": {"date": date + "T00:00:00Z"},
        "问题类别": {"select": cat},
        "宣称类型": {"select": ctype},
        "验证状态": {"select": status},
        "问题名称": {"text": title},
        "备注": {"text": note},
    }
    if years is not None:
        p["悬置年限"] = {"number": int(years)}
    if url:
        p["来源链接"] = {"url": {"text": "原文", "link": url}}
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--database-id", required=True)
    ap.add_argument("--apply", action="store_true", help="实际写库（不加则只 dry-run 打印计划）")
    args = ap.parse_args()
    db_id = args.database_id

    titles = [r[7] for r in ROWS]
    assert len(titles) == len(set(titles)), "CURATED 内存在重复标题"
    old_keys = [r[0] for r in ROWS if r[0] is not None]
    assert len(old_keys) == len(set(old_keys)) == 26

    # 拉全量现有记录（分页）
    existing, cursor = [], None
    while True:
        payload = {"database_id": db_id, "page_size": 100}
        if cursor:
            payload["start_cursor"] = cursor
        d = run_py("query_database_record.py", payload)
        existing.extend(d.get("results", []))
        if d.get("has_more") and d.get("next_cursor"):
            cursor = d["next_cursor"]
        else:
            break
    print("现有原生表记录:", len(existing))

    by_old_title = {r.get("问题名称"): r for r in existing}
    missing_old = [k for k in old_keys if k not in by_old_title]
    assert not missing_old, "现有表未找到标题: " + str(missing_old)

    updates = [{"record_id": by_old_title[k]["record_id"], "properties": to_props(r)} for r in ROWS if r[0] is not None for k in [r[0]]]
    adds = [to_props(r) for r in ROWS if r[0] is None]
    print(f"计划：原地更新 {len(updates)} 条，新增 {len(adds)} 条 → 目标总条数 {len(ROWS)}")
    print("最新日期样本:", sorted([r[1] for r in ROWS], reverse=True)[:6])

    if not args.apply:
        print("DRY-RUN 完成（未写库）")
        return

    # 更新（≤100 一批）
    u = run_py("batch_update_database_records.py", {"database_id": db_id, "records": updates})
    print("update resp keys:", list(u.keys())[:8], "err?" , u.get("error"))

    # 新增（每批 50 条，稳妥）
    for i in range(0, len(adds), 50):
        a = run_py("batch_add_database_records.py", {"database_id": db_id, "records": adds[i:i+50]})
        print(f"add batch {i}-{i+len(adds[i:i+50])} resp:", str(a)[:160])

    # 回读校验 CSV
    c = run_py("get_database_content.py", None, ["--database-id", db_id])
    content = c.get("content", "")
    rows = list(csv.reader(io.StringIO(content)))
    data_rows = rows[1:]
    date_idx = rows[0].index("日期") if "日期" in rows[0] else 2
    dates = [r[date_idx][:10] for r in data_rows if len(r) > date_idx]
    print("写后回读条数:", len(data_rows), "最大日期:", max(dates) if dates else None, "最小日期:", min(dates) if dates else None)
    # 本地备份（存 %TEMP%，不入仓库）
    bak = os.path.join(os.environ.get("TEMP", ROOT), "native_db_after_sync.csv")
    io.open(bak, "w", encoding="utf-8-sig", newline="").write(content)
    print("本地备份:", bak)


if __name__ == "__main__":
    main()
