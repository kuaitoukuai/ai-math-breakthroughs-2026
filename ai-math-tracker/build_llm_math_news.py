# -*- coding: utf-8 -*-
"""
build_llm_math_news.py — 「著名大模型公司数学动态全记录（含未达顶级口径条目）」数据集构建。
背景：大罗 2026-12-30 要求专门搜索 Google、Kimi、GLM、DeepSeek 等更多著名大模型公司，
      列出其与数学相关的新闻/开源项目/消息；未达顶级数学问题口径的也要记录并标记，防止新闻缺漏。
口径纪律：
  - 本数据集为「防漏补充层」，全部显式标记分类与「不计入主榜原因」；
  - 不改动主榜分数与主库主口径（顶级问题库 86 条主口径仍 37、主榜分数不变）；
  - 开放问题 R 级旁证若已在主库/R 副榜体现，本表做交叉引用、不重复加分。
输出：data/llm-company-math-news.json / .csv
"""
import io, os, json, csv, collections

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
DATA = os.path.join(ROOT, "data")

CATS = [
    "形式化证明工具/开源模型",
    "竞赛成绩（口径剔除）",
    "研究级基准（口径剔除）",
    "开放问题探索（非顶级主口径）",
    "已证定理形式化（F 级）",
    "专用数学模型/方法",
    "泛数理推理/周边动态",
]

# 每条：company, region, date, cat, top_level, oss, status, title, summary, reason, links, related
RAW = [
    # ================= Google / Google DeepMind =================
    ("Google DeepMind", "国外", "2025-11-12", CATS[4], "非开放问题（已证竞赛题形式化）", "闭源（论文与代码说明公开）", "Nature 同行评审发表（arXiv 预印本亦公开）",
     "AlphaProof（搭配 AlphaGeometry 2）实现 IMO 2024 银牌级形式化证明，正式发表于 Nature",
     "AlphaProof 是 Google DeepMind 基于 Lean 强化学习的形式化证明系统：在 2024 年 IMO 测试中对专家预先 Lean 形式化的题目解出 4/6 题，得 28/42 分达当年银牌线（含第 6 题等难题），几何题由 AlphaGeometry 2 协助；与 AlphaGeometry 2 组合形成竞赛级形式化数学系统。论文《Olympiad-level formal mathematical reasoning with reinforcement learning》2025-11-12 在 Nature 发表。",
     "竞赛题（IMO）+ 已证定理形式化：手册 3.1 明确剔除竞赛题，且题目本身有已知答案；不算公开未证明的顶级数学问题突破。",
     [("Nature 论文", "https://www.nature.com/articles/s41586-025-09833-y"), ("2025-07-21 官方博客（含 2024 对照）", "https://deepmind.google/blog/advanced-version-of-gemini-with-deep-think-officially-achieves-gold-medal-standard-at-the-international-mathematical-olympiad/")],
     "手册 R 副榜 / F 级口径说明的典型案例"),

    ("Google DeepMind", "国外", "2025-07-21", CATS[1], "非开放问题（竞赛题）", "闭源（解题过程公开）", "官方博客 + IMO 组委会官方认证评分",
     "高级版 Gemini Deep Think 获 IMO 2025 官方认证的金牌水平（35/42 分）",
     "Gemini Deep Think 高阶版以纯自然语言（英语）在官方考试时限（2 天 × 4.5 小时）内解出 IMO 2025 前 5 题，获 35/42 分（最低金牌分），解题方案获 IMO 主席 Gregor Dolinar 确认；未解出第 6 题。官方采用并行思维（parallel thinking）扩展测试时计算。",
     "竞赛题成绩：IMO 有标准答案、属手册明确剔除的竞赛口径；但它是国际认可度很高的 AI 数学里程碑，故完整记录。",
     [("DeepMind 官方博客", "https://deepmind.google/blog/advanced-version-of-gemini-with-deep-think-officially-achieves-gold-medal-standard-at-the-international-mathematical-olympiad/"), ("中国科学院转载盘点", "https://www.cas.cn/zt/kjzt/2025kjpd/yspx25/202601/t20260121_5096837.shtml")],
     "R 副榜 DeepMind 行背景；主库 #81/#82 旁证脉络"),

    ("Google DeepMind", "国外", "2026-02-11", CATS[3], "R 级开放问题（非主口径）", "闭源（论文公开）", "官方研究博客 + 2 篇研究论文（数学家合作）",
     "Gemini Deep Think 转向研究级数学：发布《Towards Autonomous Mathematics Research》与科研协作案例集",
     "Google DeepMind 于 2026-02-11 发布官方博客，总结 Deep Think 从 IMO 金牌走向科研数学：两篇配套论文分别为《Towards Autonomous Mathematics Research》（面向自主数学研究）与《Accelerating Scientific Research with Gemini: Case Studies and Common Techniques》。在数学家指导下处理专业研究级数学、物理、计算机科学问题；其 Aletheia 智能体路线在 700 个 Erdős 开放问题中解出约 6.5%（第三方分析指出其余大量回答错误或空洞），典型体现「开放问题部分产出 vs 高错误率」并存。",
     "开放问题探索以 Erdős 题与案例研究为主（手册将常规 Erdős 清扫归 R 级旁证/副榜，且该批结果部分已计入 R 副榜 DeepMind 58 题，不在主榜重复加分）。",
     [("DeepMind 官方博客", "https://deepmind.google/blog/accelerating-mathematical-and-scientific-discovery-with-gemini-deep-think/"), ("AI News Home 摘要", "https://ainewshome.com/article/google-deepmind-publishes-two-papers-on-ai-assisted-research-using-gemini-deep-think/"), ("第三方 Erdős 表现分析", "https://zenodo.org/records/18627025")],
     "能力榜 R 副榜第 1（DeepMind 58 题）/ 主库 #82 生态"),

    ("Google DeepMind", "国外", "2026-05-07", CATS[2], "非开放问题（研究级测试集）", "闭源（论文公开）", "arXiv 论文（官方团队报告基准成绩）",
     "Google DeepMind 推出「AI 联合数学家」（AI Co-Mathematician），自评 FrontierMath Tier 4 达 48%",
     "2026-05-07 发布的智能体协作数学平台，提供异步有状态工作空间（构思、文献检索、计算探索、定理证明、理论构建、失败假设追踪），面向数学家交互式开放式研究；官方报告早期测试中 FrontierMath Tier 4 得 48%，并协助研究人员探索开放问题与定位文献。",
     "FrontierMath Tier 4 属基准测试集（有标准答案、手册明确剔除）；具体开放问题案例未形成主口径级公司官方宣称。",
     [("智源社区论文解读", "https://hub.baai.ac.cn/view/54820")],
     "R 副榜 DeepMind 路线注脚"),

    ("Google DeepMind", "国外", "2026-11-19", CATS[2], "非开放问题（研究级测试集）", "闭源", "Epoch AI 官方独立运行评测（有日志）",
     "Gemini 4 Neon 在 Epoch FrontierMath Tier 4（v2）官方评测中达 97.6%，Google 系稳居第一梯队",
     "据 Epoch AI 官方运行、Pydantic 模型库转载的 FrontierMath Tier 4 v2 榜单（2026-12-07 更新，共 43 题、允许 Python 工具与最多 100 万 token 预算）：Gemini 4 Neon（xhigh）97.6%（2026-11-19 评测，标准误 ±2.4），Gemini 4 Carbon（high）95.1%（11-02），Gemini 4 Hydrogen（xhigh）87.8%（11-13），Gemini 4 Argon 78.0%；旧 Gemini 2.5 Pro 在无工具/低配置下为 0.0%（6-11）。",
     "研究级基准测试成绩（43 道有标准答案的难题），按手册 3.1 明确剔除；同时需注意榜单前部已趋饱和、满分模型并列、OpenAI 资助方关系由 Epoch 公开披露。",
     [("FrontierMath T4 v2 榜单（Pydantic 转载 Epoch）", "https://pydantic.dev/models/benchmarks/frontiermath_t4/"), ("Epoch 官方 T4 v2 页", "https://epoch.ai/benchmarks/frontiermath-tier-4-v2")],
     "能力榜 R 副榜第 1（DeepMind）补充基准证据"),

    # ================= DeepSeek =================
    ("DeepSeek", "国内", "2024-02-05", CATS[5], "非开放问题（专用数学模型）", "开源模型权重（DeepSeek License）", "arXiv 论文（2402.03300）",
     "DeepSeekMath-7B：DeepSeek 早期开源数学专用模型（MATH 51.7%），奠定 Prover 系列底座",
     "DeepSeekMath 以 7B 规模开源数学语言模型在竞赛级 MATH 基准（无工具 CoT）取得 51.7%、GSM8K 88.2%，采用 GRPO（组相对策略优化）强化学习算法，并自动形式化 87 万道自然语言竞赛题构建初始命题对，为后续 DeepSeek-Prover 系列奠定数据与算法基础。",
     "属专用数学解题模型与训练算法创新（竞赛题库评测），不触及任何公开未证明的顶级猜想。",
     [("arXiv 2402.03300", "https://arxiv.org/abs/2402.03300")],
     "新补：DeepSeek 数学技术源头背景"),

    ("DeepSeek", "国内", "2025-04-30", CATS[0], "非开放问题（形式化工具评测）", "开源权重（7B / 671B）+ 证明数据 ZIP", "官方 GitHub README + 34 页技术报告（arXiv）",
     "DeepSeek-Prover-V2 开源发布：671B 递归定理分解 Lean 4 证明器，miniF2F 通过率 88.9%、PutnamBench 49/658",
     "2025-04-30 开源 DeepSeek-Prover-V2（7B 与 671B 两个尺寸）：用 DeepSeek-V3 作「分解专家」把复杂定理拆为子目标，再用 7B 模型递归求解并整合为完整 Lean 4 证明（强化学习提供二值正确奖励）。官方 README：671B 在 MiniF2F-test 达 88.9% pass ratio、PutnamBench 解出 49/658；miniF2F 证明解以 ZIP 公开下载（技术报告另报 pass@32 82.4%，属不同采样设置）。同步发布 ProverBench（325 题，含 15 道近年 AIME 数论/代数题的形式化版本）及 Hugging Face 数据集。",
     "形式化定理证明「工具/模型」的能力评测：衡量对已有答案定理的证明生成能力，不等于宣称解决了某个未解顶级数学问题；开源工程价值高，单独标记记录。",
     [("官方 GitHub", "https://github.com/deepseek-ai/DeepSeek-Prover-V2"), ("ProverBench 数据集", "https://huggingface.co/datasets/deepseek-ai/DeepSeek-ProverBench"), ("技术报告解读", "https://mp.weixin.qq.com/s?__biz=MzA3NTIyODUzNA==&idx=1&mid=2649771992&sn=39ce59d27b16c80548da0392b6344a62")],
     "新补：DeepSeek 核心数学开源资产（此前主库漏记）"),

    ("DeepSeek", "国内", "2026-10-19", CATS[2], "非开放问题（研究级测试集）", "V4 系列开源权重（部分 Flash 版）", "Epoch AI 官方独立运行评测（有日志）",
     "DeepSeek V4 系列 FrontierMath Tier 4 官方评测：V4.1 Flash（1017）达 46.3%（低成本档），V4 Pro（0813）26.8%",
     "Epoch AI 官方 FrontierMath Tier 4 v2 评测：DeepSeek V4.1 Flash 1017（max）46.3%（2026-10-19，标准误 ±7.9，每百万混合 token 约 $0.26，性价比显著）；DeepSeek V4.1 Flash 26.8%（10-08）、V4 Pro 0813 26.8%（08-19）、V4 Flash 0731 24.4%（08-02）；早期 V4 Pro 0423 在 6-17 设置下仅 2.4%。另据多方核实，DeepSeek 从未单独发布 R2，推理能力并入 V3.1/V3.2 → V4 的「思考模式」（2026-04-24 V4 预览版 MIT 开源，Pro 1.6T-A49B）。",
     "研究级基准测试成绩（非开放问题）；V4 Pro 不同评测日期/设置差异极大（2.4% → 26.8%），须连同评测设置与标准误一起看。",
     [("FrontierMath T4 v2 榜单", "https://pydantic.dev/models/benchmarks/frontiermath_t4/"), ("DeepSeek V4 / R2 状态核实报告（GitHub）", "https://github.com/xbtlin/ai-berkshire/blob/3c235f27a3aa2c4b4afa77587130157a333fc74e/reports/%E4%B8%AD%E5%9B%BD%E5%A4%A7%E6%A8%A1%E5%9E%8B%E5%85%AD%E5%BC%BA%E6%A8%AA%E5%90%91%E7%A0%94%E7%A9%B6-20260721/03-DeepSeek.md")],
     "新补：澄清「R2 传闻」与 DeepSeek 研究级基准位置"),

    ("DeepSeek", "国内", "2026-02-04", CATS[1], "非开放问题（竞赛成绩）", "模型权重闭源/按版本开源", "第三方技术报告中的官方对比表（ERNIE 5.0 报告转载 DS 官方数）",
     "DeepSeek V3.2-Thinking 竞赛基准对照：AIME 2025 93.10%、HMMT 2025 86.67%（百度报告横向表）",
     "百度 ERNIE 5.0 技术报告 Table 2 横向引用 DeepSeek-V3.2-Thinking 官方成绩：AIME 2025 93.10%、HMMT 2025 86.67%、GPQA-Diamond 82.40%，高于同表 Gemini 2.5-Pro（AIME 88.00%）并接近 GPT-5 High（AIME 94.60%）。",
     "AIME / HMMT 属竞赛题库评测，按手册剔除；非独立 Epoch 重跑，系论文间横向引用。",
     [("ERNIE 5.0 技术报告 Table 2", "https://arxiv.org/html/2602.04705v1")],
     "新补：DeepSeek 通用旗舰竞赛成绩交叉核对"),

    # ================= Moonshot AI（Kimi） =================
    ("Moonshot AI（Kimi）", "国内", "2025-01-22", CATS[1], "非开放问题（竞赛成绩）", "闭源（论文公开）", "arXiv 官方技术报告（2501.12599）",
     "Kimi k1.5 强化学习推理模型：AIME 77.5、MATH-500 96.2，官方称对标 OpenAI o1",
     "Moonshot AI《Kimi k1.5: Scaling Reinforcement Learning with LLMs》（2025-01-22）提出不依赖 MCTS、价值函数与过程奖励模型的简洁 RL 框架，通过长上下文扩展与策略优化提升推理：官方摘要报告 AIME 77.5、MATH-500 96.2、Codeforces 第 94 百分位、MathVista 74.9。",
     "竞赛与标准数学测试集成绩（有标准答案），按手册剔除；未触及开放未解问题。",
     [("arXiv 2501.12599", "https://arxiv.org/abs/2501.12599")],
     "新补：Kimi 早期推理模型基线"),

    ("Moonshot AI（Kimi）", "国内", "2025-04-15", CATS[0], "非开放问题（形式化工具评测）", "开源 1.5B 与 7B 蒸馏权重（MIT/模型协议）+ 代码", "arXiv 论文（2504.11354）+ GitHub 开源",
     "Kimi × Numina 联合开源 Kimina-Prover Preview：Lean 4 形式证明 miniF2F pass@8192 达 80.7%",
     "由 Moonshot AI 与 Numina 团队联合开发的大型形式推理模型（基于 Qwen2.5-72B 强化学习），提出「形式推理模式」（formal reasoning pattern），让模型像人类数学家一样在 Lean 4 中迭代构造与修改证明而不依赖外部 prover 反馈。官方论文：miniF2F 在 pass@8192 下达 80.7% 创当时 SOTA（中科院 2025-11 报告亦引述超 80%），首次显著展示神经定理证明器的模型规模扩展性。开源 1.5B、7B 蒸馏权重与仓库 `MoonshotAI/Kimina-Prover-Preview`。",
     "形式化定理证明工具的基准评测（miniF2F 为已知定理证明题集），非对未解数学猜想的突破；属于非常重要的国产 Lean 开源工具资产。",
     [("arXiv 2504.11354", "https://arxiv.org/abs/2504.11354"), ("官方 GitHub 仓库", "https://github.com/MoonshotAI/Kimina-Prover-Preview"), ("中科院研讨会报告摘要", "http://www.ncmis.cas.cn/jlhz/xlxshy/202511/t20251125_8016568.html")],
     "新补：Kimi 数学开源核心资产（此前主库漏记）"),

    ("Moonshot AI（Kimi）", "国内", "2026-11-06", CATS[2], "非开放问题（研究级测试集）", "K2 系列部分开放权重 / K3 系列按版本（以官方为准）", "Epoch AI 官方独立运行评测（有日志）",
     "Kimi K3.1 Pro 在 FrontierMath Tier 4 官方评测达 65.9%，为国产模型在该榜单最高分之一",
     "Epoch AI 官方 FrontierMath Tier 4 v2 评测：Kimi K3.1 Pro（max）65.9%（2026-11-06，标准误 ±7.5，仅次于 Google/OpenAI/Anthropic/Meta Muse 头部档）；Kimi K3（max）39.0%（07-17，有公开评测日志）、Kimi K2.6 25.6%（06-10）、Kimi K2.7 Code 12.2%。",
     "研究级基准测试成绩（43 道有答案的研究级题），按手册 3.1 剔除；反映研究级数学解题上限的参考维度，而非未解问题突破。",
     [("FrontierMath T4 v2 榜单", "https://pydantic.dev/models/benchmarks/frontiermath_t4/")],
     "新补：Kimi 2026 旗舰研究级基准位置"),

    ("Moonshot AI（Kimi）", "国内", "2025-01-01", CATS[3], "R 级开放问题（被人类否定）", "Lean 代码随争议记录", "社区/专家否定（已在主库 R 副榜 T0）",
     "【交叉引用 · 已在副榜】Kimi 对 Erdős #263 的 Lean 证明尝试被人类否定（R 级 T0）",
     "原库能力榜研究级副榜已记录：Kimi 月之暗面「Erdős #263 Lean 证明」被人类否定（tier T0，不计入主榜）。本条在本次「全公司补漏」中显式交叉引用，防止只看新表误以为 Kimi 从未尝试过开放数学问题。",
     "属研究级 Erdős 题而非千禧年/世纪专名 H 级，且已被否定（T0）；按规则只进副榜且分数为 0，不在主榜体现。",
     [("见本地 data/scorecard-2026-12-23.json r_board", "https://github.com/kuaitoukuai/ai-math-breakthroughs-2026/blob/main/data/scorecard-2026-12-23.json")],
     "已在能力榜 R 副榜（T0）"),

    # ================= 智谱 AI（GLM） =================
    ("智谱 AI（GLM）", "国内", "2023-09-15", CATS[5], "非开放问题（专用算术模型）", "开源代码与模型（THUDM/MathGLM）", "论文 arXiv:2309.03241（清华 TAL 智谱联合）",
     "MathGLM：清华、好未来与智谱联合提出的高精度算术运算语言模型（20 亿参数近 100% 多位算术）",
     "MathGLM 采用纯自回归 Transformer 在合成算术数据上从头训练，在充足数据下 20 亿参数即可高准确率完成多位加减乘除与混合算术运算，论文称避免数据泄露且大幅超越当时的 GPT-4/ChatGPT 算术表现，开源代码仓库 `THUDM/MathGLM`。",
     "算术计算能力研究（数学运算基本功），不是高等数学证明或开放问题突破。",
     [("论文 PDF", "https://arxiv.org/pdf/2309.03241v2.pdf"), ("GitHub THUDM/MathGLM", "https://github.com/THUDM/MathGLM"), ("智东西报道", "https://m.zhidx.com/news/39651.html")],
     "新补：智谱早期专用数学模型背景"),

    ("智谱 AI（GLM）", "国内", "2024-04-04", CATS[5], "非开放问题（数学训练方法）", "论文公开（实验基于 ChatGLM3-32B）", "arXiv 论文（2404.02893）",
     "ChatGLM-Math：智谱提出 Self-Critique 自批评训练流水线与 Math-Critique 反馈模型",
     "针对「提升数学同时不损伤通用语言能力」的难题，智谱团队提出 Self-Critique 反馈学习流水线，自训 Math-Critique 模型提供数学解题反馈信号，并发布 MathUserEval 应用型数学评测基准；基于 ChatGLM3-32B 实验提升数学问题求解。",
     "数学对齐/训练方法研究，评测对象为竞赛与应用题基准，不涉及未解数学问题。",
     [("arXiv 论文 HTML", "https://ar5iv.labs.arxiv.org/html/2404.02893")],
     "新补：智谱数学训练方法资产"),

    ("智谱 AI（GLM）", "国内", "2026-12-03", CATS[2], "非开放问题（研究级测试集）", "GLM 系列部分开放权重", "Epoch AI 官方独立运行评测（有日志）",
     "GLM 5.4 在 FrontierMath Tier 4 官方评测达 41.5%（12-03）；GLM 5.2 / 5.3 为 29.3%",
     "Epoch AI 官方 FrontierMath Tier 4 v2 评测：GLM 5.4（max）41.5%（2026-12-03，标准误 ±7.8）；GLM 5.3（max）29.3%（08-25）、GLM 5.2（max）29.3%（06-19，有评测日志）、GLM 5.3 Flash 17.1%。另有第三方 Vals AI 经 OpenRouter 汇总的 AIME 分数：GLM 5 AIME 91.7%、GLM 4.6 AIME 92.7%（第三方口径，非 Epoch 官方运行）。",
     "研究级基准测试成绩（FrontierMath）及竞赛成绩（AIME 第三方榜单）均按手册剔除；不作为顶级未解问题证明。",
     [("FrontierMath T4 v2 榜单", "https://pydantic.dev/models/benchmarks/frontiermath_t4/"), ("OpenRouter GLM 5 vs 4.6（Vals AI 数据）", "https://openrouter.ai/compare/z-ai/glm-5/z-ai/glm-4.6")],
     "新补：智谱 2026 旗舰研究级基准位置"),

    ("智谱 AI（GLM）", "国内", "2026-12-01", CATS[3], "R 级开放问题（待核实）", "个人署名发布", "已在能力榜 R 副榜 T1 标注「待核实」",
     "【交叉引用 · 已在副榜】智谱 GLM-5.4 拆解黎曼证明、条件性 Vandiver 结果（个人署名，待核实）",
     "原库能力榜 R 副榜已列：「智谱 GLM-5.4：拆解黎曼证明、条件性 Vandiver 结果 —— 待核实（个人署名）」（tier T1，count 1，副榜不加分入主榜）。本条在全公司补漏表中交叉引用，标明主体为个人署名而非智谱公司官方宣称。",
     "主体为个人署名、非公司官方宣称，且为待核实的条件性/拆解性结果；按副榜规则记录，未达公司主口径。",
     [("见本地 data/scorecard-2026-12-23.json r_board", "https://github.com/kuaitoukuai/ai-math-breakthroughs-2026/blob/main/data/scorecard-2026-12-23.json")],
     "已在能力榜 R 副榜（T1 待核实）"),

    # ================= 阿里通义（Qwen） =================
    ("阿里通义（Qwen）", "国内", "2024-09-17", CATS[5], "非开放问题（专用数学模型）", "开源权重（1.5B / 7B / 72B 及 RM-72B）", "官方 GitHub + 官方博客发布",
     "Qwen2.5-Math 开源系列发布：1.5B/7B/72B 数学模型 + 72B 奖励模型，支持 CoT/TIR 中英文解题",
     "阿里 Qwen 团队继 Qwen2-Math 后开源 Qwen2.5-Math 全尺寸系列（Base 与 Instruct 各含 1.5B/7B/72B）及数学奖励模型 Qwen2.5-Math-RM-72B；支持思维链（CoT）与工具集成推理（TIR，Python 代码辅助计算），面向中英文数学问题求解。第三方整理基准（arXiv:2509.21882）显示 Qwen2.5-Math-7B 在 MATH-500 约 58%（限尾补全设置）、AIME 2024 约 16.7%，反映小模型竞赛题上限。",
     "专用数学解题开源模型与竞赛题库评测，非开放未解数学问题突破；开源生态影响力大，记录防漏。",
     [("官方 GitHub Qwen2.5-Math", "https://github.com/QwenLM/Qwen2.5-Math"), ("官方博客", "https://qwenlm.github.io/blog/qwen2.5-math/")],
     "新补：Qwen 数学专用开源系列（原库仅有一条 BermudaScope 待核实 R 级）"),

    ("阿里通义（Qwen）", "国内", "2026-11-20", CATS[2], "非开放问题（研究级测试集）", "闭源 API（Qwen4 Max）", "Epoch AI 官方独立运行评测",
     "Qwen4 Max 在 FrontierMath Tier 4 官方评测达 53.7%（11-20），Qwen3.8 Max 达 46.3%",
     "Epoch AI 官方 FrontierMath Tier 4 v2 评测：Qwen4 Max（xhigh）53.7%（2026-11-20，标准误 ±7.9，超过 DeepSeek V4.1 Flash 46.3% 与 GLM 5.4 41.5%）；Qwen3.8 Max 0902 46.3%（08-04，有评测日志）、Qwen3.7 Max 34.1%（06-13）。",
     "研究级基准测试成绩（有标准答案），按手册 3.1 剔除。",
     [("FrontierMath T4 v2 榜单", "https://pydantic.dev/models/benchmarks/frontiermath_t4/")],
     "新补：Qwen 2026 研究级数学能力标杆"),

    # ================= xAI（Grok） =================
    ("xAI（Grok）", "国外", "2026-08-14", CATS[2], "非开放问题（研究级测试集）", "闭源", "Epoch AI 官方独立运行评测（有日志）",
     "Grok 系列 FrontierMath Tier 4 官方评测：Grok 4.6（xhigh）31.7%，其余 4.20/4.5/4.7 在 17–24%",
     "Epoch AI 官方 FrontierMath Tier 4 v2 评测：Grok 4.6（xhigh）31.7%（2026-08-14，标准误 ±7.4，有公开评测日志）；Grok 4.5（high）24.4%（07-09）；Grok 4.20 17.1%（07-13，有日志）、Grok 4.7（xhigh）17.1%（09-22）、Grok 4.3（high）14.6%。",
     "研究级基准测试成绩（非开放问题宣称），按手册剔除；同时显示 Grok 不同版本在研究级数学题上波动较大。",
     [("FrontierMath T4 v2 榜单", "https://pydantic.dev/models/benchmarks/frontiermath_t4/")],
     "R 副榜 xAI 行补充基准证据"),

    ("xAI（Grok）", "国外", "2026-01-01", CATS[3], "R 级开放问题（非主口径）", "见原调研报告", "已在能力榜 R 副榜 T2 记录",
     "【交叉引用 · 已在副榜】xAI 两条研究级旁证：Poisson 半群超压缩在 S⁴ 失效、双素数猜想渐近密度上界",
     "原库能力榜 R 副榜已列：xAI count=2、tier=T2（Poisson 半群超压缩在 S⁴ 失效 T3；双素数猜想渐近密度上界 T1，来源「原调研报告」）。全公司补漏表交叉引用，避免以为 xAI 只有跑分。",
     "属 R 级研究级旁证而非千禧年/世纪专名 H 级，按副榜规则记录，不并入主榜。",
     [("见本地 data/scorecard-2026-12-23.json r_board", "https://github.com/kuaitoukuai/ai-math-breakthroughs-2026/blob/main/data/scorecard-2026-12-23.json")],
     "已在能力榜 R 副榜"),

    # ================= 字节跳动 Seed =================
    ("字节跳动 Seed", "国内", "2025-12-24", CATS[0], "非开放问题（形式化工具 + 竞赛评测）", "Lean 证明代码开源（GitHub）+ 技术报告公开", "官方博客 + arXiv 2512.17260",
     "字节 Seed Prover 1.5 发布：16.5h 内 Lean 可编译解出 IMO 2025 前 5 题（折合金牌线），PutnamBench 形式化解达 88%",
     "字节跳动 Seed 官方博客（2025-12-24）发布新一代形式数学推理模型 Seed Prover 1.5（大规模 Agentic RL 训练）：16.5 小时内对 IMO 2025 前 5 题生成完整可编译验证的 Lean 代码，换算 35/42 达金牌线；9 小时内对 Putnam 2025 12 道题中的 11 道生成可编译 Lean 证明；历史完整 Putnam 评估集解决 88%、硕士难度 Fate-H 解决 80%、博士难度 Fate-X 解决 33%（刷新形式数学推理模型 SOTA）。公开 Lean 证明压缩包 `ByteDance-Seed/Seed-Prover` 与技术报告，宣布后续开放 API。",
     "解决对象均为 IMO / Putnam / Fate 已知定理与竞赛题（形式化证明工具评测），非公开未解猜想；按手册 3.1 竞赛题剔除，作为顶级形式化工具资产完整标记记录。",
     [("官方博客（中文）", "https://seed.bytedance.com/zh/blog/seed-prover-1-5-%E5%85%A8%E6%96%B0-agentic-%E6%9E%B6%E6%9E%84-%E6%9B%B4%E5%BC%BA%E6%95%B0%E5%AD%A6%E6%8E%A8%E7%90%86%E8%A1%A8%E7%8E%B0"), ("arXiv 2512.17260", "https://arxiv.org/abs/2512.17260"), ("官方 GitHub", "https://github.com/ByteDance-Seed/Seed-Prover")],
     "能力榜 R 副榜「字节 Seed」行扩展说明"),

    ("字节跳动 Seed", "国内", "2026-12-01", CATS[4], "非开放问题（已证定理形式化 F 级）", "Lean 代码生成工具链（Seed-Prover）", "已在能力榜 R 副榜以 F 级注明「不计分」",
     "【交叉引用 · 已在副榜】字节 Seed 完成三维粘性挂谷猜想约 180 万行 Lean 形式化（90% 由 Seed-Prover 生成）",
     "原库能力榜 R 副榜末行已记录：「三维粘性挂谷猜想 Lean 形式化（约 180 万行，90% 由 Seed-Prover 生成）—— 属 F 级（已证定理形式化），不计分」。补漏表交叉引用，解释 Seed 虽有百万行级数学工程却不在主榜拿分的原因。",
     "挂谷猜想相关三维结果属已由人类证明的定理（Wang–Zahl 等路线），用 Lean 形式化属 F 级验收工作而非首次证明开放问题，按手册 3.1 剔除。",
     [("见本地 data/scorecard-2026-12-23.json r_board", "https://github.com/kuaitoukuai/ai-math-breakthroughs-2026/blob/main/data/scorecard-2026-12-23.json")],
     "已在能力榜 R 副榜（F 级不计分）"),

    # ================= Mistral AI =================
    ("Mistral AI", "国外", "2026-03-16", CATS[0], "非开放问题（形式化工程工具）", "开源权重（Apache 2.0，120B-A6B）+ 免费 API", "官方发布 + 多家技术媒体报道",
     "Mistral 发布 Leanstral：首个面向 Lean 4 形式化证明工程的开源代码智能体",
     "2026-03-16 Mistral AI 发布 Leanstral（120B 总参、6B 激活 MoE），Apache 2.0 开源权重并提供免费 API 端点；面向真实形式化代码仓库进行训练，在 Lean 4 环境中执行文件级证明编辑、搜索与修复，目标是用形式化验证替代部分人工代码审查。",
     "形式化代码与证明工程工具（产品发布），非具体未解数学定理的突破宣称。",
     [("Mistral 官方博客", "https://mistral.ai/news/leanstral"), ("Gigazine 报道", "https://gigazine.net/gsc_news/en/20260317-leanstral-mistral")],
     "新补：Mistral 数学形式化旗舰项目"),

    ("Mistral AI", "国外", "2026-07-06", CATS[0], "非开放问题（竞赛形式化 + 代码验证）", "开源权重（Apache 2.0，119B-A6B）+ FLTEval 开源", "官方博客（RSS 原文核实）+ 多家媒体报道",
     "Mistral Leanstral 1.5 开源：miniF2F 100%，PutnamBench 解出 587/672，并证明 AVL 树复杂度、挖出 5 个代码隐藏缺陷",
     "2026-07 上旬 Mistral 发布 Leanstral 1.5（119B-A6B，Apache 2.0）：官方 RSS 与多家报道显示，miniF2F 达 100%；PutnamBench（672 题）随单题 token 预算从 50k 提升至 4M，解出数从 44 增至 244（200k）→ 493（1M）→ 587（4M，pass@8 口径）；同步开源形式语言定理评测 `mistralai/FLTEval`（pass@1 从 21.9 提升至 28.9）。工程侧证明 AVL 树插入/删除时间复杂度（单次运行超 270 万 token、跨 22 次上下文压缩），并在自动测试中找出开源库 5 个未报告缺陷。",
     "成绩主体为 Putnam 竞赛题形式化与代码复杂度证明，属竞赛口径与软件验证工具能力，非开放数学猜想突破。",
     [("官方 RSS 源（含原始段落）", "https://raw.githubusercontent.com/0xSMW/rss-feeds/main/feeds/feed_mistral_news.xml"), ("Heise 英文报道", "https://www.heise.de/en/news/Leanstral-1-5-Mistral-s-AI-model-for-formal-proofs-is-open-source-11355532.html"), ("品玩报道", "https://www.pingwest.com/w/315285")],
     "新补：Mistral 2026 形式化工具进展"),

    ("Mistral AI", "国外", "2026-10-12", CATS[2], "非开放问题（研究级测试集）", "闭源 API", "Epoch AI 官方独立运行评测",
     "Mistral Large 4 在 FrontierMath Tier 4 官方评测为 26.8%（10-12）",
     "Epoch AI 官方 FrontierMath Tier 4 v2 评测：Mistral Large 4（high）26.8%（2026-10-12，标准误 ±7.0）。显示 Mistral 的强项在垂直形式化工具（Leanstral）而非通用大模型攻克研究级数学题。",
     "研究级基准测试成绩，按手册 3.1 剔除。",
     [("FrontierMath T4 v2 榜单", "https://pydantic.dev/models/benchmarks/frontiermath_t4/")],
     "新补：Mistral 通用旗舰基准位置"),

    # ================= Meta =================
    ("Meta", "国外", "2025-04-05", CATS[1], "非开放问题（竞赛/数学测试集）", "Llama 开放权重（社区许可）", "第三方评测汇总（BenchGecko）",
     "Llama 4 Maverick 数学基准：MATH Level 5 为 73.0%，早期 FrontierMath（2025-02）仅 1.2%",
     "第三方汇总平台 BenchGecko 收录 Meta Llama 4 Maverick（2025-04 发布）：MATH Level 5 73.0%，OTIS Mock AIME 20.5%，早期版 FrontierMath（2025-02-28 Private）1.2%。注意该站 FrontierMath 早期测试配置与 Epoch 2026 年 T4 v2（43 题、100 万 token、Python 工具）口径完全不同，不能直接横比。",
     "竞赛/标准测试集成绩，按手册剔除；且为第三方低预算配置评测，不能代表 Meta 后续模型真实上限。",
     [("BenchGecko Llama 4 Maverick 页", "https://benchgecko.ai/model/llama-4-maverick")],
     "新补：Meta 开放模型数学基线"),

    ("Meta", "国外", "2026-10-12", CATS[2], "非开放问题（研究级测试集）", "按 Meta Muse 发布版本（部分可下载）", "Epoch AI 官方独立运行评测",
     "Meta 2026 年转向 Muse 模型线：Muse Wonder 在 FrontierMath Tier 4 官方评测达 70.7%，高于多数国产旗舰",
     "截至 2026-12-22 多家核实 Meta 尚未官方发布「Llama 5」，2026 年推出 Muse 系列模型。Epoch AI 官方 FrontierMath Tier 4 v2：Muse Wonder（max）70.7%（2026-10-12，标准误 ±7.2）、Muse Spark 1.3（max）46.3%（09-18）、Muse Ember（max）43.9%（11-30）。说明 Meta 在通用数学推理研究级基准上实力不俗，只是 Llama 命名线之外的品牌切换容易让观察者漏查。",
     "研究级基准测试成绩，按手册剔除；Meta 2026 年未宣称千禧年或专名开放猜想突破。",
     [("FrontierMath T4 v2 榜单", "https://pydantic.dev/models/benchmarks/frontiermath_t4/"), ("Llama 5 未发布状态核查", "https://aiprimetech.io/ru/blog/llama-5-release-date-benchmarks-pricing/")],
     "新补：解释 Meta 为何「看似没有数学新闻」"),

    # ================= 百度（ERNIE） =================
    ("百度（ERNIE）", "国内", "2026-02-04", CATS[1], "非开放问题（竞赛成绩）", "闭源（API）", "官方技术报告 arXiv:2602.04705（自评）",
     "百度 ERNIE 5.0 技术报告：官方自评 AIME 2025 为 89.06%、HMMT 2025 为 79.58%",
     "解析 arXiv HTML Table 2 精确列确认：ERNIE 5.0 列 AIME 2025 = 89.06%、HMMT 2025 = 79.58%、GPQA-Diamond = 86.36%；对比同表 DeepSeek V3.2-Thinking（AIME 93.10% / HMMT 86.67%）、GPT-5 High（94.60% / 93.30%）、Gemini 3-Pro（95.00% / 93.33%）均偏低。报告正文亦承认 Gemini 3-Pro 在 AIME/HMMT 等难题基准领先。",
     "竞赛题库成绩且为厂商自评（未独立复跑），按手册剔除；未发现百度官方宣称开放数学猜想突破。",
     [("arXiv HTML 原文 Table 2", "https://arxiv.org/html/2602.04705v1")],
     "新补：百度文心数学水平一手数字（已精确核对列位）"),

    # ================= MiniMax =================
    ("MiniMax", "国内", "2025-06-16", CATS[1], "非开放问题（竞赛成绩）", "开源模型权重（MiniMax-M1）", "官方 GitHub README + 第三方核对",
     "MiniMax-M1 开源混合注意力推理模型：官方 README 报告 AIME 2025 为 76.9%、AIME 2024 为 86.0%",
     "MiniMax 于 2025-06-16 发布开源大规模混合注意力（Lightning Attention）长上下文推理模型 MiniMax-M1（80K 思考预算）：官方仓库 README 数学项 AIME 2025 = 76.9%、AIME 2024 = 86.0%（同表对比其他模型分别为 74.6–92.0 区间）。第三方 frontierlog.ai 核对确认 M1 的 76.9% 与官方公布一致。",
     "竞赛题库成绩（官方自评），按手册剔除；无开放数学问题突破宣称。",
     [("官方 GitHub README", "https://raw.githubusercontent.com/MiniMax-AI/MiniMax-M1/main/README.md"), ("frontierlog.ai 核对记录", "https://frontierlog.ai/benchmark/aime-2025")],
     "新补：MiniMax 开源推理模型数学成绩"),

    ("MiniMax", "国内", "2025-10-27", CATS[1], "非开放问题（竞赛成绩）", "按官方版本许可", "厂商报告 + 第三方汇总核对",
     "MiniMax-M2（2025-10 发布推理模型）AIME 2025 报告成绩为 78.0%",
     "MiniMax 招股书文件确认 M1（2025-06）与 M2（2025-10）均为推理模型迭代；frontierlog.ai AIME 2025 榜单记录 MiniMax M2（27 Oct 2025）成绩为 78.0%（引自 MiniMax M2.1 技术文档横向表，内部运行方法参照 Artificial Analysis，标注未由独立方复现）。",
     "竞赛成绩、内部测试口径未独立复现，按手册剔除。",
     [("frontierlog.ai AIME 2025 榜单", "https://frontierlog.ai/benchmark/aime-2025"), ("港交所披露文件（模型矩阵）", "https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0109/sehk25122100270.pdf")],
     "新补：MiniMax M2 数学成绩"),

    # ================= 阶跃星辰 StepFun =================
    ("阶跃星辰 StepFun", "国内", "2025-07-31", CATS[1], "非开放问题（竞赛成绩）", "开源权重（321B-A38B）", "官方研究博客 + 官方 Hugging Face 模型卡",
     "阶跃星辰 Step 3 开源原生多模态推理模型：官方报告 AIME 2025 等竞赛榜单达开源 SOTA",
     "Step 3 于 2025 WAIC 前夕发布、2025-07-31 开源：MoE 架构 321B 总参 / 38B 激活，采用 MFA 与 AFD 推理架构协同设计；官方研究页报告 MathVision、AIME 2025、HMMT 2025、CNMO24 等竞赛/数学基准成绩（官方微信摘要显示同环境对比下 AIME 2025 69.8 等数值，详细分项见官方模型卡）。",
     "竞赛成绩与多模态推理评测，按手册剔除；无开放数学问题突破宣称。",
     [("Step 3 官方研究页", "https://chat.stepfun.com/research/zh/step3"), ("arXiv 2507.19427", "https://arxiv.org/abs/2507.19427")],
     "新补：阶跃星辰数学推理基线"),

    ("阶跃星辰 StepFun", "国内", "2026-02-11", CATS[1], "非开放问题（竞赛成绩）", "开源权重（196B-A11B）", "arXiv 技术报告（2602.10604）+ 官方产品页",
     "阶跃星辰 Step 3.5 Flash：196B 激活 11B 的高效开源模型，竞赛数学（AIME/HMMT/IMO-AnswerBench）为宣传重点",
     "Step 3.5 Flash（2026-02-11 论文）：稀疏 MoE 196B 参数、每 token 激活 11B，采用交错 3:1 滑窗/全注意力与 MTP-3 多 token 预测；官方在 AIME 2025、HMMT 2025（Feb/Nov）、IMO-AnswerBench 等竞赛数学评测对标并超过更大参数开源模型（官方图表列示随并行思维开关不同，AIME 2025 有 95+ 至接近满分档位）。",
     "竞赛题库成绩且数值高度依赖并行思维/推理预算设置，按手册剔除。",
     [("arXiv 摘要 2602.10604", "https://arxiv.org/abs/2602.10604"), ("官方产品页", "https://www.stepfun.com/step-3.5-flash")],
     "新补：阶跃星辰 2026 主力推理模型"),

    # ================= 华为盘古 =================
    ("华为盘古", "国内", "2025-10-15", CATS[6], "非开放问题（通用推理模型）", "开源权重（GitCode openPangu）", "华为官方开源公告 + 媒体报道",
     "华为 openPangu-Ultra-MoE-718B-V1.1 开源：昇腾 NPU 训练，SuperCLUE 开源总榜第三、数学推理维度表现受关注",
     "华为盘古 Ultra-MoE-718B-V1.1（总参 718B、激活 39B）于 2025-10-15 在 GitCode 开源权重与技术细节，支持快慢思考切换；报道引用当年 9 月 SuperCLUE 榜单居开源模型第三，在数学推理、科学推理、代码等六大维度表现受关注（属中文通用评测榜单维度，非开放数学问题）。",
     "通用推理模型的数学子维度评测（非专门数学突破），按口径标记为「泛数理推理」，不计入主榜。",
     [("开源报道（含官方信息）", "http://mp.weixin.qq.com/s?__biz=Mzg3MzU4NjUzMg==&mid=2247521174&idx=1&sn=0c308f71cb582720f525fdee22d609fc"), ("华为云盘古用户指南", "https://support.huaweicloud.com/usermanual-pangulm/%E7%94%A8%E6%88%B7%E6%8C%87%E5%8D%97-pdf.pdf")],
     "新补：华为盘古数学相关公开动态"),

    # ================= 科大讯飞（星火） =================
    ("科大讯飞（星火）", "国内", "2025-04-21", CATS[1], "非开放问题（数学竞赛测试集）", "闭源（API）", "官方公众号升级公告（自评）",
     "讯飞星火 X1 升级：官方报告 MATH-500 97.7%、AIME 2025 73.3%、AIME 2024 76.7%（70B 全国产算力）",
     "科大讯飞官方发布星火 X1（Spark-X1-0420，70B Dense）升级，称其为当时唯一基于全国产算力训练的深度推理模型，对标 OpenAI o1 与 DeepSeek R1：官方表格公开测试集 MATH-500 97.7%（o1 96.4%、R1 97.3%）、AIME-2024 76.7%、AIME-2025 73.3%（低于 o1 79.5% 与 R1 70.0% 互有胜负），自建「数学能力」测试 92.1%。",
     "竞赛与标准数学测试集成绩（部分自建测试集），厂商自评，按手册剔除。",
     [("官方升级公告转载（微信原文）", "http://mp.weixin.qq.com/s?__biz=MzA4NjM4ODQzNQ==&mid=2651658442&idx=1&sn=bf097b132322041ba8d7dd4efc877415")],
     "新补：星火 X1 数学官方数字（原库未收）"),

    # ================= 商汤科技 =================
    ("商汤科技", "国内", "2025-04-10", CATS[6], "非开放问题（泛数理推理）", "闭源（API/行业方案）", "上海证券报报道（发布会信息）",
     "商汤发布日日新 SenseNova V6：主打 64K 长思维链与「数理分析」多模态深度推理",
     "2025-04-10 商汤发布 SenseNova V6 系列（V6 Pro 620B MoE、V6 Turbo 等），通过多模态长思维链训练与强化学习支持数理分析、复杂逻辑推导与视频深度推理，衍生 V6 Reasoner Pro 推理版本。报道未给出可核验的开放数学问题成果或 Lean 形式化突破。",
     "仅通用数理推理能力宣传，未涉及具体未解数学问题或数学定理产出，归入「泛数理推理」层标记。",
     [("上海证券报报道（搜狐转载）", "https://www.sohu.com/a/882362106_120988576")],
     "新补：商汤数学相关动态（明确标非突破）"),

    # ================= 面壁智能 OpenBMB =================
    ("面壁智能 OpenBMB", "国内", "2026-12-04", CATS[1], "非开放问题（竞赛题）", "端侧模型（MiniCPM 系列开源生态）", "科技日报报道（国家科技信息中心官网发布）",
     "面壁智能 MiniCPM5-15B-A2.5B：端侧 15B-A2.5B 模型获 2026 CMO 官方金牌认定（123/126）与 IMO 金牌线",
     "据 2026-12-04 科技日报（ncsti.gov.cn 发布）：面壁智能 MiniCPM5-15B-A2.5B（MoE 总参 15B、推理激活仅 2.5B）在 2026 年全国高中数学联赛/CMO 决赛 AI 测试中获 123/126 分、官方金牌认定（仅次于唯一满分人类选手）；此前在 IMO 2026 测试中突破金牌线，成为首个 IMO、CMO 双金牌水准的端侧模型。训练采用 JustRL-II 强化学习，推理采用「生成—验证—优化」闭环无人工干预完成证明题。",
     "典型竞赛数学成绩：CMO/IMO 全部为已知答案竞赛题，手册 3.1 明确剔除。但它是 2026 年 12 月最新、参数极小的端侧数学里程碑，缺漏不可接受，故重点收录并明确标记。",
     [("科技日报 / 国家科技信息中心报道", "https://www.ncsti.gov.cn/kjdt/xwjj/202612/t20261204_267553.html")],
     "新补：12-04 国产端侧奥数里程碑（防漏重点）"),

    # ================= Amazon =================
    ("Amazon", "国外", "2026-12-02", CATS[2], "非开放问题（研究级测试集）", "闭源（API）", "Epoch AI 官方独立运行评测",
     "亚马逊 Ergo 模型入局研究级数学基准：FrontierMath Tier 4 官方评测 51.2%（12-02）",
     "Epoch AI 官方 FrontierMath Tier 4 v2 榜单显示 Amazon Ergo 1.0 于 2026-12-02 评测得 51.2%（标准误 ±7.9），介于 Qwen4 Max（53.7%）与 DeepSeek V4.1 Flash（46.3%）之间。说明除传统对话巨头外，云计算大厂也已推出在研究级数学题上具备 50%+ 水准的模型。",
     "研究级基准测试成绩（有标准答案），按手册 3.1 剔除；尚无未解数学问题官方突破宣称。",
     [("FrontierMath T4 v2 榜单", "https://pydantic.dev/models/benchmarks/frontiermath_t4/")],
     "新补：Amazon 研究级数学基准动态"),

    # ================= Harmonic =================
    ("Harmonic（Aristotle）", "国外", "2025-12-03", CATS[3], "R 级开放问题（非主口径 Erdős 清扫）", "闭源服务（部分成果代码公开）", "官方博客 + 数学社区广泛验证案例",
     "Harmonic Aristotle：主打 Lean 形式化数学引擎，解出并形式化验证多个开放 Erdős 问题；代码验证基准达 96.8%",
     "数学 AI 初创公司 Harmonic 官方博客（2025-12-03）称其 Aristotle 引擎已达 IMO 2025 金牌水平，并且 beta 版已用于解决并形式化验证多个悬置数十年的开放 Erdős 问题（其中与外部本科生合作的 Erdős 证明已在社区广泛讨论）。同文发布 Aristotle 在代码验证基准 Verina 上达 96.8% SOTA（属代码验证）。",
     "开放问题部分为 Erdős 题（手册将常规 Erdős 清扫与中小型 Erdős 归 R 级/旁证），且主库 #1 已记录「剑桥本科生 + GPT-5.2/Harmonic Aristotle 1 个 Erdős」旁证；Verina 96.8% 属代码验证基准非数学突破。",
     [("Harmonic 官方博客", "https://www.harmonic.fun/news/verina-benchmark/")],
     "与主库 #1（旁证）交叉关联"),

    # ================= Axiom Math =================
    ("Axiom Math", "国外", "2026-02-05", CATS[3], "开放新定理（非公认 H 级专名猜想，待大罗确认分级）", "论文公开（Lean 代码随论文）", "官方博客 + arXiv 预印本（2602.05090）",
     "Axiom Math 的 AxiomProver 自主证明并 Lean 形式化「Almost All Primes are Partially Regular」（溯源 350 年素数问题）",
     "AI 数学初创公司 Axiom Math 官方发布论文《Almost All Primes are Partially Regular》（arXiv:2602.05090）：声称证明一个与代数数论源头素数正则性相关的 350 年历史问题启发的新定理，主定理引擎由 AxiomProver 在 Lean 中自主证明并完成形式化。注意：Anthropic 12-23 黄金图书馆报告抽查的 6 个外部 AI 数学库中包括 AxiomMath（主库 #80：6 库整体约 1% critical/major 错误，各库 0.2%–1.6%）。",
     "属于「新研究定理」而非数学界公认的千禧年（M）或悬置数十年专名世纪猜想（H）；是否够格 H 级需大罗拍板，且未做本机 lake build，本轮暂不计入公司主榜分数。",
     [("Axiom Math 官方研究页", "https://axiommath.ai/research/primes-almost-surely-partially-regular/"), ("arXiv 2602.05090", "https://arxiv.org/abs/2602.05090")],
     "关联主库 #80（黄金图书馆 6 被抽查外部库之一）"),

    # ================= OpenAI / Anthropic（对照 · 非主口径补充） =================
    ("OpenAI（对照）", "国外", "2025-07-19", CATS[1], "非开放问题（竞赛题）", "闭源（实验模型未发布）", "OpenAI 研究员 Alexander Wei 公开宣布（自测）",
     "【对照 · 竞赛口径】OpenAI 实验性通用推理模型自测 IMO 2025 达 35/42 金牌水平（未经 IMO 组委会官方评分）",
     "2025-07-19 OpenAI 研究员 Alexander Wei 宣布其实验性通用推理 LLM（非专用形式化系统）在 IMO 2025 题目上按人类规则（2×4.5 小时、无工具无联网、写自然语言证明）得 35/42 金牌水平；Sam Altman 转发确认并说明该实验模型当时不对外发布。与 Google 获 IMO 官方认证不同，OpenAI 该成绩为内部评估（当时引发抢跑发布争议）。",
     "竞赛题成绩且未经 IMO 官方评分，按手册剔除；OpenAI 的 M/H 级突破已完整收录于主库与能力榜，本条仅作对照补全。",
     [("Simon Willison 转录原推", "https://simonwillison.net/2025/Jul/19/openai-gold-medal-math-olympiad/"), ("OpenAI First Proof 官方说明（回顾 IMO 35/42）", "https://openai.com/my-MM/index/first-proof-submissions/")],
     "OpenAI 主库条目见顶级问题库/能力榜/722 专题"),

    ("Anthropic（对照）", "国外", "2026-12-23", CATS[6], "非开放问题（安全限制影响数学可测性）", "闭源模型（工具链另有开源库）", "The Verge 报道（已在主库 #81）",
     "【对照 · 交叉引用】Anthropic Claude Opus 5.6 / Sonnet 5.6 数学研究拒答限制（已在主库 #81 收录）",
     "Anthropic 对密码学、数论、复杂性、量子算法实施保守限制，多位数学家反映 Opus 5.6 拒答大量非密码数学问题，MathArena 初测约半数题目被拒答（主库 #81 已完整记录）。本条作对照交叉引用，说明 Anthropic 非突破类数学动态在主库已跟踪，避免重复计数。",
     "属模型安全/可用性周边动态（非数学定理成果），按社区事件归类且不计分；已在主库 #81 体现。",
     [("主库对应报道 The Verge", "https://www.theverge.com/ai-artificial-intelligence/1061986/claude-is-refusing-to-do-a-ton-of-math-now")],
     "已在主库 #81（社区事件）"),
]

# 公司汇总矩阵：回答「这些公司都没有数学上的突破的新闻吗？」
COMPANY_SUMMARY = [
    ("Google DeepMind", "国外", "非常丰富（竞赛/形式化/研究基准强，但不宣称主口径）", "AlphaProof（Nature）、Gemini Deep Think、Aletheia、AI Co-Mathematician、Gemini 4 Neon", "主口径为 0 是公司策略 + 剔除口径共同结果", "官方自评「不宣称 L3/L4 重大突破」；成果集中在 IMO 竞赛、Erdős 清扫与 FrontierMath 基准（后两者被手册剔除或归 R 副榜）；其 R 副榜第 1（58 题，Science 同行评审）已体现。", 97.6, "Gemini 4 Neon（2026-11-19）"),
    ("DeepSeek", "国内", "数学工具链深厚（Prover 开源系列知名），无开放猜想官方宣称", "DeepSeekMath-7B、DeepSeek-Prover / V1.5 / V2（7B/671B Lean 开源）、ProverBench", "主口径为 0（未宣称未解顶级猜想）", "核心产出是「证明定理的开源工具」（miniF2F 88.9%、PutnamBench 49/658）与通用推理模型竞赛跑分；评测对象均已有标准答案，不属于未解数学问题。R2 从未独立发布（已核实为传闻）。", 46.3, "DeepSeek V4.1 Flash 1017（2026-10-19）"),
    ("Moonshot AI（Kimi）", "国内", "有高水平形式化开源工具 + 高研究基准分 + 1 条被否开放尝试", "Kimi k1.5、Kimina-Prover（×Numina）、Kimi K3.1 Pro", "主口径为 0（开放尝试属 R 级且被否）", "Kimi 并非没做数学：有 miniF2F 80.7% 的开源证明器 Kimina-Prover，K3.1 Pro FrontierMath T4 达 65.9%；唯一开放问题主库记录是 Erdős #263 被人类否定（T0 副榜）。", 65.9, "Kimi K3.1 Pro（2026-11-06）"),
    ("智谱 AI（GLM）", "国内", "有专用数学模型与训练方法论文 + 研究基准中上水平", "MathGLM、ChatGLM-Math、GLM 5 / 5.4", "主口径为 0（仅 1 条个人署名待核实 R 旁证）", "数学投入在训练方法与解题模型上；主库有一条「GLM-5.4 拆解黎曼/条件性 Vandiver（个人署名、待核实）」列 R 副榜 T1，因个人署名且待核实未入主榜。", 41.5, "GLM 5.4（2026-12-03）"),
    ("阿里通义（Qwen）", "国内", "开源数学模型生态强，研究级基准 53.7%，无开放猜想官方宣称", "Qwen2-Math、Qwen2.5-Math（1.5B–72B 开源）、Qwen4 Max", "主口径为 0", "数学重心在开源专用模型与通用旗舰推理；原库仅有 1 条「BermudaScope 反例（待核实）」列 R 副榜 T1。Epoch 研究级基准 53.7% 高于 DeepSeek V4.1 Flash 与 GLM 5.4。", 53.7, "Qwen4 Max（2026-11-20）"),
    ("xAI（Grok）", "国外", "有 2 条研究级 R 旁证 + 研究基准中游，无 M/H 级宣称", "Grok 4.6 / 4.5 / 4.20", "主口径为 0（旁证仅 R 级）", "R 副榜已有 Poisson 半群 S⁴ 失效（T3）与双素数渐近上界（T1）两条 R 级旁证；Epoch FrontierMath T4 在 17%–31.7% 区间波动。", 31.7, "Grok 4.6（2026-08-14）"),
    ("字节跳动 Seed", "国内", "形式化证明工程顶级（Seed-Prover 1.5 + 180 万行形式化），但均属工具/已证定理", "Seed Prover 1.5、三维挂谷形式化（180 万行）", "主口径为 0（F 级与竞赛形式化被剔除）", "三维挂谷是已证定理的 Lean 形式化（F 级不计分）；Seed-Prover 1.5 的 IMO/Putnam 成绩属竞赛题形式化。工具实力在国产中最强之一，但按口径不进主榜。", None, "未出现在该 Epoch 官方 T4 表"),
    ("Mistral AI", "国外", "开源形式化证明专用模型极活跃（Leanstral 系列）", "Leanstral（120B-A6B）、Leanstral 1.5（119B-A6B，miniF2F 100%、Putnam 587/672）", "主口径为 0（工具 + 竞赛形式化）", "2026 年 3 月与 7 月连续开源 Lean 4 证明模型，Apache 2.0 许可，证明 AVL 树时间复杂度属软件验证；通用旗舰 Mistral Large 4 FrontierMath T4 为 26.8%。", 26.8, "Mistral Large 4（2026-10-12）"),
    ("Meta", "国外", "有研究级数学基准高分（Muse 系列 70.7%），但品牌从 Llama 切换", "Llama 4、Muse Wonder / Muse Spark 1.3", "主口径为 0", "Llama 5 截至 12-22 未发布，外界易误以为 Meta 没动静；实际上 2026 Muse 模型在 Epoch FrontierMath T4 达 70.7%，但属基准测试非开放问题宣称。", 70.7, "Muse Wonder（2026-10-12）"),
    ("百度（ERNIE）", "国内", "仅通用模型竞赛跑分（AIME 89.06%），无形式化定理证明项目新闻", "ERNIE 5.0", "主口径为 0", "ERNIE 5.0 官方自评 AIME 2025 89.06% 低于同表 DeepSeek V3.2-Thinking 93.10%；未检索到百度官方开放数学猜想或专用 Lean 开源证明器发布。", None, "未出现在该 Epoch 官方 T4 表"),
    ("MiniMax", "国内", "推理模型竞赛跑分（AIME 76.9%–78.0%），无开放数学宣称", "MiniMax-M1、MiniMax-M2", "主口径为 0", "M1/M2 定位为长上下文通用推理与 Agent 模型，数学表现为竞赛题评测，无开放问题突破。", None, "未出现在该 Epoch 官方 T4 表"),
    ("阶跃星辰 StepFun", "国内", "竞赛与多模态数学推理成绩突出（官方自评），无开放数学宣称", "Step 3、Step 3.5 Flash", "主口径为 0", "Step 3.5 Flash 在 AIME/HMMT/IMO-AnswerBench 等竞赛评测是主要卖点，均属已知答案竞赛题，按手册剔除。", None, "未出现在该 Epoch 官方 T4 表"),
    ("华为盘古", "国内", "国产算力通用推理模型的数学维度（SuperCLUE 子项）", "openPangu-Ultra-MoE-718B", "主口径为 0", "公开数学相关新闻主要是盘古开源模型的综合推理榜单子项，未见专门的数学定理证明或开放猜想成果。", None, "未出现在该 Epoch 官方 T4 表"),
    ("科大讯飞（星火）", "国内", "星火 X1 官方自评 MATH-500 97.7%，竞赛跑分层面", "讯飞星火 X1（70B）", "主口径为 0", "基于全国产算力训练的深度推理模型，数学亮点在 MATH-500/AIME 官方自测，不涉及开放数学问题。", None, "未出现在该 Epoch 官方 T4 表"),
    ("商汤科技", "国内", "仅多模态长思维链「数理分析」宣传，未见具体数学成果", "SenseNova V6 / V6 Reasoner Pro", "主口径为 0", "数学相关新闻为产品发布会数理推理能力介绍，无定理证明或开放问题实证。", None, "未出现在该 Epoch 官方 T4 表"),
    ("面壁智能 OpenBMB", "国内", "端侧竞赛数学黑马：CMO 123/126 官方金牌 + IMO 金牌线", "MiniCPM5-15B-A2.5B（激活仅 2.5B）", "主口径为 0（竞赛口径剔除）", "12 月 4 日刚发布的端侧奥数金牌模型，典型体现「竞赛满分 ≠ 解决开放问题」：手册剔除竞赛题，但以防漏视角必须单独记录。", None, "未出现在该 Epoch 官方 T4 表"),
    ("Amazon", "国外", "新出现的研究级数学基准玩家（Ergo 51.2%）", "Amazon Ergo 1.0", "主口径为 0（研究基准口径）", "2026-12-02 在 Epoch FrontierMath T4 跑出 51.2%，此前主流数学讨论很少提及，属本次补漏发现的隐藏项。", 51.2, "Amazon Ergo（2026-12-02）"),
    ("Harmonic（Aristotle）", "国外", "数学形式证明初创独角兽级玩家，主攻开放 Erdős 与代码验证", "Aristotle（Lean 证明引擎）", "主口径未计分（Erdős 旁证 + 批量性质）", "IMO 金牌水准 + 解出多个开放 Erdős 并 Lean 验证（已在主库 #1 部分体现）；常规 Erdős 清扫按手册归 R/旁证而非 H 级。", None, "非通用聊天模型，不在该表"),
    ("Axiom Math", "国外", "Lean 原生 AI 证明初创，发布素数正则性相关新定理", "AxiomProver（arXiv:2602.05090）", "暂列非主口径（是否 H 级待大罗确认）", "自称新定理且由 AI 自主完成 Lean 形式化，但非公认千禧年/专名 H 级猜想，且属 Anthropic 黄金图书馆抽查的 6 个外部库之一（存在定义保真风险）。", None, "非通用聊天模型，不在该表"),
    ("OpenAI（对照）", "国外", "主库核心玩家；补充其 IMO 2025 自测金牌对照", "实验性推理模型（IMO 35/42）、GPT 系列", "主榜已收录（22.7 → 23.2）", "本条仅补充 OpenAI IMO 竞赛口径对照（自测未获官方评分）；其千禧年/世纪级宣称与撤回均已在主库 # 与能力榜体现。", 100.0, "GPT-6.1 Sol / GPT-6.2 Astra（对照，Epoch 官方）"),
    ("Anthropic（对照）", "国外", "主库第一名玩家；补充数学拒答限制交叉引用", "Claude Opus 5.6、41 项命题、黎曼证明等", "主榜已收录（24.6）", "其数学拒答限制（主库 #81）等周边动态已在库中；所有 M/H 级成果均见主库，不在本补漏表重复计分。", 100.0, "Claude Fable 5.2（对照，Epoch 官方）"),
]


def main():
    items = []
    for i, r in enumerate(RAW, 1):
        (company, region, date, cat, top_level, oss, status, title, summary, reason, links, related) = r
        assert cat in CATS, cat
        items.append({
            "id": f"M{i:02d}",
            "company": company,
            "region": region,
            "date": date,
            "category": cat,
            "top_level": top_level,
            "oss": oss,
            "status": status,
            "title": title,
            "summary": summary,
            "exclude_reason": reason,
            "links": [{"label": lab, "url": u} for lab, u in links],
            "related": related,
        })

    companies = []
    for row in COMPANY_SUMMARY:
        (name, region, verdict, key_assets, open_status, why, t4_score, t4_model) = row
        cnt = sum(1 for it in items if it["company"] == name)
        companies.append({
            "name": name, "region": region, "verdict": verdict, "key_assets": key_assets,
            "open_status": open_status, "why_not_main": why,
            "t4_best": t4_score, "t4_model": t4_model, "record_count": cnt,
        })

    cats_count = collections.Counter(it["category"] for it in items)
    oss_count = sum(1 for it in items if it["oss"].startswith("开源") or "开源" in it["oss"])
    doc = {
        "meta": {
            "title": "著名大模型公司数学动态全记录（含未达顶级口径条目）",
            "date": "2026-12-30",
            "purpose": "专门核查 Google、Kimi、GLM、DeepSeek 等著名大模型公司的数学相关新闻与开源项目；未达顶级数学问题主口径者一律记录并标记原因，防止新闻缺漏。",
            "scope_rule": "本表为防漏补充层，不改变主库主口径（86 条 / 主口径 37）与主榜分数（Anthropic 24.6 / OpenAI 23.2 等）。所有「研究级基准」「竞赛成绩」「形式化工具评测」「F 级形式化」均按手册 3.1 明确标记不计入主榜。",
            "aihot_note": "2026-12-30 对 AIHOT 近 7 天检索「DeepSeek / 智谱 / Kimi / 通义千问 / Gemini / Grok / 数学推理」共 7 个关键词，无新增数学突破类条目命中，故本表来源以官方博客、arXiv 论文、GitHub 官方仓库、Epoch AI 官方榜单、权威媒体为主。",
            "t4_caveat": "FrontierMath Tier 4 v2 为 Epoch AI 官方评测（43 题，含 Python 工具与最多 100 万 token 预算），属「有标准答案的研究级测试集」，非开放未解问题；中等分段标准误约 ±7–8 个百分点，OpenAI 为该基准资助方（Epoch 已披露）。",
            "record_count": len(items),
            "company_count": len(companies),
            "cat_counts": dict(cats_count),
            "open_items_count": sum(1 for it in items if it["category"] == CATS[3]),
        },
        "companies": companies,
        "categories": CATS,
        "items": items,
    }
    jp = os.path.join(DATA, "llm-company-math-news.json")
    with io.open(jp, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
    cp = os.path.join(DATA, "llm-company-math-news.csv")
    cols = ["id", "company", "region", "date", "category", "top_level", "oss", "status", "title", "summary", "exclude_reason", "source_urls", "related"]
    with io.open(cp, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for it in items:
            w.writerow([it[k] if k != "source_urls" else "；".join(l["url"] for l in it["links"]) for k in cols])
    print("wrote", jp, "items", len(items), "companies", len(companies), "| cat_counts", dict(cats_count))
    print("csv", cp)


if __name__ == "__main__":
    main()
