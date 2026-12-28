# -*- coding: utf-8 -*-
"""
update_1228_pm.py — 2026-12-28 午间一手核验增补（口径与榜单不变）：
  - #79 / #49：以 Michael Rubinstein（UWaterloo）独立核验一手页面取代自媒体转述
    「Rubinstein 0 报错 / Sutherland 70/88 待独立核实」；维持 T2.6（是否升 T3 待大罗确认）
  - #61：补入 Sutherland 12-16「further theorems」核验页一手细节（62 条未公布定理 / 60 条 480 项检查）
  - 数据源仍是 top-claims-84.json（不新增事件行）；同步刷新 .csv
输出：data/top-claims-84.json/.csv
"""
import io, os, json, csv

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
DATA = os.path.join(ROOT, "data")

rows = json.load(io.open(os.path.join(DATA, "top-claims-84.json"), encoding="utf-8"))
assert len(rows) == 84
by = {r["序号"]: r for r in rows}

# ---- #79 强 BSD：补入 Rubinstein 一手独立核验 ----
r79 = by[79]
old = "自媒体称 Rubinstein 0 报错编译、Sutherland 70/88 检查通过，暂无主流权威媒体独立核实"
assert old in r79["口径与证据说明"]
r79["口径与证据说明"] = r79["口径与证据说明"].replace(old, (
    "12-28 已由 Michael Rubinstein（UWaterloo）一手核验页证实独立编译："
    "检查 commit 0364b3e0（PR #11，12-27 07:10:01 UTC 合并），Lean v4.34.1 + Mathlib d13f23b7；"
    "11 个 Comparator 挑战依赖 18,108 模块 / 3,580,522 行 / 138 MB（仅 Mathlib + Lean）；"
    "静态扫描 0 axiom / 0 native_decide / 0 implemented_by / 0 unsafe / 0 admit tactic，"
    "sorry 仅 11 个挑战文件各 1 处；18,108/18,108 模块编译 0 错误；"
    "11 条定理 #print axioms 仅三条标准公理（0 非标准公理、0 sorryAx）；"
    "独立核 nanoda / conron / conleche 接受 11 GB proof export；"
    "截至 12-28 02:28 UTC 后检进度 80.2%（leanchecker replay 18,083/18,108、"
    "Comparator 2/11、内核检查 3/6、0 内核拒绝，预计 12–24+ 小时完成全部重活）；"
    "Gemini + 2 个 Claude 会话辅助命题保真初审未发现空洞命题/退化见证/归一化错误，"
    "但 #9 MonodromyIndependence 窄于 387.md 简述、#11 KatoMainConjecture 需专家人工复核；"
    "Rubinstein 明确「定义是否匹配预期数学对象仍是独立的人类任务」。"
    "自媒体流传的「Sutherland 70/88」仍无一手页面佐证，不采纳为事实；"
    "本库按大罗 Lean 完成规则维持 T2.6（0.70），是否据此升 T3 留待大罗确认，不擅自改口径"
))
r79["来源"] += ("；www.math.uwaterloo.ca/~mrubinst/openai_bsd/；"
                "mrubinst.github.io/openai-bsd-lean-check/；github.com/mrubinst/openai-bsd-lean-check")

# ---- #49 BSD：把「待独立核实」指向 #79 一手核验 ----
r49 = by[49]
old49 = "Rubinstein「0 报错」/ Sutherland「70/88」仅自媒体表述待独立核实；"
assert old49 in r49["口径与证据说明"]
r49["口径与证据说明"] = r49["口径与证据说明"].replace(
    old49,
    "Rubinstein 12-28 一手独立核验（18,108 模块 0 报错编译、仅三条标准公理）详见 #79；"
    "自媒体「Sutherland 70/88」仍无一手佐证，不采纳；"
)

# ---- #61 Sutherland further theorems：补一手核验页细节 ----
r61 = by[61]
add61 = ("；12-16 Sutherland 一手核验页（with Claude Code）：除 41 条公布命题外，源码 README 另列 62 条未宣布定理，"
         "其中 2 条 Artin L 函数条件版未单独核验，其余 60 条按 Mathlib 独立命题重写后各跑 8 项独立验证、"
         "480 项机器检查全过，仅用三条标准公理；用 Claude Code 还原 28 万余条编码标识符、命名 2193 个核心声明；"
         "41 条主命题仅 2 条（有理数 abc 不等式、扩展黎曼猜想）与外部 Formal Conjectures 题库对上号；"
         "独立核 nanoda 4 线程在 3 条定理栈溢出、改单线程后通过；含广中平祐奇点消解（已知定理，10/56 证明文件用作工具）"
         "与费马大定理推广情形；Sutherland 明确「命题是否就是数学家心里那个猜想是另一个问题」；"
         "12-27 新智元/智源社区据此讨论「AI 证明产能超过人类阅读速度」")
if "480 项机器检查" not in r61["口径与证据说明"]:
    r61["口径与证据说明"] += add61
r61["来源"] += ("；math.mit.edu/~drew/alpoge-anon-claude/further/；"
                "math.mit.edu/~drew/alpoge-anon-claude/；hub.baai.ac.cn/view/61145")

with io.open(os.path.join(DATA, "top-claims-84.json"), "w", encoding="utf-8") as f:
    json.dump(rows, f, ensure_ascii=False, indent=1)
cols = list(rows[0].keys())
with io.open(os.path.join(DATA, "top-claims-84.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(cols)
    for r in rows:
        w.writerow([r.get(c, "") for c in cols])
print("claims:", len(rows), "| main:", sum(1 for r in rows if str(r["是否计入主口径"]).startswith("是")),
      "| refuted:", sum(r["否定撤回数(件)"] for r in rows))
