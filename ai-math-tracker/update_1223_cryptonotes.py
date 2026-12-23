# -*- coding: utf-8 -*-
"""
update_1223_cryptonotes.py — 2026-12-23 二次更新：
Anthropic crypto-notes（12-22，222 篇 Claude 署名研究笔记）入库
  - 顶级问题库 67 → 76 条：+1 批量行（#68）+8 条可点名数学成果（#69–#76）
  - 未解问题库 L1-03（P vs NP）最佳进展补注
输入：data/top-claims-67.json、data/unsolved-problems-62.json
输出：data/top-claims-76.json/.csv、data/unsolved-problems-62.json/.csv（原位更新）
"""
import io, os, json, csv

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
DATA = os.path.join(ROOT, "data")

rows = json.load(io.open(os.path.join(DATA, "top-claims-67.json"), encoding="utf-8"))
assert len(rows) == 67

GH = "github.com/anthropics/crypto-notes/blob/main/notes/"

NEW = [
    {
        "序号": 68, "月份": "2026-12", "国内外": "国外", "主体/机构": "Anthropic（Claude）",
        "公开未证明问题": "crypto-notes：222 篇研究笔记批量发布（密码学为主，兼复杂性 / 组合 / 拓扑 / 几何 / 量子信息）",
        "宣称数量": 0, "状态": "批量层单列", "否定撤回数": 0, "否定方": "", "间隔": "",
        "口径": "12-22 单次 Initial release（作者署名 Claude，MIT / CC0 双许可，不收 PR / Issue）；编号 000001–000222；含 Lean 目录；至少 6 项与独立研究路线重合（#140 与 PSI 11-06、#139 与 OpenAI 矩阵乘法工作、#142 MacManus–Vankov、#178 Hajiaghayi–JafariRaviz、#217 Wang–Zhang、#220 Berta–Fanizza–Fraser）；222 篇笔记 ≠ 222 篇同行评审论文；市场反应：BTC +7%、ZEC +22%~30%",
        "来源": "github.com/anthropics/crypto-notes；36kr.com/p/4124026159157257；aiweekly.co；bitcoinmagazine.com",
        "计入": "否（批量层）", "类型": "批量层",
    },
    {
        "序号": 69, "月份": "2026-12", "国内外": "国外", "主体/机构": "Anthropic（Claude）",
        "公开未证明问题": "柯尔莫哥洛夫猜想反例（#139）：P 中存在问题需要 n(log n)^c 个门",
        "宣称数量": 1, "状态": "S2 待核验", "否定撤回数": 0, "否定方": "", "间隔": "",
        "口径": "附 Lean 证明；任意深度、任意二元门成立，量子电路同样成立；与 OpenAI 矩阵乘法指数工作独立；学界尚未独立复检",
        "来源": GH + "000139-p-needs-superlinear-circuits/README.md",
        "计入": "是", "类型": "主口径",
    },
    {
        "序号": 70, "月份": "2026-12", "国内外": "国外", "主体/机构": "Anthropic（Claude）",
        "公开未证明问题": "四维球面识别不可判定（#142）：拓扑与光滑两版本均无算法",
        "宣称数量": 1, "状态": "S2 待核验", "否定撤回数": 0, "否定方": "", "间隔": "",
        "口径": "Lean 证明全部定理；拓扑版本 MacManus–Vankov 另路得出同结论；维数 ≥5 为 Novikov 经典结果",
        "来源": GH + "000142-four-sphere-recognition-undecidable/README.md",
        "计入": "是", "类型": "主口径",
    },
    {
        "序号": 71, "月份": "2026-12", "国内外": "国外", "主体/机构": "Anthropic（Claude）",
        "公开未证明问题": "加法基猜想（#213，1992，Jaeger–Linial–Payan–Tarsi）：2(p−1) 个基即可",
        "宣称数量": 1, "状态": "S2 待核验", "否定撤回数": 0, "否定方": "", "间隔": "",
        "口径": "3 页证明 + Lean；素数幂 q 同样成立；p=3 由 Yu 近期解决；Alon–Linial–Meshulam 上界 O(p log n)",
        "来源": GH + "000213-additive-basis-conjecture-proof/README.md",
        "计入": "是", "类型": "主口径",
    },
    {
        "序号": 72, "月份": "2026-12", "国内外": "国外", "主体/机构": "Anthropic（Claude）",
        "公开未证明问题": "非 sofic 双曲群（#193）：Gromov 问题的显式反例（既非剩余有限亦非 sofic）",
        "宣称数量": 1, "状态": "S2 待核验", "否定撤回数": 0, "否定方": "", "间隔": "",
        "口径": "Lean 验证群为双曲且非剩余有限、非 sofic；沿用 OpenAI 2026 非 sofic 群存在性及 Sandhu–Thom、Douglas–Mghirbi 构造但类型不同、独立得到",
        "来源": GH + "000193-non-sofic-hyperbolic-group/README.md",
        "计入": "是", "类型": "主口径",
    },
    {
        "序号": 73, "月份": "2026-12", "国内外": "国外", "主体/机构": "Anthropic（Claude）",
        "公开未证明问题": "Aaronson–Ambainis 猜想证明（#140，2009）：O(T^5) 经典查询模拟量子算法",
        "宣称数量": 1, "状态": "S2 待核验", "否定撤回数": 0, "否定方": "", "间隔": "",
        "口径": "约 4 页证明 + Lean；上界由 O(T^6) 改进到 O(T^5)；PSI 11-06 曾宣布另一路证明并通过 Lean",
        "来源": GH + "000140-aaronson-ambainis-proof/README.md",
        "计入": "是（放宽口径）", "类型": "主口径",
    },
    {
        "序号": 74, "月份": "2026-12", "国内外": "国外", "主体/机构": "Anthropic（Claude）",
        "公开未证明问题": "超立方体切割下界（#217，1971）：≥ c·n/log n 个超平面",
        "宣称数量": 1, "状态": "S2 待核验", "否定撤回数": 0, "否定方": "", "间隔": "",
        "口径": "Lean；Wang–Zhang 同期证得 n/log n 界；此前下界约 n^0.68，最好构造约 4n/5",
        "来源": GH + "000217-hypercube-slicing-lower-bound/README.md",
        "计入": "是（放宽口径）", "类型": "主口径",
    },
    {
        "序号": 75, "月份": "2026-12", "国内外": "国外", "主体/机构": "Anthropic（Claude）",
        "公开未证明问题": "List 1-2-3 猜想（#214，Bartnicki–Grytczuk–Niwczyk）：三元实数列表",
        "宣称数量": 1, "状态": "S2 待核验", "否定撤回数": 0, "否定方": "", "间隔": "",
        "口径": "Lean；归约到非零积和式矩阵定理；1-2-3 猜想本身已是 Keusch 定理、五元列表为 Zhu 结果",
        "来源": GH + "000214-list-1-2-3-conjecture/README.md",
        "计入": "是（放宽口径）", "类型": "主口径",
    },
    {
        "序号": 76, "月份": "2026-12", "国内外": "国外", "主体/机构": "Anthropic（Claude）",
        "公开未证明问题": "量子熵不等式（#220，Pippenger 2003）：28 个有限维系统的线性熵不等式不由基本不等式推出",
        "宣称数量": 1, "状态": "S2 待核验", "否定撤回数": 0, "否定方": "", "间隔": "",
        "口径": "Lean；Berta–Fanizza–Fraser 已宣布 5 系统更强结果（独立）；Linden–Winter 曾对受限态给出",
        "来源": GH + "000220-quantum-entropy-new-inequality/README.md",
        "计入": "是（放宽口径）", "类型": "主口径",
    },
]

for n in NEW:
    rows.append({
        "序号": n["序号"], "月份": n["月份"], "国内外": n["国内外"], "主体/机构": n["主体/机构"],
        "公开未证明问题": n["公开未证明问题"], "宣称数量(题)": n["宣称数量"], "状态": n["状态"],
        "否定撤回数(件)": n["否定撤回数"], "否定方": n["否定方"], "宣称到否定间隔(天)": n["间隔"],
        "口径与证据说明": n["口径"], "来源": n["来源"], "是否计入主口径": n["计入"], "数据类型": n["类型"],
    })

with io.open(os.path.join(DATA, "top-claims-76.json"), "w", encoding="utf-8") as f:
    json.dump(rows, f, ensure_ascii=False, indent=1)
cols = list(rows[0].keys())
with io.open(os.path.join(DATA, "top-claims-76.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(cols)
    for r in rows:
        w.writerow([r.get(c, "") for c in cols])

main_n = sum(1 for r in rows if str(r["是否计入主口径"]).startswith("是"))
ref_n = sum(r["否定撤回数(件)"] for r in rows)
print("claims rows:", len(rows), "| main:", main_n, "| refuted:", ref_n,
      "| foreign/domestic:", sum(1 for r in rows if r["国内外"] == "国外"), "/",
      sum(1 for r in rows if r["国内外"] == "国内"))

# ---- 未解问题库 L1-03 最佳进展补注 ----
up = json.load(io.open(os.path.join(DATA, "unsolved-problems-62.json"), encoding="utf-8"))
u = {r["编号"]: r for r in up}
u["L1-03"]["最佳进展与难点"] = (
    "无完整宣称；natural proofs 等障碍排除多类路线；2026-10/11 ETH 被证伪、Valiant VP≠VNP 双方宣称；"
    "2026-12-22 Anthropic crypto-notes #139 宣称 P 需 n(log n)^c 门（否定柯尔莫哥洛夫猜想，附 Lean），"
    "属 P 内问题的下界，未触及 NP；均未直接解决 P vs NP"
)
with io.open(os.path.join(DATA, "unsolved-problems-62.json"), "w", encoding="utf-8") as f:
    json.dump(up, f, ensure_ascii=False, indent=1)
with io.open(os.path.join(DATA, "unsolved-problems-62.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(cols_u := list(up[0].keys()))
    for r in up:
        w.writerow([r.get(c, "") for c in cols_u])
print("unsolved rows:", len(up), "(L1-03 updated)")
