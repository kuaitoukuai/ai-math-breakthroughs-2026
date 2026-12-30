# -*- coding: utf-8 -*-
"""
apply_t3_1230.py — 大罗 2026-12-30 拍板的口径调整：
  - #79 强 BSD：T2.6 → T3（Rubinstein 一手独立核验全部完成）
  - #85 匿名 constantterm/gln：主体类型「不明确（匿名主体）」，按 1 项 H 级 T2.6 入主榜
  - 同步刷新 data/top-claims-86.json / .csv
"""
import io, os, json, csv

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
DATA = os.path.join(ROOT, "data")

rows = json.load(io.open(os.path.join(DATA, "top-claims-86.json"), encoding="utf-8"))
assert len(rows) == 86
by = {r["序号"]: r for r in rows}

r79 = by[79]
assert "T2.6" in r79["口径与证据说明"]
r79["口径与证据说明"] = r79["口径与证据说明"].replace(
    "本库按大罗 Lean 完成规则维持 T2.6（0.70）；机器侧独立核验已全部完成，是否据此升 T3 仍留待大罗确认，不擅自改口径",
    "大罗 2026-12-30 拍板：机器侧独立核验已全部完成，由 T2.6（0.70）升 T3（独立专家核验，0.80）；OpenAI 主榜由 22.7 升至 23.2（指数 94）"
)
r79["状态"] = "S3 独立核验（T3，大罗 12-30 拍板升档）"

r85 = by[85]
r85["主体/机构"] = "不明确（匿名主体：constantterm，疑似 Alpöge / Anthropic，未认领）"
r85["口径与证据说明"] = r85["口径与证据说明"].replace(
    "虽属顶级开放问题，因主体匿名、未确认公司归属，不计入任何公司能力榜分数",
    "大罗 2026-12-30 拍板：主体不明确时单列「不明确（匿名主体）」类型；按 1 项 H 级 T2.6（0.70）计 2.1 分进入主榜，不逐条重复计 29 项；若日后确认公司归属，再并入该公司主榜"
)
r85["状态"] = "S2 待核验（T2.6；Sutherland 8 项检查 5 通过、1 运行、2 无结论、0 拒绝）"

with io.open(os.path.join(DATA, "top-claims-86.json"), "w", encoding="utf-8") as f:
    json.dump(rows, f, ensure_ascii=False, indent=1)
cols = list(rows[0].keys())
with io.open(os.path.join(DATA, "top-claims-86.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(cols)
    for r in rows:
        w.writerow([r.get(c, "") for c in cols])
print("claims:", len(rows), "| #79:", by[79]["状态"], "| #85:", by[85]["主体/机构"])
