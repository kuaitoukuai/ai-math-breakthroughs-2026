# -*- coding: utf-8 -*-
"""
build_scorecard.py — 生成「AI 公司顶级数学能力计分卡」数据集。
输出：data/scorecard-2026-12-23.json + .csv

计分规则（透明可查）：
  问题权重 W：千禧年 M=5 · 世纪级名题 H=3 · 研究级开放 R=1 · 已证定理形式化/基准 F=0（不计分）
  验证系数 V：T0 被否定/撤回=0 · T1 仅官方宣称=0.25 · T2 形式化/开源可复检=0.5
              · T2.5 形式化+独立编译/专家初检但有争议=0.65 · T3 独立专家核验=0.8 · T4 同行评审/广泛认可=1.0
  扣分：每起被撤回/被驳回的 M/H 级宣称 −0.3W
  主榜得分 = Σ(W×V) − 扣分（仅 M/H 级；R 级另列副榜，避免批量刷分）
  综合指数 = 主榜得分 / 榜首得分 × 100
用法：python build_scorecard.py
"""
import io, os, json, csv

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
DATA = os.path.join(ROOT, "data")

W = {"M": 5, "H": 3, "R": 1, "F": 0}
V = {"T0": 0.0, "T1": 0.25, "T2": 0.5, "T2.5": 0.65, "T2.6": 0.7, "T3": 0.8, "T4": 1.0}
TIER_LABEL = {
    "T0": "被否定 / 撤回",
    "T1": "仅官方宣称",
    "T2": "形式化 / 开源可复检",
    "T2.5": "形式化 + 独立编译/初检（有争议）",
    "T2.6": "Lean 完整证明（0 sorry / 仅标准公理；源码级核验）",
    "T3": "独立专家核验",
    "T4": "同行评审 / 广泛认可",
}
CLASS_LABEL = {"M": "千禧年难题", "H": "世纪级名题", "R": "研究级开放问题", "F": "形式化/基准（不计分）"}

# ---------------------------------------------------------------------------
# 公司（主榜：有 M/H 级可点名宣称）
# ---------------------------------------------------------------------------
COMPANIES = [
    {
        "id": "openai", "name": "OpenAI", "region": "国外", "type": "闭源模型公司",
        "process": "C+",
        "verdict": "面最广、爆发力最强，也是翻车最多的。千禧年 6 题被触及，3 起撤回/被驳；12-25 强 BSD（Family 387）经 Rubinstein 12-30 一手独立核验全部完成，经大罗拍板由 T2.6 升 T3（0.80），OpenAI 23.2，距 Anthropic 24.6 仅 1.4 分；Beal、Astra 十项仍按 Lean 完成规则计 T2.6。",
        "process_note": "C+：产出最高但撤回/降级最多（722 篇撤回 3 篇、NS 稿码不一致、Connes 刚性被驳、GPT-5 Erdős 十题降级）；批量发 GitHub 绕过同行评审引发学界反弹（AHM 呼吁抵制）；12-23 数学家要求 OpenAI 派人公开讲解 BSD（The Verge / IT之家）。",
    },
    {
        "id": "anthropic", "name": "Anthropic", "region": "国外", "type": "闭源模型公司",
        "process": "B-",
        "verdict": "单点最深，12-22 crypto-notes 一批后总分登顶。雅可比反例、黎曼猜想、41 项数论命题、无外力 NS、瓦利安特、4D 庞加莱，再加柯尔莫哥洛夫反例、4 维球面不可判定、加法基猜想、非 sofic 双曲群；但发布形态始终最激进：静默上传、不收 PR/Issue、无同行评审。12-30 强 BSD 升 T3 后领先 OpenAI 1.4 分——Anthropic 24.6 / OpenAI 23.2；crypto-notes 4 项 H 级 + 无外力 NS 均按 T2.6（Lean 完成）计；若 Lean 复检失败，回落至 13.95 退居次席。",
        "process_note": "B-：结果深度强、Lean 体量最大、Sutherland 核验通过（12-16 重命名版另整理 62 条定理）；但代码混淆引发 424 人联署谴责（12-18）与 AGMAI 声明（12-15）；12-22 crypto-notes 222 篇笔记深夜静默上传 GitHub（MIT/CC0、不收 PR/Issue），无官方博客与同行评审，至少 6 项与独立研究路线重合；RH 无文字论文、上市次日发布时点争议未消。",
    },
    {
        "id": "tencent", "name": "腾讯混元", "region": "国内", "type": "大厂自研模型",
        "process": "B",
        "verdict": "国内唯一在世纪级问题上留下「数学家核验」记录的公司：Hammer X 射线反例、丘成桐圆周作用猜想、五维 Petty 等距点猜想；路线是自建 HYM140 题库 + 全轨迹开源。",
        "process_note": "B：开源权重 + 416 条轨迹 + HyProver，自披露 9.5% 幻觉率；但 HYM140 是自建题库、自跑评测（GPT-6 判分 + 专家复核），尚无第三方独立核验报道。",
    },
    {
        "id": "shlab", "name": "上海 AI Lab + 北大", "region": "国内", "type": "实验室 + 高校联合",
        "process": "B+",
        "verdict": "人机协同拿下 30 年的三维 Ghys 猜想；北大用 55 万行 Lean、5 天完成 4 条主定理形式化——国内最完整的「AI 推理 + 形式化验收」闭环。",
        "process_note": "B+：arXiv 预印本 + GitHub 代码 + Lean 形式化 + 领域专家评价；但为「人机协同」而非全自主，且仅 1 道世纪级问题。",
    },
    {
        "id": "unspecified", "name": "不明确（匿名主体）", "region": "不明（疑似国外）", "type": "不明确（匿名主体）",
        "process": "待定",
        "verdict": "12-29 匿名仓库 constantterm/gln 一次性放出数域 GL_n 朗兰兹互反、大黎曼假设、Ramanujan–Selberg、Fontaine–Mazur 等 29 项主定理（129,496 Lean 文件 / 18,164,373 行），按「1 项 H 级主事件、不逐条刷分」计 T2.6 = 2.1 分；主体未认领，疑似 Alpöge/Anthropic 但无证据，单列「不明确」类型，若日后确认公司归属再并入该公司主榜。",
        "process_note": "待定：Sutherland 独立核验 8 项检查 5 通过、1 comparator 运行中、2 con-ron 因 export 过大无结论、0 拒绝；挑战文件命题是否贴合名称所示尚未经人类审计，发布形态为匿名静默上传。",
    },
]

# ---------------------------------------------------------------------------
# 计分事件（只列可点名的 M/H 级问题；R/F 级见 R_BOARD 与说明）
# ---------------------------------------------------------------------------
EVENTS = [
    # ---- OpenAI ----
    {"company": "openai", "date": "2026-09-08", "cls": "M", "tier": "T0", "problem": "纳维–斯托克斯存在性与光滑性（千禧年）",
     "note": "宣布约 1 万智能体 88h 给出「外力条件下爆破」；10-06 被指自然语言稿与 Lean 稿至少两处不一致（引理 8.6 m+4 vs m+5）；克雷未认定",
     "source": "OpenAI 官方说明；Bastounis/Circelli/Hansen arXiv 2610.08144"},
    {"company": "openai", "date": "2026-09-29", "cls": "M", "tier": "T1", "problem": "杨–米尔斯存在性（千禧年，仅存在性、不含质量间隙）",
     "note": "纯 YM 存在性宣称；质量间隙仍开放；未见独立形式化",
     "source": "原调研报告；WSJ wallstreetcn.com/articles/3788531"},
    {"company": "openai", "date": "2026-12-12", "cls": "M", "tier": "T3", "problem": "黎曼猜想 / 广义黎曼猜想（千禧年）",
     "note": "扩展 RH 手稿 145 页（所有数域 Dedekind ζ 函数）；Rubinstein 12-12 独立机检 1083 文件约 20 万行、多检查器通过；Sutherland 检查全过；题述保真与文字证明待社区审阅",
     "source": "news.qq.com/rain/a/20261213A0C8IQ00；news.qq.com/rain/a/20261213A08J0I00"},
    {"company": "openai", "date": "2026-12-19", "cls": "M", "tier": "T3", "problem": "BSD 猜想（千禧年，秩猜想）",
     "note": "896 页（同批 4 篇共 2569 页、23600 个 Lean 文件）；Sutherland 12-20 独立检查 8/8、40/40 通过；克雷仍列未解，同行评审待完成",
     "source": "news.qq.com/rain/a/20261221A097OH00；ithome.com/html/1044681.htm"},
    {"company": "openai", "date": "2026-12-25", "cls": "M", "tier": "T3", "problem": "强 BSD 猜想 / 数域阿贝尔簇完整 BSD（Family 387，8 篇 2478 页）",
     "note": "补上首项系数并推广至任意数域阿贝尔簇；新增 StrongBSD.lean 等挑战文件；12-30 04:00 UTC Michael Rubinstein 一手独立核验全部完成（发布版 11/11 --compare、replay 18,085/18,108 0 拒绝；2-patch 隔离树 100%：18,108 replay、11/11 Comparator、6/6 合并内核含 lean4lean v4.34、10/10 paranoid），经大罗 12-30 拍板由 T2.6 升 T3（0.80）；仅 s=1 附近局部定义，全局亚纯延拓与函数方程未解；未同行评审、克雷仍列未解；命题定义保真仍是独立人类任务（#9 窄于简述、#11 需专家复核）；「Sutherland 70/88」钛媒体 12-29 报道有引述（二手转述、未见本人一手页，标待一手确认）",
     "source": "github.com/openai/math/commit/5fb5af0；www.math.uwaterloo.ca/~mrubinst/openai_bsd/；mrubinst.github.io/openai-bsd-lean-check/；agipulse.org/e/1292；ithome.com/1/048/260.htm"},
    {"company": "openai", "date": "2026-12-04", "cls": "H", "tier": "T3", "problem": "四维光滑庞加莱猜想（证伪，构造怪四维球面）",
     "note": "6 篇手稿、两条路线（Khovanov 同调 + 单极子规范场）；核心引理 Lean 形式化通过；Sutherland 独立核验单个怪球面；「无穷家族」未全面独立核验",
     "source": "thepaper.cn/newsDetail_forward_34699708；thepaper.cn/newsDetail_forward_34681670"},
    {"company": "openai", "date": "2026-05", "cls": "H", "tier": "T3", "problem": "Erdős 单位距离猜想（1946，80 年）",
     "note": "9 位数学家联署核验评述；Gowers 称可投 Annals；Sawin 细化 δ=0.014",
     "source": "arex-research.com；airesearchcenter.org"},
    {"company": "openai", "date": "2026-12-14", "cls": "H", "tier": "T2.6", "problem": "Beal 猜想",
     "note": "Lean 翻译完成；按 Lean 完成规则（提及 Lean + 有 Lean 文件 + 无 Lean 运行失败报道）判 Lean 完成；Sutherland 提醒 Lean 检查 ≠ 论文宣称",
     "source": "原调研报告；news.qq.com/rain/a/20261221A07UQY00"},
    {"company": "openai", "date": "2026-12-12", "cls": "H", "tier": "T1", "problem": "abc 猜想",
     "note": "与 Vojta 同批；Sutherland 检查发现部分证明报错（称为不同推理路径，不改变定理含义）；未形式化部分自认「可能有问题」",
     "source": "163.com/dy/article/LE6NNTSH0556I485.html"},
    {"company": "openai", "date": "2026-12-12", "cls": "H", "tier": "T1", "problem": "Vojta 猜想",
     "note": "同上；Dupuy：「一年前问我会说还差 200 年」",
     "source": "163.com/dy/article/LE6NNTSH0556I485.html"},
    {"company": "openai", "date": "2026-12-12", "cls": "H", "tier": "T1", "problem": "Schanuel 猜想",
     "note": "同批 8 篇算术张量几何/超越数手稿；未见独立核验",
     "source": "news.qq.com/rain/a/20261213A08J0I00"},
    {"company": "openai", "date": "2026-08", "cls": "H", "tier": "T2.6", "problem": "Astra 十项（非 sofic 群、Ehrhart 体积猜想等）",
     "note": "10 项长期未解问题附 Lean 4 形式化，算力约 $2000；按 Lean 完成规则判 Lean 完成；其中 Connes 刚性被驳（见下，单独扣分）",
     "source": "openai.com/index/ten-advances-in-mathematics/"},
    {"company": "openai", "date": "2026-08", "cls": "H", "tier": "T0", "problem": "Connes 刚性猜想（Astra 十项之一，被驳）",
     "note": "反例次日被 Nielsen 逐行核查 3.7 万行 Lean 后驳回：构造的群不满足 ICC 与性质(T)",
     "source": "singularity.kiwi；顶端新闻"},
    {"company": "openai", "date": "2026-10-07", "cls": "M", "tier": "T1", "problem": "霍奇猜想（CM 阿贝尔簇特殊情形，部分）",
     "note": "10 月批次给出特殊情形部分结果；一般霍奇猜想仍开放；同批 3 篇霍奇相关手稿同日撤回（见下条）",
     "source": "DataCamp 2026-12；thepaper.cn/newsDetail_forward_34753822"},
    {"company": "openai", "date": "2026-11-23", "cls": "H", "tier": "T1", "problem": "瓦利安特猜想（VP ≠ VNP，1979）",
     "note": "11-06 取得、11-23 公布；11-24 另发 9 篇（2 篇扩展该证明）；无独立核验",
     "source": "news.qq.com/rain/a/20261221A02B7E00"},
    {"company": "openai", "date": "2026-10-07", "cls": "H", "tier": "T0", "problem": "Hodge 猜想相关 3 篇（722 批次，撤回）",
     "note": "10-06 发布 722 篇 / 372 族；10-07 撤回 3 篇（符号错误）、修订 14 篇、更新引用 13 篇，722→719；约 42% 主结果形式化",
     "source": "人民网 2026-10/16；thepaper 34229550"},
    # ---- Anthropic ----
    {"company": "anthropic", "date": "2026-07", "cls": "H", "tier": "T3", "problem": "雅可比猜想（1939，87 年，三维反例）",
     "note": "三行公式反例；数学家当日复核、SymPy 验证、数日内 Lean 形式化；陶哲轩重构解释；平面情形仍开放",
     "source": "CMS Notes 2026-09；DeepTech 深科技"},
    {"company": "anthropic", "date": "2026-11-20", "cls": "M", "tier": "T2.5", "problem": "黎曼猜想 / 广义黎曼猜想（千禧年）",
     "note": "1700 万行 Lean、4 页声明无文字论文；Lean FRO + Mathlib 11-21 认证；Sutherland 独立编译通过；Glazer 核对题述；但 Nielsen 判「同义反复」、社区消化未完成、克雷 12-04 称需漫长理解过程",
     "source": "parallel/网易；光明网 2026-11/24；news.qq.com/rain/a/20261213A0C8IQ00"},
    {"company": "anthropic", "date": "2026-12-12", "cls": "H", "tier": "T3", "problem": "41 项数论命题（含 abc、Vojta、扩展 RH）",
     "note": "12-12 补 1457 万行 / 100327 模块；Sutherland 12-14 独立核验 41/41 全过（Claude Code + 多检查器）；命题保真与可读性待社区确认；代码混淆遭 AGMAI 谴责",
     "source": "163.com/dy/article/LE6NNTSH0556I485.html；凤凰科技 12-15"},
    {"company": "anthropic", "date": "2026-12-03", "cls": "H", "tier": "T1", "problem": "希尔伯特空间不变子空间问题（宣称证伪）",
     "note": "5 页论文、Claude 独立署名；尚无广泛独立复现报告",
     "source": "原调研报告"},
    {"company": "anthropic", "date": "2026-12-07", "cls": "H", "tier": "T3", "problem": "四维光滑庞加莱猜想（独立证伪，11 月中旬完成）",
     "note": "与 OpenAI 同期独立得到；12-07 经 Manolescu 等公开 Lean 代码、纲要与文字证明；Sutherland 独立核验单个怪球面",
     "source": "thepaper.cn/newsDetail_forward_34699708；hub.baai.ac.cn/view/60387"},
    {"company": "anthropic", "date": "2026-11-20", "cls": "M", "tier": "T2.6", "problem": "三维纳维–斯托克斯无外力爆破（否定式）",
     "note": "Alpöge + Buckmaster，79 页 + Lean（普通与周期空间）；按 Lean 完成规则判 Lean 完成；陶哲轩：策略清楚、需规范文本；数值证书未公开、Lean 包未重建（无 Lean 运行失败报道）",
     "source": "量子位 2026-11-22；科学美国人 2026-11-20"},
    {"company": "anthropic", "date": "2026-11-23", "cls": "H", "tier": "T1", "problem": "瓦利安特猜想（VP ≠ VNP，1979）",
     "note": "Claude 署名论文；同日 OpenAI 亦公布；无独立核验",
     "source": "news.qq.com/rain/a/20261221A02B7E00"},
    {"company": "anthropic", "date": "2026-12-22", "cls": "H", "tier": "T2.6", "problem": "柯尔莫哥洛夫猜想反例（P 需要 n(log n)^c 规模电路；crypto-notes #139）",
     "note": "Lean 4.34.1 工程 184 文件 / 23,755 行，源码扫描 0 sorry / 0 自定义公理，README 称仅 3 标准公理；任意深度、任意二元门、量子电路均成立；与 OpenAI 矩阵乘法指数工作独立；未独立编译",
     "source": "github.com/anthropics/crypto-notes/blob/main/notes/000139-p-needs-superlinear-circuits/README.md"},
    {"company": "anthropic", "date": "2026-12-22", "cls": "H", "tier": "T2.6", "problem": "四维球面识别不可判定（crypto-notes #142）",
     "note": "Lean 4.34.1 工程 123 文件 / 17,763 行，0 sorry；README 称除 3 标准公理外不作假设；拓扑与光滑两版本均不可判定；MacManus–Vankov 另路得拓扑版本同结论；未独立编译",
     "source": "github.com/anthropics/crypto-notes/blob/main/notes/000142-four-sphere-recognition-undecidable/README.md"},
    {"company": "anthropic", "date": "2026-12-22", "cls": "H", "tier": "T2.6", "problem": "加法基猜想（1992，Jaeger–Linial–Payan–Tarsi；crypto-notes #213）",
     "note": "Lean 4.34.1 工程 23 文件 / 2,485 行，0 sorry；README 称 Nothing is assumed；任意 2(p−1) 个基；素数幂 q 同样成立；p=3 由 Yu 近期解决",
     "source": "github.com/anthropics/crypto-notes/blob/main/notes/000213-additive-basis-conjecture-proof/README.md"},
    {"company": "anthropic", "date": "2026-12-22", "cls": "H", "tier": "T2.6", "problem": "非 sofic 双曲群（Gromov 问题；crypto-notes #193）",
     "note": "Lean 4.34.1 工程 69 文件 / 8,318 行，0 sorry；README 称 assumes nothing；显式反例：既非剩余有限亦非 sofic；沿用 OpenAI 2026 及 Sandhu–Thom、Douglas–Mghirbi 构造但类型不同、独立得到",
     "source": "github.com/anthropics/crypto-notes/blob/main/notes/000193-non-sofic-hyperbolic-group/README.md"},
    {"company": "anthropic", "date": "2026-07", "cls": "H", "tier": "T1", "problem": "六维球面存在复结构",
     "note": "Alpöge + Claude 宣称；S2 待核验",
     "source": "原调研报告"},
    # ---- 腾讯混元 ----
    {"company": "tencent", "date": "2026-12-04", "cls": "H", "tier": "T2.5", "problem": "Hammer 点源 X 射线问题（1961，65 年，反例）",
     "note": "Hy4 构造两个不同凸体给出否定答案；官方称 HyProver 推广到一般维数与阶弦函数；自建 HYM140 评测（专家复核）+ 全轨迹开源；未见第三方独立核验报道",
     "source": "hunyuan.tencent.com/h5/research；163.com/dy/article/LDACBTCK0556I485.html"},
    {"company": "tencent", "date": "2026-12", "cls": "H", "tier": "T3", "problem": "丘成桐圆周作用猜想",
     "note": "Hyra 2.0 页：协同数学家已核验并整理好证明",
     "source": "hunyuan.tencent.com/research/100127?langVersion=zh"},
    {"company": "tencent", "date": "2026-12", "cls": "H", "tier": "T3", "problem": "五维 Petty 等距点猜想",
     "note": "同上：协同数学家已核验并整理好证明",
     "source": "hunyuan.tencent.com/research/100127?langVersion=zh"},
    # ---- 上海 AI Lab + 北大 ----
    {"company": "shlab", "date": "2026-10-15", "cls": "H", "tier": "T3", "problem": "三维 Ghys 猜想（1995，30 余年）",
     "note": "书生-S2 + 许地生/张洁松团队人机协7批推演；arXiv 预印本 + GitHub；北大董彬/刘若川团队 5 天产出 55 万行 Lean，4 条主定理形式化验证通过",
     "source": "stdaily.com/web/gdxw/2026-10/15/content_596583.html"},
    # ---- 不明确（匿名主体）----
    {"company": "unspecified", "date": "2026-12-29", "cls": "H", "tier": "T2.6", "problem": "数域上 GL_n 朗兰兹互反与函子性（含大黎曼假设、Ramanujan–Selberg、Fontaine–Mazur 等 29 项主定理；按 1 项 H 级主事件计，不逐条刷分）",
     "note": "匿名 constantterm/gln（commit 2e2c0bfd，129,496 Lean 文件 / 18,164,373 行 / 99.7 GB export，3,858 挑战定理）；Sutherland 12-29 15:31 UTC 独立核验：8 项检查 5 通过、1 comparator 运行、2 con-ron 因 export 过大无结论（已接受前 69% 声明，非拒绝）、0 拒绝；按大罗 Lean 完成规则计 T2.6；挑战文件命题是否贴合名称所示尚未经人类审计；疑似 Alpöge/Anthropic 但未认领，单列「不明确（匿名主体）」，确认归属后再并入该公司",
     "source": "github.com/constantterm/gln；math.mit.edu/~drew/gln/；www.scientificamerican.com/article/was-maths-grand-unified-theory-just-solved-by-ai/"},
]

# ---------------------------------------------------------------------------
# 研究级开放问题（R 级）副榜 —— 不并入主榜，避免批量题海刷分
# ---------------------------------------------------------------------------
R_BOARD = [
    {"name": "Google DeepMind", "region": "国外", "count": 58, "tier": "T4",
     "note": "9 个 Erdős（含 2 道悬置 56 年）+ 44 个 OEIS + 4 个 Erdős（Aletheia）+ 1 个 Hilbert 函数对数凹性；全部 Lean 机检；Science 10-12 同行评审发表（AlphaProof Nexus）；官方明确不宣称 L3/L4 重大突破",
     "source": "science.org/doi/10.1126/science.aej2213"},
    {"name": "腾讯混元", "region": "国内", "count": 65, "tier": "T2.5",
     "note": "HYM140 官方口径 65 道（Hy4 52 + HyProver 13）；自建题库 + GPT-6 判分 + 专家复核；开源权重、416 条轨迹、HyProver；自披露幻觉率 9.5%",
     "source": "hunyuan.tencent.com/h5/research"},
    {"name": "OpenAI", "region": "国外", "count": 372, "tier": "T2",
     "note": "722 篇手稿 / 372 结果族；约 42% 主结果完成 Lean 形式化；撤回 3 篇、修订 14 篇；仓库截至 12-13 共 748 篇 / 379 族",
     "source": "github.com/openai/math；人民网 2026-10/16"},
    {"name": "Anthropic", "region": "国外", "count": 6, "tier": "T2.6",
     "note": "ETH 证伪（10-27，A 2^o(n) 3-SAT）+ crypto-notes 222 篇笔记中的 5 项 R 级点名结果（AA 猜想 #140、超立方体切割 #217、List 1-2-3 #214、量子熵不等式 #220、图同构 n^O(log n) #178）；另 4 项 H 级已入主榜；222 篇笔记不逐条计入",
     "source": "github.com/anthropics/crypto-notes；news.qq.com/rain/a/20261221A02B7E00"},
    {"name": "北大 AI4Math（高校团队）", "region": "国内", "count": 1, "tier": "T3",
     "note": "Anderson 猜想（交换代数），约 1.9 万行 Lean 4，效率≥10× 资深 Lean 专家；国内首例高校团队主导",
     "source": "stdaily.com 2026-04/06"},
    {"name": "xAI", "region": "国外", "count": 2, "tier": "T2",
     "note": "Poisson 半群超压缩在 S⁴ 失效（T3）；双素数猜想渐近密度上界（T1）",
     "source": "原调研报告"},
    {"name": "阿里", "region": "国内", "count": 1, "tier": "T1",
     "note": "BermudaScope：约 20 年猜想反例 —— 待核实",
     "source": "原调研报告"},
    {"name": "Kimi 月之暗面", "region": "国内", "count": 1, "tier": "T0",
     "note": "Erdős #263 Lean 证明 —— 被人类否定",
     "source": "原调研报告"},
    {"name": "智谱 GLM-5.4", "region": "国内", "count": 1, "tier": "T1",
     "note": "拆解黎曼证明、条件性 Vandiver 结果 —— 待核实（个人署名）",
     "source": "原调研报告"},
    {"name": "字节 Seed", "region": "国内", "count": 0, "tier": "F",
     "note": "三维粘性挂谷猜想 Lean 形式化（约 180 万行，90% 由 Seed-Prover 生成）—— 属 F 级（已证定理形式化），不计分",
     "source": "原调研报告"},
]

RUBRIC = {
    "weights": {"M": 5, "H": 3, "R": 1, "F": 0},
    "weights_label": {"M": "千禧年难题", "H": "世纪级名题（悬置 ≥30 年 / 菲尔兹奖级著名猜想）", "R": "研究级开放问题（Erdős/OEIS/一般开放问题）", "F": "已证定理形式化 / 基准题（不计分）"},
    "tiers": V,
    "tier_label": TIER_LABEL,
    "formula": "主榜得分 = Σ(问题权重W × 验证系数V) − 扣分（每起被撤回/驳回的 M/H 级宣称 −0.3W）；综合指数 = 主榜得分 ÷ 榜首得分 × 100。R 级不并入主榜，另列副榜。",
    "caveat": "这是编辑部依据公开报道做的侧写，不是权威排名：样本小（2026 年 9–12 月集中爆发）、结果多数仍在验证途中、权重含主观判断。「宣称」≠「成立」；「Lean 通过」≠「人类理解」；「独立核验」≠「同行评审」。Lean 完成判定规则：提及 Lean + 有 Lean 文件 + 无公开报道 Lean 运行错误/失败 → 判「Lean 完成」（T2.6 = 0.70）；有公开争议的（如 Anthropic 黎曼）维持 T2.5。12-30 大罗拍板：OpenAI 强 BSD 经 Rubinstein 一手独立核验全部完成后升 T3（0.80）；主体未认领的匿名 constantterm/gln 以「不明确（匿名主体）」单列主榜，确认公司归属后再并入该公司（个人/人类对照不计入公司榜）。",
}

# ---------------------------------------------------------------------------
# 计算
# ---------------------------------------------------------------------------
def compute():
    rows = []
    for e in EVENTS:
        w, v = W[e["cls"]], V[e["tier"]]
        pts = w * v
        pen = 0.0
        if e["tier"] == "T0" and e["cls"] in ("M", "H"):
            pen = round(0.3 * w, 2)
        rows.append(dict(e, w=w, v=v, points=round(pts, 2), penalty=pen))

    out_companies = []
    for c in COMPANIES:
        ev = [r for r in rows if r["company"] == c["id"] and r["cls"] in ("M", "H")]
        score = round(sum(r["points"] for r in ev) - sum(r["penalty"] for r in ev), 2)
        m_n = sum(1 for r in ev if r["cls"] == "M")
        h_n = sum(1 for r in ev if r["cls"] == "H")
        refuted = sum(1 for r in ev if r["tier"] == "T0")
        avg_v = round(sum(r["v"] for r in ev) / len(ev), 2) if ev else 0
        out_companies.append(dict(
            c,
            score=score,
            index=0,  # 后填
            m_count=m_n, h_count=h_n, refuted_count=refuted,
            avg_v=avg_v,
            penalty=round(sum(r["penalty"] for r in ev), 2),
            evidence=[{k: r[k] for k in ("date", "cls", "tier", "problem", "points", "penalty", "note", "source")} for r in ev],
        ))
    out_companies.sort(key=lambda x: -x["score"])
    top = out_companies[0]["score"] if out_companies else 1
    for i, c in enumerate(out_companies):
        c["rank"] = i + 1
        c["index"] = round(c["score"] / top * 100) if top else 0

    # 主榜外的说明公司
    others = [
        {"name": "Google DeepMind", "region": "国外", "note": "未宣称任何千禧年/世纪级问题；研究级清扫 58 道全 Lean + Science 同行评审，见副榜第 1；流程最稳（自评不宣称 L3/L4）。另有 AlphaProof（Nature 2025）、Gemini IMO 2025 金牌认证、Gemini 4 Neon FrontierMath T4 官方 97.6%（基准口径剔除）等非主口径数学资产，详见第 11 标签页「全公司数学动态」。"},
        {"name": "北大 AI4Math（高校团队）", "region": "国内", "note": "Anderson 猜想（R 级）约 1.9 万行 Lean 4 核验；另独立完成庞加莱猜想形式化。"},
        {"name": "字节 Seed", "region": "国内", "note": "三维粘性挂谷猜想 Lean 形式化（约 180 万行）—— F 级，不计分；另有 Seed Prover 1.5 开源 Lean 证明器（IMO 2025 前 5 题 16.5h 可编译、Putnam 形式化 88%），属工具/竞赛口径，见「全公司数学动态」。"},
        {"name": "阿里 / Kimi / 智谱 / DeepSeek / Qwen", "region": "国内", "note": "本轮无 M/H 级公司官方可点名宣称；Kimi Erdős #263 被否认（T0 副榜），阿里/智谱各 1 条待核实。非主口径数学成果很丰富：DeepSeek-Prover-V2 开源 Lean 工具（miniF2F 88.9%）、Kimi×Numina Kimina-Prover、Qwen2.5-Math 开源、Kimi K3.1 Pro FrontierMath T4 65.9%、Qwen4 Max 53.7%、DeepSeek V4.1 Flash 46.3%、GLM 5.4 41.5%（基准口径均剔除）——逐条见第 11 标签页「全公司数学动态」与 data/llm-company-math-news.json。"},
        {"name": "xAI", "region": "国外", "note": "2 条研究级旁证（Poisson 半群 S⁴ 失效、双素数渐近上界），未触及 M/H 级；Grok 4.6 FrontierMath T4 官方 31.7%（基准剔除），详见「全公司数学动态」。"},
        {"name": "Mistral / Meta / MiniMax / 百度 / 阶跃 / 星火 / 面壁 / 华为 / 商汤 / Amazon", "region": "国内外", "note": "均有数学相关新闻或基准表现但未达顶级未解问题口径：如 Mistral Leanstral 1.5（Apache 2.0 开源，miniF2F 100%、Putnam 587/672）、Meta Muse Wonder T4 70.7%、Amazon Ergo T4 51.2%、面壁 MiniCPM5 端侧 CMO 123/126 金牌（竞赛剔除）、星火 X1 MATH-500 97.7% 等，已在第 11 标签页「全公司数学动态」（21 家 42 条）逐条记录并标记。"},
        {"name": "北大刘济豪（12-30 函数域朗兰兹）", "region": "国内", "note": "liuxiv:2612.0205 函数域全局朗兰兹互反与函子性（396 页 v2，AI 初稿 + Danus_v6.3/Claude Code，底座 GPT 6.3-Astra / Opus 5.6；机器验证 ✓、人类核验 ✗）。属个人/人类对照，非公司官方宣称，不计入公司主榜，详见顶级问题库 #86。匿名 constantterm/gln 已单列「不明确（匿名主体）」进入主榜（#85）。"},
    ]

    doc = {
        "meta": {
            "title": "AI 公司顶级数学能力计分卡",
            "date": "2026-12-23",
            "updated": "2026-12-30",
            "description": "用「公开未证明的顶级数学问题」作为公共标尺，按问题权重 × 验证深度 − 撤回扣分，对国内外 AI 公司及匿名主体做一次能力侧写。",
            "rubric": RUBRIC,
            "class_label": CLASS_LABEL,
        },
        "companies": out_companies,
        "others": others,
        "r_board": R_BOARD,
        "events": rows,
    }
    return doc


if __name__ == "__main__":
    doc = compute()
    p = os.path.join(DATA, "scorecard-2026-12-23.json")
    with io.open(p, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
    print("wrote", p)
    # CSV（事件表）
    cp = os.path.join(DATA, "scorecard-2026-12-23.csv")
    cols = ["company", "date", "cls", "tier", "problem", "points", "penalty", "note", "source"]
    with io.open(cp, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["company", "date", "class", "tier", "problem", "points", "penalty", "note", "source"])
        for r in doc["events"]:
            w.writerow([r.get(c, "") for c in cols])
    print("wrote", cp)
    print("=== 主榜 ===")
    for c in doc["companies"]:
        print(f'{c["rank"]}. {c["name"]:12s} score={c["score"]:>6} index={c["index"]:>4} M={c["m_count"]} H={c["h_count"]} refuted={c["refuted_count"]} avgV={c["avg_v"]} process={c["process"]}')
    print("events:", len(doc["events"]))
