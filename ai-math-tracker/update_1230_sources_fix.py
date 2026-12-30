# -*- coding: utf-8 -*-
"""
update_1230_sources_fix.py — 消息来源补漏扩充与 70/88 出处精确修正（2026-12-30）：
  1. 消息来源 32 → 43 条（补 4 条 AIHOT 漏收数学相关报道 + 7 条 12-28~12-30 一手核验页与权威报道），
     按日期降序排列（12-30 在最前）；非 AIHOT 来源 page 直接填来源页 URL。
  2. 主库 #49 / #79 修正「Sutherland 70/88」表述：钛媒体 12-29 已引述（二手来源），仍标未见本人一手页确认，
     同时强调 Rubinstein 独立核验已于 12-30 全部完成。
输出：data/news-sources-43.json/.csv（移除旧 32 文件）、data/top-claims-86.json/.csv
"""
import io, os, json, csv

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
DATA = os.path.join(ROOT, "data")

src_p = os.path.join(DATA, "news-sources-43.json")
if not os.path.exists(src_p):
    src_p = os.path.join(DATA, "news-sources-32.json")
news = json.load(io.open(src_p, encoding="utf-8"))
have = {n["page"] for n in news}

ADD = [
    # AIHOT 漏收条目（page 为 AIHOT item 链接，orig 为原文）
    ("数学", "12-29", "Gary Marcus / Scott Aaronson", "Gary Marcus 质疑 Scott Aaronson 对 AI 数学证明的狂热",
     "Gary Marcus 发文质疑 Scott Aaronson 对近期 AI 数学证明突破的乐观表态（AIHOT 12-29 22:02 收录，上轮按「数学」仅取前 5 条精选导致漏收）。",
     "Gary Marcus：The Road to AI We Can Trust", "https://aihot.news/items/nlv8kbfzlsgcnco6pcyhc380w",
     "https://garymarcus.substack.com/p/is-scott-aaronson-a-raging-doofus"),
    ("数学", "12-26", "Scott Aaronson / P vs NP", "Aaronson 预计 AI 一年内解决 P vs NP",
     "Scott Aaronson 公开预测 AI 可能在一年内解决千禧年难题 P vs NP（AIHOT 12-26 收录观点，P vs NP 仍远未被证明或认定）。",
     "Rohan Paul（转引 Aaronson）", "https://aihot.news/items/vhfswkke2ik2ov33muefaa41s",
     "https://x.com/rohanpaul_ai/status/2136728469241283071"),
    ("数学", "12-26", "Scott Aaronson", "Scott Aaronson：人类已不再是定理证明主力",
     "Aaronson 评论当前 AI 在定理证明上的产能，称人类已不再是定理证明的主力（AIHOT 12-26 收录观点）。",
     "Rohan Paul（转引 Aaronson）", "https://aihot.news/items/xokp9uj7vb3mijz1y5znqtm5v",
     "https://x.com/rohanpaul_ai/status/2136613210295791867"),
    ("数学", "12-24", "数学界 / Anthropic（Alpöge）", "数学家呼吁抵制 Anthropic 研究员：数百万美元换来的「Leanslop」证明",
     "The Decoder 报道 Álvaro Lozano-Robledo 执笔公开信谴责代码混淆与算力浪费（AIHOT 12-24 收录原始条目；主库 #62 已记联署增至 547 人）。",
     "The Decoder", "https://aihot.news/items/ulfzh8n2qnrfg5us33o9cwyqg",
     "https://the-decoder.com/mathematicians-call-for-boycott-of-anthropic-researcher-over-millions-spent-on-supposedly-historic-proofs-they-dismiss-as-leanslop/"),
    # 非 AIHOT 一手核验页与权威媒体最新报道（12-28 ~ 12-30）
    ("数学", "12-30", "Michael Rubinstein（UWaterloo）", "Rubinstein 强 BSD 独立核验全部完成：2-patch 验证树 100% 通过（主库已据此升 T3）",
     "截至 12-30 04:00 UTC：发布版 11/11 挑战/解导出对通过 con-ron 与 con-leche --compare、replay 18,085/18,108（0 拒绝）；隔离 2-patch 验证树 18,108/18,108 replay、11/11 Comparator、6/6 合并内核全部通过。命题定义保真仍需人类专家审计。（一手核验页直接收录进消息来源）",
     "Michael Rubinstein 核验页", "https://mrubinst.github.io/openai-bsd-lean-check/",
     "https://www.math.uwaterloo.ca/~mrubinst/openai_bsd/"),
    ("数学", "12-30", "匿名 constantterm / 数学界", "量子位/36kr：匿名开发者放出约 1800 万行 Lean 声称攻克数域 GL_n 朗兰兹互反等 29 项",
     "匿名 GitHub 仓库 constantterm/gln（129,496 个 Lean 文件 / 18,164,373 行）含 29 条主定理；Sutherland 核验 8 项检查 5 过、0 拒绝。线索疑似 Alpöge/Anthropic 但双方未认领（已入主库 #85、能力榜「不明确（匿名主体）」）。",
     "量子位（36kr 转载）", "https://eu.36kr.com/zh/p/4133998805018114",
     "https://github.com/constantterm/gln"),
    ("数学", "12-29", "Michael Rubinstein 核验页（仓库开源）", "Rubinstein 强 BSD 核验脚本与日志仓库：openai-bsd-lean-check（公开可复现）",
     "核验所用 comparator、lean4export、多内核运行脚本与分阶段日志在 GitHub 公开（仓库地址；核验摘要页见 12-30 条目）。",
     "GitHub mrubinst/openai-bsd-lean-check", "https://github.com/mrubinst/openai-bsd-lean-check",
     "https://www.math.uwaterloo.ca/~mrubinst/openai_bsd/"),
    ("数学", "12-29", "《科学美国人》", "《科学美国人》：数学的「大一统理论」是否因 AI 而部分解决？",
     "报道匿名研究者借助 AI 在 GitHub 上传约 1800 万行代码、声称证明朗兰兹纲领中前所未有的大片领域（GL_n 互反）；引述智利数学家 Hector Pasten 称这提供了「以前只能梦想的强大工具」，同时强调核查仍在进行。",
     "Scientific American", "https://www.scientificamerican.com/article/was-maths-grand-unified-theory-just-solved-by-ai/",
     "https://math.mit.edu/~drew/gln/"),
    ("数学", "12-29", "MIT Andrew Sutherland", "Sutherland 公布 constantterm/gln 朗兰兹独立核验页：5/8 通过、0 拒绝（更新于 12-29 15:31 UTC）",
     "在断网隔离机器上独立构建与挑战比对：challenge export、con-leche --compare、Lean paranoid、nanoda、con-leche 通过；comparator 仍在运行；con-ron 因 99.7 GB 导出超出容量无结论（非拒绝）。明确「命题是否贴合名称所示是另一个问题」。",
     "MIT Sutherland 核验页", "https://math.mit.edu/~drew/gln/",
     "https://github.com/constantterm/gln"),
    ("数学", "12-29", "OpenAI / 钛媒体", "钛媒体：OpenAI 连发 8 篇论文剑指 BSD（引述 Sutherland 88 项检查已 70 项通过）",
     "钛媒体 12-29 报道 OpenAI 2478 页手稿与「综合算术上同调」，引述截至 12-28 凌晨 Sutherland 的 88 项机器检查中 70 项通过、部分仍在进行。注：此前我们认为 70/88 仅见于小自媒体，本次核实钛媒体确有引述，但仍属二手转述，未找到 Sutherland 对应公开页直接佐证，故作「二手引述」标注。",
     "钛媒体 TMTPost", "https://www.tmtpost.com/8256147.html",
     "https://github.com/openai/math"),
    ("数学", "12-24", "字节跳动 Seed", "Seed Prover 1.5 官方发布：16.5 小时 Lean 证明 IMO 2025 前 5 题（金牌线），Putnam 形式化解达 88%",
     "字节 Seed 官方博客发布 Agentic RL 形式推理模型 Seed Prover 1.5：IMO 2025 前 5 题 16.5h 内生成可编译 Lean 证明（35/42 折合金牌线）、Putnam 2025 9h 内解 11/12、历史 Putnam 集 88%、Fate-H 80%、Fate-X 33%，代码开源。（此前漏进消息来源，本次补录）",
     "字节 Seed 官方博客", "https://seed.bytedance.com/zh/blog/seed-prover-1-5-%E5%85%A8%E6%96%B0-agentic-%E6%9E%B6%E6%9E%84-%E6%9B%B4%E5%BC%BA%E6%95%B0%E5%AD%A6%E6%8E%A8%E7%90%86%E8%A1%A8%E7%8E%B0",
     "https://arxiv.org/abs/2512.17260"),
]

added = 0
for cat, d, subj, title, summ, src, page, orig in ADD:
    if page in have:
        continue
    news.append({"cat": cat, "date": d, "subject": subj, "summary": summ, "title": title,
                 "source": src, "page": page, "orig": orig})
    have.add(page)
    added += 1

def sort_key(n):
    p = n["date"].split("-")
    return (int(p[0]), int(p[1])) if len(p) == 2 else (int(p[1]), int(p[2]))

news.sort(key=sort_key, reverse=True)
n_math = sum(1 for x in news if x["cat"] == "数学")
n_econ = sum(1 for x in news if x["cat"] != "数学")
print("news added:", added, "total:", len(news), "math:", n_math, "econ:", n_econ, "max date:", news[0]["date"])

with io.open(os.path.join(DATA, "news-sources-43.json"), "w", encoding="utf-8") as f:
    json.dump(news, f, ensure_ascii=False, indent=1)
cols = list(news[0].keys())
with io.open(os.path.join(DATA, "news-sources-43.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(cols)
    for n in news:
        w.writerow([n.get(c, "") for c in cols])
for ext in ("json", "csv"):
    old_p = os.path.join(DATA, "news-sources-32." + ext)
    if os.path.exists(old_p):
        os.remove(old_p)

# ---- 主库 #49 / #79 的 70/88 表述精确修正 ----
claims = json.load(io.open(os.path.join(DATA, "top-claims-86.json"), encoding="utf-8"))
by = {r["序号"]: r for r in claims}
r79 = by[79]
old79 = "自媒体流传的「Sutherland 70/88」仍无一手页面佐证，不采纳为事实；"
new79 = "关于「Sutherland 70/88」：12-30 复查确认钛媒体 12-29 报道已引述（称截至 12-28 凌晨 88 项机器检查 70 项通过），不再视为「仅小自媒体」，但仍属二手媒体引述、未见 Sutherland 本人对应公开核验页直接佐证，标注「二手引述待一手确认」；Rubinstein 独立核验线已 100% 完成，两者为不同核验主体；"
if old79 in r79["口径与证据说明"]:
    r79["口径与证据说明"] = r79["口径与证据说明"].replace(old79, new79)
if "tmtpost.com/8256147" not in r79["来源"]:
    r79["来源"] += "；www.tmtpost.com/8256147.html"

r49 = by[49]
old49 = "自媒体「Sutherland 70/88」仍无一手佐证，不采纳；"
new49 = "「Sutherland 70/88」经复查见钛媒体 12-29 报道引述（二手来源，未见本人一手页，标待一手确认）；"
if old49 in r49["口径与证据说明"]:
    r49["口径与证据说明"] = r49["口径与证据说明"].replace(old49, new49)
if "tmtpost.com/8256147" not in r49["来源"]:
    r49["来源"] += "；www.tmtpost.com/8256147.html"

with io.open(os.path.join(DATA, "top-claims-86.json"), "w", encoding="utf-8") as f:
    json.dump(claims, f, ensure_ascii=False, indent=1)
cols_c = list(claims[0].keys())
with io.open(os.path.join(DATA, "top-claims-86.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(cols_c)
    for r in claims:
        w.writerow([r.get(c, "") for c in cols_c])
print("updated #49 / #79 notes")
