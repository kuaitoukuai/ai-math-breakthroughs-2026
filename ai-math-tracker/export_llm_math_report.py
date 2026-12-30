# -*- coding: utf-8 -*-
"""由 data/llm-company-math-news.json 生成 Markdown 调研报告：著名大模型公司数学动态调研_2026-12-30.md。"""
import io, os, json

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
d = json.load(io.open(os.path.join(ROOT, "data", "llm-company-math-news.json"), encoding="utf-8"))
m = d["meta"]

lines = [
    "# 著名大模型公司数学动态全调研（含未达顶级口径条目）",
    "",
    f"> **日期**：{m['date']}　**配套版本**：v2.12.0（网站第 11 标签页「全公司数学动态」）　**数据来源**：{m['purpose']}",
    "",
    "## 一、核心结论（回答「这些公司是不是没有数学突破？」）",
    "",
    "**不是！** 本次专门检索 21 家国内外著名大模型公司与数学 AI 公司，找到 **42 条有可靠来源的数学相关动态**（16 条含开源权重或代码）：",
    "",
    "1. **DeepSeek**：数学工具链传统很深。`DeepSeek-Prover-V2`（2025-04-30 开源 7B/671B Lean 4 证明器）官方 README 报告 miniF2F 88.9%、PutnamBench 49/658；主力推理线（V3.2-Thinking / V4）AIME 2025 达 93.10%，Epoch FrontierMath Tier 4 官方评测 V4.1 Flash 最高 46.3%。另外查证：**DeepSeek R2 从未独立发布**，推理已并入 V3.1/V4 思考模式。",
    "2. **Kimi（月之暗面）**：既有与 Numina 联合开源的 **Kimina-Prover Preview**（Lean 4 miniF2F pass@8192 80.7%，开源 1.5B/7B），也有 **Kimi K3.1 Pro** 在 Epoch FrontierMath T4 跑出 **65.9%** 的高分（国产前列）；另有 k1.5 AIME 77.5 及一条 Erdős #263 被人类否定的开放尝试（已在副榜 T0）。",
    "3. **GLM（智谱 AI）**：有早期 **MathGLM** 算术模型与 **ChatGLM-Math** 自批评训练方法论文；GLM 5.4 在 Epoch FrontierMath T4 官方达 **41.5%**（AIME 第三方约 91.7–92.7%）；主库 R 副榜另列一条「GLM-5.4 拆解黎曼/条件性 Vandiver（个人署名、待核实）」。",
    "4. **Google DeepMind**：数学实力其实极强——AlphaProof（Nature 2025 同行评审）、Gemini Deep Think（IMO 2025 官方认证金牌 35/42，2026-02 起转向研究级数学）、AI Co-Mathematician，Gemini 4 Neon FrontierMath T4 官方 **97.6%**。主榜为 0 主要是其「不宣称 L3/L4 重大突破」的自我纪律，加上手册剔除竞赛/基准/Erdős 清扫；其 58 题全 Lean 清扫已在 R 副榜第 1。",
    "5. **其他重要补漏发现**：",
    "   - **面壁智能 MiniCPM5-15B-A2.5B**（仅激活 2.5B 的端侧模型）：2026-12-04 科技日报报道获 2026 CMO 123/126 官方金牌认定 + IMO 2026 金牌线（竞赛口径剔除）。",
    "   - **Mistral AI Leanstral / Leanstral 1.5**：Apache 2.0 开源的 Lean 4 证明模型（miniF2F 100%、PutnamBench 587/672、证明 AVL 树复杂度），此前主库完全未记。",
    "   - **字节 Seed Prover 1.5**：IMO 2025 前 5 题 16.5 小时 Lean 可编译证明（折合 35/42）、Putnam 形式化 88%（竞赛形式化口径）。",
    "   - **Meta 品牌切换**：Llama 5 未发布，但 2026 年 Muse 系列模型（Muse Wonder）在 Epoch FrontierMath T4 官方评测达 **70.7%**，容易被「Llama 没更新」的表象掩盖。",
    "   - **Amazon Ergo**：2026-12-02 Epoch FrontierMath T4 官方 **51.2%**，此前数学 AI 讨论几乎未提及。",
    "",
    "## 二、口径与标记说明",
    "",
    f"- {m['scope_rule']}",
    f"- **AIHOT 检索情况**：{m['aihot_note']}",
    f"- **FrontierMath 基准局限**：{m['t4_caveat']}",
    "- 所有条目按 7 类标记：" + "、".join(f"**{c}**（{m['cat_counts'].get(c,0)} 条）" for c in d["categories"]) + "。",
    "",
    "## 三、21 家公司数学动态一览矩阵",
    "",
    "| 公司 / 机构 | 地区 | 一句话判断 | 代表项目 / 模型 | 为什么主榜为 0 或很少 | FrontierMath T4 最佳（官方） |",
    "|---|---|---|---|---|---|",
]
for c in d["companies"]:
    t4 = f"{c['t4_best']}%（{c['t4_model']}）" if c["t4_best"] is not None else "—（未在该表）"
    lines.append(f"| {c['name']} | {c['region']} | {c['verdict']} | {c['key_assets']} | {c['why_not_main']} | {t4} |")

lines += ["", "## 四、逐条明细（按 7 类标记分组，附来源与不计入原因）", ""]
for cat in d["categories"]:
    sub = [it for it in d["items"] if it["category"] == cat]
    lines.append(f"### {cat}（{len(sub)} 条）")
    lines.append("")
    for it in sub:
        links = " · ".join(f"[{l['label']}]({l['url']})" for l in it["links"])
        lines.append(f"#### [{it['id']}] {it['company']} · {it['date']}：{it['title']}")
        lines.append(f"- **标记**：{it['top_level']}　|　**开源**：{it['oss']}　|　**状态**：{it['status']}")
        lines.append(f"- **事实摘要**：{it['summary']}")
        lines.append(f"- **为何未进顶级主榜**：{it['exclude_reason']}")
        lines.append(f"- **关联**：{it['related']}　|　**来源**：{links}")
        lines.append("")

out = os.path.join(ROOT, "著名大模型公司数学动态调研_2026-12-30.md")
with io.open(out, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(lines))
print("wrote", out, "chars", sum(len(x) for x in lines))
