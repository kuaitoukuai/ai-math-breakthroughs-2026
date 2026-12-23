# -*- coding: utf-8 -*-
"""
update_claims_1223.py — 2026-12-23 更新：顶级问题库 53 → 67 条（新增 14 条 + 更新 6 条状态/说明），
并同步未解问题库 L1 千禧年条目进展。
输出：data/top-claims-67.json / .csv、data/unsolved-problems-62.json / .csv
"""
import io, os, json, csv

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
DATA = os.path.join(ROOT, "data")

rows = json.load(io.open(os.path.join(DATA, "top-claims-53.json"), encoding="utf-8"))
by_id = {r["序号"]: r for r in rows}

# ---- 更新已有条目 ----
by_id[7]["口径与证据说明"] += ("；9-11 克雷声明「似乎已被解决」但程序不急于求成；克雷问题陈述（Fefferman）列 A–D 四种回答"
                           "（C/D 允许光滑外力）；Alpöge/Buckmaster 11-20 另提无外力版本（见另条）")
by_id[10]["口径与证据说明"] += ("；10-26 公布《The Exponential Time Hypothesis is False》67 页（10-16 文本、10-17 Lean），"
                            "请 Impagliazzo / Paturi / Williams 牵头独立核查（10-27 公开信：愿意核查 ≠ 背书）；"
                            "Fortnow 10-28 称 ETH 已站不住；Anthropic 10-27 亦独立公布同结论（见另条）")
by_id[10]["来源"] += "；cloud.kepuchina.cn 7531923213754634240；news.qq.com/rain/a/20261221A02B7E00"
by_id[12]["口径与证据说明"] += "；11-21 Sutherland：175,187 模块编译通过（两套独立内核）；11-22 Lean/Mathlib 社区联合声明"
by_id[14]["口径与证据说明"] += "；12-16 Sutherland 重命名整理版公开，另整理出 62 条此前未列定理"
by_id[29]["状态"] = "S2 待核验（存在性部分 11-09 获 Gross 主持独立委员会背书）"
by_id[29]["口径与证据说明"] += "；11 月公开材料并获首份独立评估；质量间隙仍开放"
by_id[49]["口径与证据说明"] += ("；Sutherland 终版：48 项检查全过（6 组命题），19,775 模块 / 约 294 万行 Lean"
                            "（BSD 单独 14,694 模块 / 约 209 万行），仅三条标准公理；另提取 Tate 猜想特例与椭圆曲线 RH 形式化；"
                            "同批另含 Tate–Shafarevich 有限性、函数域完整 BSD 公式")

# ---- 新增 14 条（54-67） ----
NEW = [
    {"序号": 54, "月份": "2026-10", "国内外": "国外", "主体/机构": "OpenAI", "公开未证明问题": "霍奇猜想（CM 阿贝尔簇特殊情形，部分结果）", "宣称数量": 1, "状态": "S2 待核验（部分）", "否定撤回数": 0, "否定方": "", "间隔": 0, "口径": "10 月批次中的特殊情形；一般霍奇猜想仍开放；同批 722 篇中 3 篇霍奇相关手稿 10-07 撤回", "来源": "DataCamp 2026-12；知识分子 thepaper.cn/newsDetail_forward_34753822；澎湃 2026-12-21", "计入": "是（部分情形）", "类型": "主口径"},
    {"序号": 55, "月份": "2026-10", "国内外": "国外", "主体/机构": "Anthropic（Claude）", "公开未证明问题": "指数时间假设（ETH）证伪：《A 2^o(n) Time Algorithm for 3-SAT》", "宣称数量": 1, "状态": "S2 待核验", "否定撤回数": 0, "否定方": "", "间隔": 0, "口径": "核心算法由内部研究模型 10-16 无人类输入找到；论文作者栏署「Claude (Anthropic)」；与 OpenAI（10-26）同日不同报告、结论一致；未同行评审", "来源": "news.qq.com/rain/a/20261221A02B7E00；cloud.kepuchina.cn 2026-12-21", "计入": "是", "类型": "主口径"},
    {"序号": 56, "月份": "2026-11", "国内外": "国外", "主体/机构": "Anthropic（Alpöge + Buckmaster）", "公开未证明问题": "三维纳维–斯托克斯方程无外力有限时间爆破（79 页 + Lean；普通与周期空间）", "宣称数量": 1, "状态": "S2 待核验", "否定撤回数": 0, "否定方": "", "间隔": 0, "口径": "号称补上 9 月 OpenAI「光滑外力」的漏洞；陶哲轩：策略清楚、需规范文本；关键数值证书未公开、Lean 包未重建；克雷问题陈述列 A–D 四种回答（C/D 允许光滑外力）", "来源": "量子位 2026-11-22（163 LCBI8LBO0511DSSR）；科学美国人 2026-11-20", "计入": "是", "类型": "主口径"},
    {"序号": 57, "月份": "2026-11", "国内外": "国外", "主体/机构": "Anthropic（Claude）", "公开未证明问题": "瓦利安特猜想（Valiant's Conjecture，1979，VP ≠ VNP）", "宣称数量": 1, "状态": "S2 待核验", "否定撤回数": 0, "否定方": "", "间隔": 0, "口径": "配音形式化证明；同日 OpenAI 亦公布同类证明；未同行评审", "来源": "news.qq.com/rain/a/20261221A02B7E00", "计入": "是", "类型": "主口径"},
    {"序号": 58, "月份": "2026-11", "国内外": "国外", "主体/机构": "OpenAI", "公开未证明问题": "瓦利安特猜想（Valiant's Conjecture，VP ≠ VNP；11-06 取得、11-24 再发 9 篇扩展）", "宣称数量": 1, "状态": "S2 待核验", "否定撤回数": 0, "否定方": "", "间隔": 0, "口径": "11-23 公布；11-24 再发 9 篇，其中 2 篇扩展该证明", "来源": "news.qq.com/rain/a/20261221A02B7E00", "计入": "是", "类型": "主口径"},
    {"序号": 59, "月份": "2026-11", "国内外": "国外", "主体/机构": "人类数学家 Alessandro Maria Masullo（AMS 主席 Ravi Vakil 公开；注明无 AI）", "公开未证明问题": "广义黎曼猜想《素数的音乐》940 页草稿（耗时 12 年）", "宣称数量": 1, "状态": "人工草稿（公开约 8 小时后被报问题）", "否定撤回数": 0, "否定方": "", "间隔": 0, "口径": "人类对照：与 AI 同日交锋；Vakil：所有问题解决前不被接受；多研究者借助不同 AI 报出问题", "来源": "量子位 2026-11-22（news.qq.com/rain/a/20261122A07AB100）", "计入": "否（人类对照）", "类型": "旁证"},
    {"序号": 60, "月份": "2026-12", "国内外": "国外", "主体/机构": "数学与 AI 咨询小组（AGMAI）", "公开未证明问题": "声明批评 Anthropic 发布方式（敦促公开未混淆源码与自然语言证明）", "宣称数量": 0, "状态": "社区事件", "否定撤回数": 0, "否定方": "", "间隔": 0, "口径": "Gowers、海雷尔、威滕等菲尔兹奖得主参与；未点名 Alpöge、未呼吁抵制", "来源": "thepaper.cn/newsDetail_forward_34751209", "计入": "否（社区事件）", "类型": "社区背景"},
    {"序号": 61, "月份": "2026-12", "国内外": "国外", "主体/机构": "数学界（MIT Sutherland）", "公开未证明问题": "Alpöge 41 项重命名整理版通过形式化；另整理出 62 条此前未列定理", "宣称数量": 0, "状态": "社区事件", "否定撤回数": 0, "否定方": "", "间隔": 0, "口径": "代码曾被系统性替换为无意义名称（如 w072955.w765667），重命名整理后公开", "来源": "thepaper.cn/newsDetail_forward_34751209", "计入": "否（社区事件）", "类型": "社区背景"},
    {"序号": 62, "月份": "2026-12", "国内外": "国外", "主体/机构": "数学界（Lozano-Robledo 发起公开信）", "公开未证明问题": "424 人联署谴责 Alpöge 发布方式（代码混淆 / 未解释思路 / 归功等）", "宣称数量": 0, "状态": "社区事件", "否定撤回数": 0, "否定方": "", "间隔": 0, "口径": "争议主要针对发布方式而非数学结论；Deane Yang、Coskunuzer 等部分数学家有辩护", "来源": "thepaper.cn/newsDetail_forward_34751209", "计入": "否（社区事件）", "类型": "社区背景"},
    {"序号": 63, "月份": "2026-12", "国内外": "国外", "主体/机构": "美国《科学》杂志", "公开未证明问题": "2026 年度十大科学突破：AI 变革数学研究评为「年度头号突破」", "宣称数量": 0, "状态": "社区事件", "否定撤回数": 0, "否定方": "", "间隔": 0, "口径": "同期指出：AI 成果面临理解与验证双重挑战；陶哲轩：AI 像「没有窗户的直升机」", "来源": "news.sciencenet.cn/sbhtmlnews/2026/12/392548.shtm；finance.sina.com.cn/roll/2026-12-21/doc-inkewkkt7654300.shtml", "计入": "否（社区事件）", "类型": "社区背景"},
    {"序号": 64, "月份": "2026-12", "国内外": "国外", "主体/机构": "数学界（MIT Sutherland）", "公开未证明问题": "BSD 独立核验终版：48 项检查全过（6 组命题）；19,775 模块 / 约 294 万行 Lean（BSD 单独 14,694 模块 / 约 209 万行）；仅三条标准公理", "宣称数量": 0, "状态": "社区事件", "否定撤回数": 0, "否定方": "", "间隔": 0, "口径": "另从中提取 Tate 猜想特例与椭圆曲线 RH 形式化；机检通过 ≠ 同行评审", "来源": "ainowstoday.net；datacamp.com/zh/blog/openai-claims-proof-birch-and-swinnerton-dyer", "计入": "否（社区事件）", "类型": "社区背景"},
    {"序号": 65, "月份": "2026-12", "国内外": "国外", "主体/机构": "数学界（UIUC Deniz Genlik；The Verge）", "公开未证明问题": "数学家要求 OpenAI & Anthropic 公开解释证明；邀 Altman 到代数几何研讨会讲 BSD 被婉拒", "宣称数量": 0, "状态": "社区事件", "否定撤回数": 0, "否定方": "", "间隔": 0, "口径": "Altman 称「可能讲不好」；Genlik 放宽条件「派任何能讲的人」；截至 12-23 未获回应", "来源": "theverge.com/ai-artificial-intelligence/1061344；ithome.com/1/046/013.htm", "计入": "否（社区事件）", "类型": "社区背景"},
    {"序号": 66, "月份": "2026-12", "国内外": "国外", "主体/机构": "OpenAI & Anthropic 联合声明", "公开未证明问题": "前沿模型发现现有密码学底层数学弱点（椭圆曲线加密等）；12-08 起限制加密分析用途，近 300 密码学家联名反对", "宣称数量": 0, "状态": "社区事件", "否定撤回数": 0, "否定方": "", "间隔": 0, "口径": "NSA 12-02 发布警报；两家 12-05 联合声明；密码学界反弹（TechCrunch 12-22 综述）", "来源": "techcrunch.com/2026/12/22/are-we-in-the-middle-of-the-next-crypto-war/", "计入": "否（社区事件）", "类型": "社区背景"},
    {"序号": 67, "月份": "2026-10", "国内外": "国外", "主体/机构": "数学界（Impagliazzo / Paturi / Williams 公开信）", "公开未证明问题": "受邀牵头独立核查 OpenAI ETH 证伪（声明：愿意核查 ≠ 为结论背书）", "宣称数量": 0, "状态": "社区事件", "否定撤回数": 0, "否定方": "", "间隔": 0, "口径": "ETH 由 Impagliazzo–Paturi 1999 形式化；相关论文 800+ 篇；Fortnow 10-28：ETH 已站不住（未亲自验证）", "来源": "cloud.kepuchina.cn/newSearch/imgText?id=7531923213754634240", "计入": "否（社区事件）", "类型": "社区背景"},
]

for n in NEW:
    rows.append({
        "序号": n["序号"], "月份": n["月份"], "国内外": n["国内外"], "主体/机构": n["主体/机构"],
        "公开未证明问题": n["公开未证明问题"], "宣称数量(题)": n["宣称数量"], "状态": n["状态"],
        "否定撤回数(件)": n["否定撤回数"], "否定方": n["否定方"], "宣称到否定间隔(天)": n["间隔"],
        "口径与证据说明": n["口径"], "来源": n["来源"], "是否计入主口径": n["计入"], "数据类型": n["类型"],
    })

out = os.path.join(DATA, "top-claims-67.json")
with io.open(out, "w", encoding="utf-8") as f:
    json.dump(rows, f, ensure_ascii=False, indent=1)
cols = list(rows[0].keys())
with io.open(os.path.join(DATA, "top-claims-67.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(cols)
    for r in rows:
        w.writerow([r.get(c, "") for c in cols])
main_n = sum(1 for r in rows if str(r["是否计入主口径"]).startswith("是"))
ref_n = sum(r["否定撤回数(件)"] for r in rows)
print("claims rows:", len(rows), "| main:", main_n, "| refuted:", ref_n,
      "| foreign/domestic:", sum(1 for r in rows if r["国内外"] == "国外"), "/", sum(1 for r in rows if r["国内外"] == "国内"))

# ---- 未解问题库 L1 状态更新（不增删条数） ----
up = json.load(io.open(os.path.join(DATA, "unsolved-problems-62.json"), encoding="utf-8"))
u = {r["编号"]: r for r in up}
u["L1-03"]["最佳进展与难点"] = "无完整宣称；natural proofs 等障碍排除多类路线；2026-10/11 ETH 被证伪、Valiant VP≠VNP 双方宣称，均未直接解决 P vs NP"
u["L1-04"]["最佳进展与难点"] = "除子与低维特例已证；2026-10 OpenAI 称证 CM 阿贝尔簇特殊情形（同批 3 篇 Hodge 相关手稿同日撤回）；一般情形仍开放"
u["L1-05"]["最佳进展与难点"] = "2026 多起爆破宣称：OpenAI 9-08（光滑外力，被指稿码不一致）；Alpöge/Buckmaster 11-20（无外力，数值证书未公开）；CMI 列 Active"
u["L1-06"]["最佳进展与难点"] = "2026-10 OpenAI 证纯 YM 存在性（11-09 获 David Gross 主持独立委员会背书）；质量间隙仍开放"
u["L1-07"]["最佳进展与难点"] = "2026-12-19 OpenAI 896 页宣称覆盖全部秩；Sutherland 12-20 终检 48 项全过（19,775 模块 / 约 294 万行，仅三条标准公理）；未同行评审，CMI 仍列未解"
with io.open(os.path.join(DATA, "unsolved-problems-62.json"), "w", encoding="utf-8") as f:
    json.dump(up, f, ensure_ascii=False, indent=1)
with io.open(os.path.join(DATA, "unsolved-problems-62.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(cols_u := list(up[0].keys()))
    for r in up:
        w.writerow([r.get(c, "") for c in cols_u])
print("unsolved rows:", len(up), "(L1 updates applied)")
