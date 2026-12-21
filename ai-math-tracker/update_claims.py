# -*- coding: utf-8 -*-
"""
update_claims.py — 把 2026-12 最新事件补进顶级问题库（46 → 53 条），并更新几条状态。
输出：data/top-claims-53.json / .csv
"""
import io, os, json, csv

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
DATA = os.path.join(ROOT, "data")

src = os.path.join(DATA, "top-claims-46.json")
with io.open(src, encoding="utf-8") as f:
    rows = json.load(f)

by_id = {r["序号"]: r for r in rows}

# ---- 状态更新 ----
r14 = by_id[14]
r14["状态"] = "S1 已核验（41 命题全过）"
r14["口径与证据说明"] += "；12-14 Sutherland 独立机检 41/41 通过（1458 万行，Claude Code + 多检查器）"

r16 = by_id[16]
r16["宣称数量(题)"] = 65
r16["公开未证明问题"] = "HYM140 开放问题官方口径解出 65 道（Hy4 52 + HyProver 13；含悬置 65 年 Hammer 的 X 射线问题）"
r16["口径与证据说明"] = ("自建 140 道开放问题题库，Hy4 单模型 52 道 + HyProver 协同 13 道 = 官方 65 道；"
                        "GPT-6 Astra 评判 + 人工专家复核；开源权重、416 条轨迹、HyProver；自披露幻觉率 9.5%（约 5 题）；"
                        "官方博客 12-03 称协同数学家已核验整理丘成桐圆周作用猜想与五维 Petty 等距点猜想")
r16["来源"] = "hunyuan.tencent.com/h5/research；view.inews.qq.com 2026-12-04；arex-research.com；凤凰科技 2026-12-04"

r44 = by_id[44]
r44["口径与证据说明"] += "；官方 HyProver 将该结果推广到一般维数与阶弦函数版本"

r45 = by_id[45]
r45["状态"] = "S1 已核验"
r45["口径与证据说明"] += "；腾讯 Hyra 2.0 页面：协同数学家已核验并整理好证明"

r9 = by_id[9]
r9["口径与证据说明"] += "；与 9 个 Erdős 同篇发表于 Science（10-12 同行评审，AlphaProof Nexus）"

# ---- 新增 7 条（序号 47-53） ----
new_rows = [
    {"序号": 47, "月份": "2026-12", "国内外": "国外", "主体/机构": "OpenAI",
     "公开未证明问题": "四维光滑庞加莱猜想（证伪：构造怪四维球面，6 篇手稿）",
     "宣称数量(题)": 1, "状态": "S1 已核验", "否定撤回数(件)": 0, "否定方": "", "宣称到否定间隔(天)": 0,
     "口径与证据说明": "两条路线（Khovanov 同调 + 单极子规范场）；核心引理 Lean 形式化通过；MIT Sutherland 独立核验单个怪球面，确认猜想不成立；「无穷多个怪球面家族」截至 12-21 未全面独立核验",
     "来源": "thepaper.cn/newsDetail_forward_34699708；thepaper.cn/newsDetail_forward_34681670",
     "是否计入主口径": "是", "数据类型": "主口径"},
    {"序号": 48, "月份": "2026-12", "国内外": "国外", "主体/机构": "Anthropic（Alpöge + Claude）",
     "公开未证明问题": "四维光滑庞加莱猜想（独立证伪，11 月中旬完成、12-07 公开）",
     "宣称数量(题)": 1, "状态": "S1 已核验", "否定撤回数(件)": 0, "否定方": "", "宣称到否定间隔(天)": 0,
     "口径与证据说明": "与 OpenAI 同期独立得到；经 Manolescu 等 12-07 公开 Lean 代码/纲要/文字证明；Sutherland 独立核验单个怪球面",
     "来源": "thepaper.cn/newsDetail_forward_34699708；hub.baai.ac.cn/view/60387",
     "是否计入主口径": "是", "数据类型": "主口径"},
    {"序号": 49, "月份": "2026-12", "国内外": "国外", "主体/机构": "OpenAI",
     "公开未证明问题": "BSD 猜想（千禧年，秩猜想；896 页，同批 4 篇 2569 页、23600 个 Lean 文件）",
     "宣称数量(题)": 1, "状态": "S1 已核验", "否定撤回数(件)": 0, "否定方": "", "宣称到否定间隔(天)": 0,
     "口径与证据说明": "Sutherland 12-20 独立检查 8/8、40/40 通过（Claude Code + 隔离机器 + 多检查器）；命题保真与文字证明待社区审阅；克雷仍列未解；同批另宣称所有阿贝尔簇 Sha 有限（606 页）",
     "来源": "news.qq.com/rain/a/20261221A097OH00；ithome.com/html/1044681.htm；finance.sina.com.cn/stock/t/2026-12-20/doc-inkeumtr8183882.shtml",
     "是否计入主口径": "是", "数据类型": "主口径"},
    {"序号": 50, "月份": "2026-12", "国内外": "国外", "主体/机构": "数学界（滑铁卢大学 Michael Rubinstein）",
     "公开未证明问题": "OpenAI 扩展黎曼猜想形式化独立验证（1083 文件 / 约 20 万行，多检查器通过）",
     "宣称数量(题)": 0, "状态": "社区事件", "否定撤回数(件)": 0, "否定方": "", "宣称到否定间隔(天)": 0,
     "口径与证据说明": "用 Claude Code 在滑铁卢大学服务器完成；强调「机检通过 ≠ 命题准确表达原猜想」",
     "来源": "news.qq.com/rain/a/20261213A0C8IQ00",
     "是否计入主口径": "否（社区事件）", "数据类型": "社区背景"},
    {"序号": 51, "月份": "2026-12", "国内外": "国外", "主体/机构": "数学界（MIT Andrew Sutherland）",
     "公开未证明问题": "Anthropic 41 项数论命题形式化独立核验（1458 万行，41/41 全过）",
     "宣称数量(题)": 0, "状态": "社区事件", "否定撤回数(件)": 0, "否定方": "", "宣称到否定间隔(天)": 0,
     "口径与证据说明": "Claude Code + 多独立证明检查器交叉核验；命题保真待确认；同日 Nature 两篇报道",
     "来源": "163.com/dy/article/LE6NNTSH0556I485.html；sohu.com/a/1115077601_122135404",
     "是否计入主口径": "否（社区事件）", "数据类型": "社区背景"},
    {"序号": 52, "月份": "2026-12", "国内外": "国外", "主体/机构": "OpenAI",
     "公开未证明问题": "费马大定理新证法（与 Beal 证明同批，12-14 更新）",
     "宣称数量(题)": 0, "状态": "旁证", "否定撤回数(件)": 0, "否定方": "", "宣称到否定间隔(天)": 0,
     "口径与证据说明": "已证定理的新证明，不计入未解问题；同期 12-14 另公布 Beal 猜想证明",
     "来源": "news.qq.com/rain/a/20261221A07UQY00",
     "是否计入主口径": "否（已证定理）", "数据类型": "旁证"},
    {"序号": 53, "月份": "2026-12", "国内外": "国外", "主体/机构": "数学界（Clay 数学研究所）",
     "公开未证明问题": "就 Alpöge 黎曼猜想宣称发声明：历史性时刻，但人类严格理解需艰难过程",
     "宣称数量(题)": 0, "状态": "社区事件", "否定撤回数(件)": 0, "否定方": "", "宣称到否定间隔(天)": 0,
     "口径与证据说明": "12-02 表示尚未决定是否颁发 100 万美元；规则需发表满两年 + 全球普遍认可；截至 12-20 官网仍列 RH/BSD 为未解",
     "来源": "news.qq.com/rain/a/20261213A0C8IQ00",
     "是否计入主口径": "否（社区事件）", "数据类型": "社区背景"},
]
rows.extend(new_rows)

out = os.path.join(DATA, "top-claims-53.json")
with io.open(out, "w", encoding="utf-8") as f:
    json.dump(rows, f, ensure_ascii=False, indent=1)
cols = list(rows[0].keys())
with io.open(os.path.join(DATA, "top-claims-53.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(cols)
    for r in rows:
        w.writerow([r.get(c, "") for c in cols])

main_n = sum(1 for r in rows if str(r["是否计入主口径"]).startswith("是"))
ref_n = sum(r["否定撤回数(件)"] for r in rows)
print("rows:", len(rows), "main:", main_n, "refuted:", ref_n)
print("foreign:", sum(1 for r in rows if r["国内外"] == "国外"), "domestic:", sum(1 for r in rows if r["国内外"] == "国内"))
