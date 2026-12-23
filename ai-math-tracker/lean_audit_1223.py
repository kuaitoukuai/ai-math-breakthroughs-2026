# -*- coding: utf-8 -*-
"""
lean_audit_1223.py — 2026-12-23 Lean 核验回写：
  - 顶级问题库 #68–#76 的「口径与证据说明」补入 Lean 工程规模 / 0 sorry / 公理声明
输入/输出：data/top-claims-76.json / .csv（原位更新）
"""
import io, os, json, csv

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
DATA = os.path.join(ROOT, "data")

rows = json.load(io.open(os.path.join(DATA, "top-claims-76.json"), encoding="utf-8"))
by = {r["序号"]: r for r in rows}

ADD = {
    68: "；Lean：8 项点名成果各带独立 Lean 4.34.1 工程（合计 546 文件 / 67,936 行；源码扫描 0 sorry / 0 自定义公理；共享库 1,561 文件 / 194,929 行 0 sorry）；#178 图同构以 3 条 CFSG 推论为前提；均未独立编译",
    69: "；Lean 4.34.1 工程 184 文件 / 23,755 行，源码扫描 0 sorry / 0 自定义公理，README 称仅 propext/Classical.choice/Quot.sound（未独立编译）",
    70: "；Lean 4.34.1 工程 123 文件 / 17,763 行，源码扫描 0 sorry，README 称除 3 标准公理外不作假设",
    71: "；Lean 4.34.1 工程 23 文件 / 2,485 行，源码扫描 0 sorry，README 称 Nothing is assumed",
    72: "；Lean 4.34.1 工程 69 文件 / 8,318 行，源码扫描 0 sorry，README 称 assumes nothing",
    73: "；Lean 4.34.1 工程 62 文件 / 6,518 行，源码扫描 0 sorry，README 称 nothing beyond 3 standard axioms",
    74: "；Lean 4.34.1 工程 21 文件 / 1,684 行，源码扫描 0 sorry，README 称 Nothing is assumed",
    75: "；Lean 4.34.1 工程 35 文件 / 3,427 行，源码扫描 0 sorry，README 称 assumes nothing beyond 3 standard axioms",
    76: "；Lean 4.34.1 工程 29 文件 / 3,986 行，源码扫描 0 sorry，README 称 Nothing is assumed",
}
for k, v in ADD.items():
    r = by[k]
    if "源码扫描 0 sorry" not in r["口径与证据说明"]:
        r["口径与证据说明"] = r["口径与证据说明"] + v

with io.open(os.path.join(DATA, "top-claims-76.json"), "w", encoding="utf-8") as f:
    json.dump(rows, f, ensure_ascii=False, indent=1)
cols = list(rows[0].keys())
with io.open(os.path.join(DATA, "top-claims-76.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(cols)
    for r in rows:
        w.writerow([r.get(c, "") for c in cols])
print("claims 76 updated: lean audit notes added to rows", sorted(ADD))
