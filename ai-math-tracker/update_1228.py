# -*- coding: utf-8 -*-
"""
update_1228.py — 2026-12-28 周度新闻巡检（12-23 晚 ~ 12-28）：
  - 顶级问题库 78 → 84 条：+1 主口径（#79 OpenAI 强 BSD，Family 387）+5 社区背景/旁证（#80–#84）
  - 更新 #49 BSD 口径、#62 联署人数 424 → 547
  - 消息来源 25 → 32 条（AIHOT 近 7 天 7 条数学相关）
输出：data/top-claims-84.json/.csv、data/news-sources-32.json/.csv
"""
import io, os, json, csv

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
DATA = os.path.join(ROOT, "data")

rows = json.load(io.open(os.path.join(DATA, "top-claims-78.json"), encoding="utf-8"))
assert len(rows) == 78
by = {r["序号"]: r for r in rows}

# ---- 更新 #49 BSD（补强 BSD 与克雷 12-23 说明）----
r49 = by[49]
add49 = ("；12-25/27 OpenAI 再推 Family 387（8 篇 / 2478 页）声称数域上阿贝尔簇完整 BSD（含首项系数）；"
         "新增 StrongBSD.lean 等挑战文件，按 Lean 规则判 Lean 完成；主论文注明仅 s=1 附近局部定义，"
         "全局亚纯延拓与函数方程未解；Rubinstein「0 报错」/ Sutherland「70/88」仅自媒体表述待独立核实；"
         "克雷 12-23 说明称 12-19 解答有重要意义但走向严格人类理解仍艰难，获奖需合格出版后满两年")
if "Family 387" not in r49["口径与证据说明"]:
    r49["口径与证据说明"] += add49
r49["来源"] += "；github.com/openai/math/blob/main/history.md；agipulse.org/e/1292"

# ---- 更新 #62 联署 424 → 547 ----
r62 = by[62]
if "547" not in r62["口径与证据说明"]:
    r62["口径与证据说明"] = r62["口径与证据说明"].replace("424 人联署", "424 人联署（12-24 增至 547 人）")
    r62["口径与证据说明"] += ("；The Decoder 12-24 报道：公开信由康涅狄格大学 Álvaro Lozano-Robledo 执笔，"
                              "称代码为「Leanslop」（随机字符串命名、无前人署名），估计仅找 Hadamard 矩阵耗约 400 万美元算力；"
                              "黎曼 1700 万行 Lean 被其他研究者几天压缩到约 7 万行")
    r62["来源"] += "；thedecoder.co/ai-news/mathematicians-call-for-boycott-of-anthropic-researcher"

NEW = [
    {
        "序号": 79, "月份": "2026-12", "国内外": "国外", "主体/机构": "OpenAI",
        "公开未证明问题": "强 BSD 猜想 / 数域上阿贝尔簇完整 BSD（Family 387，8 篇 / 2478 页；12-25 commit、12-27 公布）",
        "宣称数量": 1, "状态": "S2 待核验（按规则判 Lean 完成）", "否定撤回数": 0, "否定方": "", "间隔": "",
        "口径": "距 12-19 弱 BSD 仅 6 天；补上首项非零系数公式并推广到任意数域阿贝尔簇；新增 StrongBSD.lean / NumberFieldBSD.lean / FCStrongBSD.lean 等 Lean 挑战文件，仓库累计 382 族 / 764 篇，约 42% 主结果形式化；按 Lean 完成规则（提及 Lean + 有 Lean 文件 + 无公开报道 Lean 运行失败）判 Lean 完成；主论文注明仅 s=1 附近局部定义、全局亚纯延拓与函数方程未解；未同行评审、克雷仍列未解；自媒体称 Rubinstein 0 报错编译、Sutherland 70/88 检查通过，暂无主流权威媒体独立核实",
        "来源": "github.com/openai/math/blob/main/history.md；github.com/openai/math/commit/5fb5af0；agipulse.org/e/1292；ithome.com/1/048/260.htm；aihot.news/items/lmcb6x48m8lrai4qgt41srvh8",
        "计入": "是", "类型": "主口径",
    },
    {
        "序号": 80, "月份": "2026-12", "国内外": "国外", "主体/机构": "Anthropic × David Jordan（量子拓扑学家）",
        "公开未证明问题": "「黄金图书馆」量子拓扑 Lean 库（421 pinnacles / 约 7700 万行）+ 6 个 AI 数学库抽查错误率",
        "宣称数量": 0, "状态": "社区事件", "否定撤回数": 0, "否定方": "", "间隔": "",
        "口径": "12-23 官方博客：421 pinnacles（385 里程碑定理 + 36 猜想陈述）、1819 支撑定理、58 猜想、24957 定义、356248 文件、约 7700 万行 Lean，覆盖配边假设与几何 Langlands；12-10 抽查 6 个外部 AI 库（OpenAI 10-06、AxiomMath、DeepMind formal-papers、Math Inc.、Tau Ceti、Prove2Me）13605 条目，约 1% 存在 critical/major 错误（各库 0.2%–1.6%）；对抗性审计 11 库标记 3916 个疑似（2037 critical + 1879 major，未经人工确认）；critical = 使认证完全无意义，major = 定理与形式化可证不同；是「Lean 完成 ≠ 高置信」的关键边界证据",
        "来源": "anthropic.com/research/tools-for-a-golden-library；github.com/formal-math-library/quantum-topology；aihot.news/items/vl2cow4g7184x0m6alrnjd0o5",
        "计入": "否（社区事件）", "类型": "社区背景",
    },
    {
        "序号": 81, "月份": "2026-12", "国内外": "国外", "主体/机构": "Anthropic",
        "公开未证明问题": "Claude Opus 5.6 / Sonnet 5.6 对密码学、数论、复杂性、量子算法研究施加保守安全限制",
        "宣称数量": 0, "状态": "社区事件", "否定撤回数": 0, "否定方": "", "间隔": "",
        "口径": "12-23 The Verge：多位数学家反映 Opus 5.6 拒绝大量与密码学无关的数学问题，MathArena 初步测试有一半问题被直接拒答；Anthropic 称限制有意从严、未来收窄范围但未给时间表；与 12-08 OpenAI/Anthropic 限制加密分析一脉相承，直接影响 AI 数学能力可测性",
        "来源": "theverge.com/ai-artificial-intelligence/1061986/claude-is-refusing-to-do-a-ton-of-math-now；aihot.news/items/u2lefll2dgh84ailrkp38js84",
        "计入": "否（社区事件）", "类型": "社区背景",
    },
    {
        "序号": 82, "月份": "2026-12", "国内外": "国外", "主体/机构": "Google DeepMind / 数学界（陶哲轩、Scott Aaronson）",
        "公开未证明问题": "Gemini 上线密码分析专项防护；陶哲轩谈 AI 破解加密；Aaronson 披露 OpenAI 专家委员会",
        "宣称数量": 0, "状态": "社区事件", "否定撤回数": 0, "否定方": "", "间隔": "",
        "口径": "12-27/28 DeepMind 为 Gemini Carbon/Neon 上线防护，阻止用于破解广泛密码方案、削弱密码学硬度假设或缩小计算复杂度类差距，防御性安全、密码学教学与数学证明仍可用；陶哲轩 12-26 在 The Daily Show 称 AI 或能破解部分加密，与黎曼猜想属相似类型，目前尚无重大安全事件；Scott Aaronson 12-26 称 OpenAI 已任命名家委员会（含 Gowers、Witten）决定发布哪些开放问题成果",
        "来源": "x.com/rohanpaul_ai/status/2136604476689846710；x.com/rohanpaul_ai/status/2136594176993280445；aihot.news/items/hsccstc59aexne8e3hmfe9ri3；aihot.news/items/u7lt3475pc78q9r6zuz2lxkb5",
        "计入": "否（社区事件）", "类型": "社区背景",
    },
    {
        "序号": 83, "月份": "2026-12", "国内外": "国内", "主体/机构": "人类数学家（刘建亚院士、李嘉旻，山东大学）",
        "公开未证明问题": "《哥德巴赫猜想的假设性证明》（GRH + 谱假设下，12-10 Hexagon）",
        "宣称数量": 1, "状态": "人类对照（条件性）", "否定撤回数": 0, "否定方": "", "间隔": "",
        "口径": "在广义黎曼猜想与作者提出的谱假设成立前提下，给出「充分大偶数可表示为两素数之和」的条件性证明，非无条件证明、无 AI；刘建亚接受科技日报采访称「数学第五次危机」有点夸张，但承认 AI 冲击前所未有；作人类数学对照",
        "来源": "news.qq.com/rain/a/20261226A0CEKK00",
        "计入": "否（人类对照）", "类型": "旁证",
    },
    {
        "序号": 84, "月份": "2026-12", "国内外": "国外", "主体/机构": "数学界（Joshua Zelinsky、Tim Henke 等）",
        "公开未证明问题": "「张量欧几里得几何」跨领域通用框架引发对 Lean 一致性的社区质疑",
        "宣称数量": 0, "状态": "社区事件", "否定撤回数": 0, "否定方": "", "间隔": "",
        "口径": "12-27/28 量子位/36kr 报道：abc、Vojta、Schanuel、扩展黎曼等 OpenAI 证明均反复出现「张量的欧几里得几何 / 算术张量几何」（源自 11-24 矩阵乘法指数 ω=9/4 证明），Alpöge + Claude 的 ERH/abc 证明也被 Abhishek Saha 指出用了惊人接近的张量比较方法；Zelinsky 怀疑存在隐藏漏洞或 Lean 本身不一致，Henke 称「此前所有重磅 AI 证明都通过检验但框架诡异」；报道指出尚无证据表明相关结果利用了 Lean 漏洞",
        "来源": "36kr.com/p/4129845269276421；www.163.com/dy/article/LF5A1D2K05568W0A.html；www.news.cn/liangzi/20261225/1db1dad2832544fcbf63e9b5ee470bda/c.html",
        "计入": "否（社区事件）", "类型": "社区背景",
    },
]
for n in NEW:
    rows.append({
        "序号": n["序号"], "月份": n["月份"], "国内外": n["国内外"], "主体/机构": n["主体/机构"],
        "公开未证明问题": n["公开未证明问题"], "宣称数量(题)": n["宣称数量"], "状态": n["状态"],
        "否定撤回数(件)": n["否定撤回数"], "否定方": n["否定方"], "宣称到否定间隔(天)": n["间隔"],
        "口径与证据说明": n["口径"], "来源": n["来源"], "是否计入主口径": n["计入"], "数据类型": n["类型"],
    })

with io.open(os.path.join(DATA, "top-claims-84.json"), "w", encoding="utf-8") as f:
    json.dump(rows, f, ensure_ascii=False, indent=1)
cols = list(rows[0].keys())
with io.open(os.path.join(DATA, "top-claims-84.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f); w.writerow(cols)
    for r in rows: w.writerow([r.get(c, "") for c in cols])
print("claims:", len(rows), "| main:", sum(1 for r in rows if str(r["是否计入主口径"]).startswith("是")),
      "| refuted:", sum(r["否定撤回数(件)"] for r in rows))

# ---- 消息来源 25 → 32 ----
news = json.load(io.open(os.path.join(DATA, "news-sources-25.json"), encoding="utf-8"))
assert len(news) == 25
have = {n["page"] for n in news}
ADD_NEWS = [
    ("12-27", "OpenAI", "数学", "OpenAI 在 GitHub 推送预印本宣称证明强 BSD 猜想，距弱形式证明仅 6 天",
     "OpenAI 于 12 月 25 日在官方 GitHub 数学仓库上传多篇预印本，宣称证明了强 BSD 猜想以及数域上阿贝尔簇版本的 BSD 猜想，附 Lean 形式化证明文件。",
     "IT之家·人工智能", "https://aihot.news/items/lmcb6x48m8lrai4qgt41srvh8", "https://www.ithome.com/1/048/260.htm"),
    ("12-27", "Greg Brockman / OpenAI", "数学", "Greg Brockman 转引 OpenAI math 仓库更新：给出完整 BSD 猜想的证明",
     "Greg Brockman 转引 @danintheory 的消息，称 math 仓库于 2026 年 12 月 25 日更新，内容包括完整 BSD 猜想的证明及相关理论发展。",
     "Rohan Paul", "https://aihot.news/items/f8vjtnt0nj67d65oi8j1wfk7q", "https://x.com/gdb/status/2137109245749575957"),
    ("12-26", "Terence Tao", "数学", "陶哲轩：AI 或能破解部分加密",
     "陶哲轩在 The Daily Show 表示，AI 可能破解至少部分密码学难题，因其本质上是复杂数学谜题、与黎曼猜想属相似类型；目前尚未发生重大安全事件，但应警惕。",
     "Rohan Paul", "https://aihot.news/items/hsccstc59aexne8e3hmfe9ri3", "https://x.com/rohanpaul_ai/status/2136604476689846710"),
    ("12-26", "Scott Aaronson / OpenAI", "数学", "Scott Aaronson 谈 OpenAI 的发布策略",
     "Aaronson 称 OpenAI 因前一次发布遭负面反应后搁置了大量重大开放问题解决方案；现已任命专家委员会（含 Gowers、Witten）决定发布哪些成果。",
     "Rohan Paul", "https://aihot.news/items/u7lt3475pc78q9r6zuz2lxkb5", "https://x.com/rohanpaul_ai/status/2136594176993280445"),
    ("12-23", "Anthropic", "数学", "Anthropic 为 Claude Opus 5.6 和 Sonnet 5.6 加装密码学安全限制，数学家称模型几乎无法用于研究",
     "Anthropic 对密码学、数论、复杂性理论、量子算法等方向实施保守限制；多位数学家反映 Opus 5.6 拒答大量与密码学无关数学问题，MathArena 初步测试一半问题被直接拒答。",
     "The Verge：AI", "https://aihot.news/items/u2lefll2dgh84ailrkp38js84", "https://www.theverge.com/ai-artificial-intelligence/1061986/claude-is-refusing-to-do-a-ton-of-math-now"),
    ("12-23", "Anthropic × David Jordan", "数学", "Anthropic 与数学家合作构建量子拓扑 Lean 黄金库",
     "将量子拓扑领域形式化为 Lean 黄金库，含 421 个 pinnacles、24,957 个定义和约 7,700 万行 Lean 代码，覆盖配边假设与几何 Langlands 等结果。",
     "Anthropic：Research", "https://aihot.news/items/vl2cow4g7184x0m6alrnjd0o5", "https://www.anthropic.com/research/tools-for-a-golden-library"),
    ("12-22", "Demis Hassabis", "数学", "Hassabis：AI 距 AGI 还差两件事",
     "Hassabis 认为当前 AI 缺跨领域一致性与真正发明能力；指出「提出黎曼猜想比解决它难得多」，而这正是当前系统缺失的部分。",
     "Rohan Paul", "https://aihot.news/items/sspnt887t51pleh4898p6aluc", "https://x.com/rohanpaul_ai/status/2135244126283313622"),
]
added = 0
for d, subj, cat, title, summ, src, page, orig in ADD_NEWS:
    if page in have: continue
    news.append({"cat": cat, "date": d, "subject": subj, "summary": summ, "title": title,
                 "source": src, "page": page, "orig": orig})
    added += 1
print("news added:", added, "total:", len(news), "| math:", sum(1 for n in news if n["cat"] == "数学"))
with io.open(os.path.join(DATA, "news-sources-32.json"), "w", encoding="utf-8") as f:
    json.dump(news, f, ensure_ascii=False, indent=1)
cols_n = list(news[0].keys())
with io.open(os.path.join(DATA, "news-sources-32.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f); w.writerow(cols_n)
    for n in news: w.writerow([n.get(c, "") for c in cols_n])
