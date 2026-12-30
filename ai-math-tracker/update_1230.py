# -*- coding: utf-8 -*-
"""
update_1230.py — 2026-12-30 巡检（12-28 午间 ~ 12-30 下午）：
  - 顶级问题库 84 → 86 条：
    #85 匿名 constantterm/gln 数域 GL_n 朗兰兹互反 + 大黎曼等 29 项（不入公司榜）
    #86 北大刘济豪函数域全局朗兰兹互反与函子性（人类对照 / AI 辅助，不入公司榜）
  - #79 / #49 强 BSD：Rubinstein 12-30 04:00 UTC 独立核验全部完成（2-patch tree 100%）
读取：data/top-claims-84.json
输出：data/top-claims-86.json / .csv（并删除旧 84 文件）
"""
import io, os, json, csv

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
DATA = os.path.join(ROOT, "data")

rows = json.load(io.open(os.path.join(DATA, "top-claims-84.json"), encoding="utf-8"))
assert len(rows) == 84
by = {r["序号"]: r for r in rows}

# ---- #79 / #49：Rubinstein 强 BSD 独立核验全部完成 ----
r79 = by[79]
old = "截至 12-28 02:28 UTC 后检进度 80.2%（leanchecker replay 18,083/18,108、Comparator 2/11、内核检查 3/6、0 内核拒绝，预计 12–24+ 小时完成全部重活）"
assert old in r79["口径与证据说明"]
r79["口径与证据说明"] = r79["口径与证据说明"].replace(old, (
    "截至 12-30 04:00 UTC 核验已完成：发布版 commit 0364b3e0 编译 18,108/18,108 模块 0 错误、"
    "11 定理仅三条标准公理、11/11 挑战/解导出对通过 con-ron 与 con-leche v4.37.1 --compare、"
    "replay 18,085/18,108（0 拒绝）、官方 Comparator 2/11、合并导出 3/6 内核通过；"
    "另在隔离的 2-patch 验证树（0364b3e0 + 2 个作者 opacity 补丁，仅 6 个证明文件、0 挑战文件改动、0 新公理）"
    "达成 100%：18,108/18,108 replay、10/10 Comparator（+未变的 MonodromyIndependence = 11/11）、"
    "10/10 con-ron/con-leche --compare、10/10 nanoda_bin、10/10 paranoid、6/6 合并内核（含 lean4lean v4.34）"
))
r79["口径与证据说明"] = r79["口径与证据说明"].replace(
    "本库按大罗 Lean 完成规则维持 T2.6（0.70），是否据此升 T3 留待大罗确认，不擅自改口径",
    "本库按大罗 Lean 完成规则维持 T2.6（0.70）；机器侧独立核验已全部完成，是否据此升 T3 仍留待大罗确认，不擅自改口径"
)
r49 = by[49]
r49["口径与证据说明"] = r49["口径与证据说明"].replace(
    "Rubinstein 12-28 一手独立核验（18,108 模块 0 报错编译、仅三条标准公理）详见 #79",
    "Rubinstein 12-30 一手独立核验全部完成（2-patch 树 100%：18,108 模块 replay、11/11 Comparator、6/6 内核）详见 #79"
)

NEW = [
    {
        "序号": 85, "月份": "2026-12", "国内外": "国外",
        "主体/机构": "匿名开发者 constantterm（疑似 Levent Alpöge / Anthropic，未认领）",
        "公开未证明问题": "数域上 GL_n 朗兰兹互反与函子性 + 大黎曼假设、Ramanujan–Selberg、Fontaine–Mazur 等 29 项主定理",
        "宣称数量(题)": 29, "状态": "S2 待核验（Sutherland 8 项检查 5 通过、1 运行、2 无结论、0 拒绝）",
        "否定撤回数(件)": 0, "否定方": "", "宣称到否定间隔(天)": "",
        "口径": "12-28/29 匿名 GitHub 仓库 constantterm/gln（commit 2e2c0bfd，约 100 GB、129,496 个 Lean 文件 / 18,164,373 行，Lean v4.34.1 + Mathlib v4.34.1）以 Challenge.lean 列出 29 条 Results 主定理 + 3,829 条辅助声明（共 3,858 条），涵盖数域 GL_n 朗兰兹互反、Ramanujan–Selberg、标准与配对大黎曼假设、动机黎曼与自守性、阿贝尔簇 Fontaine–Mazur、Hasse–Weil 等；README 日期 12/25/66–12/25/26；仓库唯一注释提及「Alpöge–Anonymous–Claude」但 Alpöge 与 Anthropic 均未认领，身份仅为推测。MIT Sutherland 12-29 15:31 UTC 独立核验页：8 项检查 5 通过（challenge export、con-leche --compare、Lean paranoid、nanoda、con-leche）、1 项 comparator 仍在运行、2 项 con-ron 因 export 过大无结论（99.7 GB / 1,714,615,667 行，已接受前 69% 声明，非拒绝），0 拒绝；构建时删去 5 行需 doc comment 的指令（0 声明变更）、构建阶段关闭 LEAN_ABORT_ON_PANIC（导出阶段开启，942 条 simp PANIC 来自 Lean 自身 simproc 调度器）；Sutherland 明确「所检为作者挑战文件中的命题，其是否贴合名称所示是另一个问题，本检查不回答」。完整朗兰兹纲领还涉及任意连通约化群，本批仅 GL_n 核心部分；虽属顶级开放问题，因主体匿名、未确认公司归属，不计入任何公司能力榜分数",
        "来源": "github.com/constantterm/gln；math.mit.edu/~drew/gln/；www.scientificamerican.com/article/was-maths-grand-unified-theory-just-solved-by-ai/；eu.36kr.com/zh/p/4133998805018114；in.mashable.com/tech/117779/was-a-grand-unified-theory-of-mathematics-just-anonymously-uploaded-to-github",
        "是否计入主口径": "是（匿名主体，不入公司榜）", "数据类型": "主口径",
    },
    {
        "序号": 86, "月份": "2026-12", "国内外": "国内",
        "主体/机构": "北京大学 刘济豪（人类主导 + AI 生成初稿）",
        "公开未证明问题": "函数域上全局朗兰兹函子性与拟分裂约化群互反猜想（396 页 v2 手稿）",
        "宣称数量(题)": 1, "状态": "S2 待核验（机器验证 ✓、人类核验 ✗）",
        "否定撤回数(件)": 0, "否定方": "", "宣称到否定间隔(天)": "",
        "口径": "liuxiv:2612.0205：v1 2026-12-28 08:49 UTC（2596 页）→ v2 12-29 09:11 UTC（重写为更短完整证明，396 页）；声明证明所有全局函数域上的朗兰兹函子性猜想（所有非分歧位具预期 Satake 参数），由 V. Lafforgue 工作归约为对任意特征下全部拟分裂约化群的互反性；作者页标注初稿由 AI 系统从人类给出的问题、想法与提示写成，Agent 系统 Danus_v6.3 + Claude Code、底座 GPT 6.3-Astra / Opus 5.6、写作 Opus 5.6；机器验证 ✓、人类核验 ✗、星级 ★★★；署名仅为定稿前临时引用，欢迎人类核验与忠实形式化合作。作「人类数学家引导 + 公开商业模型」的国内对照，非公司官方宣称，不计入公司能力榜",
        "来源": "jihaoliu.org/abs/2612.0205/；jihaoliu.org/pdf/2612.0205.pdf；eu.36kr.com/zh/p/4133998805018114",
        "是否计入主口径": "否（个人/人类对照）", "数据类型": "旁证",
    },
]
for n in NEW:
    rows.append({
        "序号": n["序号"], "月份": n["月份"], "国内外": n["国内外"], "主体/机构": n["主体/机构"],
        "公开未证明问题": n["公开未证明问题"], "宣称数量(题)": n["宣称数量(题)"], "状态": n["状态"],
        "否定撤回数(件)": n["否定撤回数(件)"], "否定方": n["否定方"], "宣称到否定间隔(天)": n["宣称到否定间隔(天)"],
        "口径与证据说明": n["口径"], "来源": n["来源"], "是否计入主口径": n["是否计入主口径"], "数据类型": n["数据类型"],
    })

assert len(rows) == 86
with io.open(os.path.join(DATA, "top-claims-86.json"), "w", encoding="utf-8") as f:
    json.dump(rows, f, ensure_ascii=False, indent=1)
cols = list(rows[0].keys())
with io.open(os.path.join(DATA, "top-claims-86.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(cols)
    for r in rows:
        w.writerow([r.get(c, "") for c in cols])
for ext in ("json", "csv"):
    old_p = os.path.join(DATA, "top-claims-84." + ext)
    if os.path.exists(old_p):
        os.remove(old_p)
print("claims:", len(rows), "| main:", sum(1 for r in rows if str(r["是否计入主口径"]).startswith("是")),
      "| refuted:", sum(r["否定撤回数(件)"] for r in rows),
      "| region:", {k: sum(1 for r in rows if r["国内外"] == k) for k in ("国外", "国内")})
